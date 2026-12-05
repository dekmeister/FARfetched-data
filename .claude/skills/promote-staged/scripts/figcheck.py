"""Check every staged figure by script; one JSON line per figure.

Figures (docs/DATA_FORMAT.md §Figures) are images, so delta.py doesn't see
them. This script covers all of them, and readers get only its flags plus a
sample (batches.py). Read-only, apart from page renders under --panels.

    PYTHONPATH=. uv run python .claude/skills/promote-staged/scripts/figcheck.py \\
        --staged $ST --panels $S/panels > $S/figures.jsonl 2> $S/figures_summary.txt

Per figure in $ST/figures/{issuer}/{document}/_figures.json, against the
documents promotion would leave (data/documents with $ST/documents laid on
top):

  all     the image file exists, its SHA-256 and header (type, width,
          height) match the entry; some figure line places it; and it is
          `new` (id not in data/figures), `changed` (entry differs) or
          `same`. Only new and changed figures are checked further.
  pdf     (`source_locator` `<file> p.N bbox …`) the PDF is in input/, has
          page N, and the bbox is on the page; `cut-<side>`: ink runs across
          the crop's edge (figpdf.cut_edges); `text-crosses-edge` /
          `prose-inside`: a text line the crop cuts, or a body-text line
          inside it; `placement`: the five words before the figure line are
          not on the LOOKBACK pages up to N (after it, on N..N+1, for a figure that opens
          its text; a figure right after another figure line is part of
          that one's placement). Page N is rendered at 50 dpi into --panels for readers.
  web     (FAA: the locator is the image URL) the bytes equal the cached
          download (input/cache/figures/<sha256 of url>.body); no cache
          copy is `unverifiable`.

`verdict`: `error` (the build fails on it: missing or unplaced image, hash
or header mismatch, a figure line naming no listed image), `flag` (a reader
looks), `unverifiable`, `ok`. A figure line whose id no manifest lists is a
line with `id` and `error`, no entry. Summary by document and verdict on
stderr.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import figpdf  # noqa: E402

from tools.s00_common.figures import FIGURES_FILE, image_size

FIGURE_LINE_RE = re.compile(r"^\s*\[\[figure ([0-9a-f]{16})\]\]")
EXTENSIONS = {"image/png": "png", "image/gif": "gif", "image/jpeg": "jpg"}
PANEL_DPI = 50
NEEDLE = 5  # words of text next to a figure line looked for on its page
# pages before a figure searched for them: appendices often print their
# figures on the pages after the text that calls them
LOOKBACK = 8
CTX_LINES = (3, 2)  # lines of text shown before and after a figure line


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def placements(staged: Path, data: Path, issuer: str, doc: str) -> dict[str, list]:
    """Figure id → [(relpath, designator, lines, index)] over the documents
    promotion would leave: data/ with staged laid on top."""
    files: dict[str, Path] = {}
    for root in (data / "documents", staged / "documents"):
        for p in sorted((root / issuer / doc).glob("*.json")):
            if not p.name.startswith("_"):
                files[p.name] = p
    out: dict[str, list] = {}
    for name, path in sorted(files.items()):
        rel = f"documents/{issuer}/{doc}/{name}"
        for v in json.loads(path.read_text(encoding="utf-8")).get("versions", []):
            lines = (v.get("text") or "").splitlines()
            for i, ln in enumerate(lines):
                if m := FIGURE_LINE_RE.match(ln):
                    out.setdefault(m[1], []).append(
                        (rel, v.get("designator"), lines, i)
                    )
    return out


def pdf_index(input_root: Path) -> dict[str, Path]:
    """File name → path for every PDF under input/ (outside the HTTP cache)."""
    return {
        p.name: p
        for p in sorted(input_root.rglob("*.pdf"))
        if "cache" not in p.relative_to(input_root).parts
    }


def _pick(places: list, locator: str) -> tuple:
    """The placement in the version cut from the locator's PDF, if any."""
    stem = locator.split(" p.")[0].rsplit(".", 1)[0].replace("-", " ").lower()
    for p in places:
        if str(p[1]).replace("-", " ").lower() in stem:
            return p
    return places[0]


def context(lines: list[str], i: int) -> dict[str, list[str]]:
    before, after = CTX_LINES
    return {
        "before": [ln[:300] for ln in lines[max(0, i - before) : i]],
        "line": [lines[i][:300]],
        "after": [ln[:300] for ln in lines[i + 1 : i + 1 + after]],
    }


def _needle(lines: list[str], i: int) -> tuple[list[str], int, int] | None:
    """(words, first page offset, last page offset) to look for: the last
    NEEDLE words of the text line before line i, on pages N-LOOKBACK..N; or,
    for a figure that opens its text, the first words after it, on N..N+1.
    None for a figure that follows another figure line: a run of figures is
    one placement, checked on its first figure."""
    j = i - 1
    while j >= 0 and not lines[j].strip():
        j -= 1
    if j >= 0 and FIGURE_LINE_RE.match(lines[j]):
        return None
    if j >= 0:
        return figpdf.tokens(lines[j])[-NEEDLE:], -LOOKBACK, 0
    after = [ln for ln in lines[i + 1 :] if not FIGURE_LINE_RE.match(ln)]
    return figpdf.tokens(" ".join(after))[:NEEDLE], 0, 1


def _near(hay: tuple[str, ...], needle: list[str]) -> bool:
    """All needle words within a window of 3x its length (pdftotext moves
    subscripts and labels out of reading order)."""
    n = len(needle)
    want = Counter(needle)
    width = 3 * n
    for k in range(max(1, len(hay) - width + 1)):
        if not want - Counter(hay[k : k + width]):
            return True
    return False


def check_pdf(
    entry: dict, place: tuple | None, pdfs: dict[str, Path], panels: Path | None
) -> dict[str, Any]:
    loc = figpdf.parse_locator(entry["source_locator"])
    if loc is None:
        return {"kind": "pdf", "verdict": "unverifiable", "flags": ["locator unparsed"]}
    out: dict[str, Any] = {"kind": "pdf", "page": loc.page, "bbox": vars(loc.box)}
    pdf = pdfs.get(loc.file)
    if pdf is None:
        return out | {"verdict": "unverifiable", "flags": [f"no PDF {loc.file}"]}
    out["source"] = pdf.as_posix()
    if loc.page > figpdf.page_count(pdf) or not (
        size := figpdf.page_size(pdf, loc.page)
    ):
        return out | {"verdict": "flag", "flags": [f"no page {loc.page}"]}
    b = loc.box
    flags = []
    if b.x0 < -1 or b.y0 < -1 or b.x1 > size[0] + 1 or b.y1 > size[1] + 1:
        flags.append(f"bbox off the page ({size[0]:.0f}x{size[1]:.0f} pt)")
    flags += figpdf.cut_edges(pdf, loc) + figpdf.stray_text(pdf, loc)
    if place is not None:
        needle = _needle(place[2], place[3])
        words, lo, hi = needle or ([], 0, 0)
        first, last = max(1, loc.page + lo), min(figpdf.page_count(pdf), loc.page + hi)
        if words and not _near(figpdf.page_words(pdf, first, last), words):
            flags.append(f"placement: {' '.join(words)!r} not on p.{first}-{last}")
    if panels is not None:
        key = hashlib.sha256(pdf.as_posix().encode()).hexdigest()[:12]
        page_png = panels / f"{key}_p{loc.page}.png"
        out["page_image"] = figpdf.render_page(pdf, loc.page, page_png).as_posix()
        k = PANEL_DPI / 72
        out["bbox_px"] = [round(v * k) for v in (b.x0, b.y0, b.x1, b.y1)]
    return out | {"verdict": "flag" if flags else "ok", "flags": flags}


def check_web(entry: dict, cache: Path) -> dict[str, Any]:
    url = entry["source_locator"]
    body = cache / (hashlib.sha256(url.encode("utf-8")).hexdigest() + ".body")
    out: dict[str, Any] = {"kind": "web", "source": url}
    if not body.exists():
        return out | {"verdict": "unverifiable", "flags": ["no cached download"]}
    out["cached"] = body.as_posix()
    if hashlib.sha256(body.read_bytes()).hexdigest() != entry["sha256"]:
        return out | {"verdict": "flag", "flags": ["bytes differ from the download"]}
    return out | {"verdict": "ok", "flags": []}


def check_file(folder: Path, entry: dict) -> list[str]:
    """Errors the build would fail on, for one manifest entry."""
    ext = EXTENSIONS.get(entry.get("media_type", ""), "?")
    path = folder / f"{entry['id']}.{ext}"
    if not path.exists():
        return [f"no file {path.name}"]
    data = path.read_bytes()
    errors = []
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        errors.append("sha256 mismatch")
    if not entry["sha256"].startswith(entry["id"]):
        errors.append("id is not the sha256 prefix")
    if image_size(data) != (entry["media_type"], entry["width"], entry["height"]):
        errors.append(f"header {image_size(data)} disagrees with the entry")
    return errors


def check_document(args: argparse.Namespace, folder: Path, pdfs: dict) -> list[dict]:
    issuer, doc = folder.parent.name, folder.name
    manifest = _load(folder / FIGURES_FILE) or {"figures": []}
    old = _load(args.data / "figures" / issuer / doc / FIGURES_FILE) or {"figures": []}
    known = {e["id"]: e for e in old["figures"]}
    places = placements(args.staged, args.data, issuer, doc)
    rows = []
    for entry in manifest["figures"]:
        fid = entry["id"]
        prev = known.get(fid)
        status = "new" if prev is None else "same" if prev == entry else "changed"
        row: dict[str, Any] = {
            "issuer": issuer,
            "document": doc,
            "id": fid,
            "status": status,
            "image": (
                folder / f"{fid}.{EXTENSIONS.get(entry['media_type'], '?')}"
            ).as_posix(),
            "width": entry["width"],
            "height": entry["height"],
            "locator": entry["source_locator"],
            "placed": [[p[0], p[1]] for p in places.get(fid, [])],
        }
        errors = check_file(folder, entry)
        if fid not in places:
            errors.append("no figure line places it")
        place = _pick(places[fid], entry["source_locator"]) if fid in places else None
        if place is not None:
            row["context"] = {"relpath": place[0], "designator": place[1],
                              **context(place[2], place[3])}  # fmt: skip
        if errors:
            row |= {"verdict": "error", "flags": errors}
        elif status != "same":
            if figpdf.LOCATOR_RE.match(entry["source_locator"]):
                row |= check_pdf(entry, place, pdfs, args.panels)
            else:
                row |= check_web(entry, args.cache)
        else:
            row |= {"verdict": "ok", "flags": []}
        rows.append(row)
    listed = {e["id"] for e in manifest["figures"]} | set(known)
    for fid, ps in sorted(places.items()):
        if fid not in listed:
            rows.append({"issuer": issuer, "document": doc, "id": fid,
                         "status": "new", "verdict": "error",
                         "flags": ["figure line names no listed image"],
                         "placed": [[p[0], p[1]] for p in ps]})  # fmt: skip
    return rows


def orphan_lines(args: argparse.Namespace) -> list[dict]:
    """Figure lines in staged documents that have no figures folder at all."""
    rows = []
    for d in sorted((args.staged / "documents").glob("*/*")):
        issuer, doc = d.parent.name, d.name
        if (args.staged / "figures" / issuer / doc).is_dir() or (
            args.data / "figures" / issuer / doc
        ).is_dir():
            continue
        for fid, ps in placements(args.staged, args.data, issuer, doc).items():
            rows.append({"issuer": issuer, "document": doc, "id": fid,
                         "status": "new", "verdict": "error",
                         "flags": ["figure line in a document with no figures"],
                         "placed": [[p[0], p[1]] for p in ps]})  # fmt: skip
    return rows


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--staged", type=Path, default=Path("tools/out/staged"))
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--input", type=Path, default=Path("input"))
    p.add_argument("--cache", type=Path, default=Path("input/cache/figures"))
    p.add_argument("--panels", type=Path, help="write page renders here")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    pdfs = pdf_index(args.input)
    rows: list[dict] = []
    for folder in sorted((args.staged / "figures").glob("*/*")):
        if folder.is_dir():
            rows += check_document(args, folder, pdfs)
    rows += orphan_lines(args)
    counts: Counter[tuple[str, str, str]] = Counter()
    flags: Counter[str] = Counter()
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))
        counts[
            (f"{row['issuer']}/{row['document']}", row["status"], row["verdict"])
        ] += 1
        flags.update(f.split(":")[0] for f in row["flags"])
    for (doc, status, verdict), n in sorted(counts.items()):
        print(f"{n:6}  {doc:24} {status:8} {verdict}", file=sys.stderr)
    for name, n in flags.most_common():
        print(f"{n:6}  flag: {name}", file=sys.stderr)
    print(f"{len(rows):6}  figures", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
