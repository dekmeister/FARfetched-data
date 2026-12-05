"""figcheck.py, figpdf.py, figitems.py, approved_figures.py and the
figure-lines class. Needs poppler-utils. Not in the repo's testpaths; run:

    PYTHONPATH=.:.claude/skills/audit-data/scripts uv run pytest \
        .claude/skills/promote-staged/scripts/
"""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import sys
from argparse import Namespace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import approved_figures  # noqa: E402
import delta  # noqa: E402
import figcheck  # noqa: E402
import figitems  # noqa: E402
import figpdf  # noqa: E402

pytestmark = pytest.mark.skipif(
    not shutil.which("pdftoppm"), reason="needs poppler-utils"
)

PAGE_H = 792


def make_pdf(path: Path, content: str) -> Path:
    """A one-page letter PDF with `content` as its content stream, Helvetica
    as /F1. PDF y runs up from the bottom; locators use top-left."""
    stream = content.encode("latin-1")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objs) + 1,
        xref,
    )
    path.write_bytes(bytes(out))
    return path


# A drawing: a frame from y=100 to y=300 (top-left), x 100..400, with three
# vertical strokes; and a body-text line at y≈80 above it.
DRAWING = (
    "4 w 100 492 300 200 re S "
    "200 492 m 200 692 l S 250 492 m 250 692 l S 300 492 m 300 692 l S "
    "BT /F1 10 Tf 100 708 Td (Compliance must be shown for each of the "
    "following load cases) Tj ET"
)


@pytest.fixture
def pdf(tmp_path: Path) -> Path:
    return make_pdf(tmp_path / "doc.pdf", DRAWING)


def loc(y0: float, y1: float, x0: float = 90, x1: float = 410) -> figpdf.Locator:
    return figpdf.Locator("doc.pdf", 1, figpdf.Box(x0, y0, x1, y1))


def test_whole_drawing_is_not_cut(pdf: Path) -> None:
    assert figpdf.cut_edges(pdf, loc(90, 310)) == []


def test_drawing_cut_short_is_flagged(pdf: Path) -> None:
    flags = figpdf.cut_edges(pdf, loc(90, 200))
    assert [f.split(":")[0] for f in flags] == ["cut-bottom"]


def test_text_crossing_the_crop_edge(pdf: Path) -> None:
    assert figpdf.stray_text(pdf, loc(90, 310)) == []
    flags = figpdf.stray_text(pdf, loc(75, 310, x1=300))
    assert flags and flags[0].startswith("text-crosses-edge")


def test_prose_inside_the_crop(pdf: Path) -> None:
    flags = figpdf.stray_text(pdf, loc(60, 310, x0=80, x1=560))
    assert flags and flags[0].startswith("prose-inside")


def test_parse_locator() -> None:
    got = figpdf.parse_locator("CS25-3.pdf p.167 bbox 119.3,98.5,476.4,193.7")
    assert got == figpdf.Locator(
        "CS25-3.pdf", 167, figpdf.Box(119.3, 98.5, 476.4, 193.7)
    )
    assert figpdf.parse_locator("http://example.org/a.gif") is None


def test_needle_skips_figure_runs() -> None:
    lines = ["(a) See the figure below.", "[[figure 0000000000000001]]",
             "[[figure 0000000000000002]]"]  # fmt: skip
    assert figcheck._needle(lines, 1) == (["a", "see", "the", "figure", "below"], -8, 0)
    assert figcheck._needle(lines, 2) is None
    assert figcheck._needle(["[[figure 0000000000000001]]", "(b) Next"], 0) == (
        ["b", "next"], 0, 1)  # fmt: skip


def test_near_tolerates_reordering() -> None:
    hay = tuple("the v a min speed is shown in figure 3 below".split())
    assert figcheck._near(hay, ["va", "min"]) is False
    assert figcheck._near(hay, ["min", "a", "v"]) is True


def test_web_figure_against_cache(tmp_path: Path) -> None:
    url = "https://www.ecfr.gov/graphics/x.gif"
    body = b"GIF89a\x02\x00\x02\x00rest"
    key = hashlib.sha256(url.encode()).hexdigest()
    (tmp_path / f"{key}.body").write_bytes(body)
    entry = {"source_locator": url, "sha256": hashlib.sha256(body).hexdigest()}
    assert figcheck.check_web(entry, tmp_path)["verdict"] == "ok"
    assert (
        figcheck.check_web({**entry, "sha256": "0" * 64}, tmp_path)["verdict"] == "flag"
    )
    other = {**entry, "source_locator": url + "?2"}
    assert figcheck.check_web(other, tmp_path)["verdict"] == "unverifiable"


# --- trees -------------------------------------------------------------------

PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x02\x00\x00\x00\x03"
    b"\x08\x02\x00\x00\x00"
)


def _entry(data: bytes, locator: str = "http://example.org/a.png") -> dict:
    digest = hashlib.sha256(data).hexdigest()
    return {"id": digest[:16], "media_type": "image/png", "width": 2,
            "height": 3, "sha256": digest, "source_url": locator,
            "source_locator": locator, "provenance": {"source": "scraped"}}  # fmt: skip


def _write(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _provision(fid: str | None) -> dict:
    text = "(a) Shown below." + (f"\n[[figure {fid}]]" if fid else "")
    return {"versions": [{"designator": "1", "text": text}]}


@pytest.fixture
def tree(tmp_path: Path) -> Namespace:
    """Two staged figures in faa/25: one placed by 1.json, one by 2.json."""
    staged, data = tmp_path / "staged", tmp_path / "data"
    figs = staged / "figures/faa/25"
    figs.mkdir(parents=True)
    entries = []
    for n in (1, 2):
        img = PNG + bytes([n])
        e = _entry(img)
        (figs / f"{e['id']}.png").write_bytes(img)
        entries.append(e)
        _write(staged / f"documents/faa/25/{n}.json", _provision(e["id"]))
        _write(data / f"documents/faa/25/{n}.json", _provision(None))
    _write(
        figs / "_figures.json", {"issuer": "FAA", "document": "25", "figures": entries}
    )
    return Namespace(staged=staged, data=data, entries=entries, root=tmp_path,
                     cache=tmp_path / "cache", panels=None)  # fmt: skip


def test_check_document_finds_placements_and_errors(tree: Namespace) -> None:
    rows = figcheck.check_document(tree, tree.staged / "figures/faa/25", {})
    assert [(r["status"], r["verdict"]) for r in rows] == [("new", "unverifiable")] * 2
    assert rows[0]["placed"] == [["documents/faa/25/1.json", "1"]]
    assert rows[0]["context"]["before"] == ["(a) Shown below."]
    # a staged file that names an unlisted figure, and an unplaced entry
    _write(tree.staged / "documents/faa/25/2.json", _provision("f" * 16))
    rows = figcheck.check_document(tree, tree.staged / "figures/faa/25", {})
    assert [r["flags"][-1] for r in rows if r["verdict"] == "error"] == [
        "no figure line places it",
        "figure line names no listed image",
    ]


def test_approved_figures_drop_what_held_files_place(tree: Namespace) -> None:
    approved = tree.root / "approved"
    _write(approved / "documents/faa/25/1.json", _provision(tree.entries[0]["id"]))
    manifest, files = approved_figures.approved_folder(
        "faa", "25", tree.staged, tree.data, approved
    ) or ({}, {})
    assert [e["id"] for e in manifest["figures"]] == [tree.entries[0]["id"]]
    assert list(files) == [tree.entries[0]["id"]]
    # nothing approved that places a figure, nothing in data/: no folder
    shutil.rmtree(approved / "documents")
    assert (
        approved_figures.approved_folder("faa", "25", tree.staged, tree.data, approved)
        is None
    )


# --- figitems, delta ---------------------------------------------------------


def _row(n: int, verdict: str, flags: list[str], source: str = "a.pdf") -> dict:
    return {"issuer": "easa", "document": "cs-25", "id": f"{n:016x}",
            "status": "new", "verdict": verdict, "flags": flags,
            "source": source, "kind": "pdf", "placed": [["documents/x/1.json", "1"]],
            "context": {"relpath": "documents/x/1.json", "designator": "1",
                        "before": [], "line": [], "after": []}}  # fmt: skip


def test_flags_capped_per_group_and_samples_stratified(tmp_path: Path) -> None:
    rows = [_row(n, "flag", ["cut-top: 9 ink runs"]) for n in range(5)]
    rows += [_row(10, "flag", ["placement: 'x' not on p.1-2"])]
    rows += [_row(20 + n, "ok", [], f"{n % 2}.pdf") for n in range(6)]
    rows += [_row(40, "error", ["sha256 mismatch"])]
    path = tmp_path / "figures.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    must, pools, errors, capped = figitems.load(path)
    assert len(must) == figitems.FLAG_CAP + 1
    assert {k: len(v) for k, v in capped.items()} == {"a.pdf | cut": 2}
    assert len(errors) == 1
    picked = figitems.sample(pools, 2, random.Random(0))
    assert sorted(i["figure"]["source"] for i in picked) == ["0.pdf", "1.pdf"]


def test_figure_line_only_hunks_are_their_own_class() -> None:
    classes: set[str] = set()
    fid = "0123456789abcdef"
    old = {"text": "(a) Shown below.\n(b) Next."}
    new = {"text": f"(a) Shown below.\n  [[figure {fid}]]\n(b) Next."}
    entry = delta._version_change("1", old, new, classes)
    assert classes == {"figure-lines"} and "figure-lines" in entry
    classes.clear()
    new = {"text": f"(a) Shown.\n  [[figure {fid}]]\n(b) Next."}
    delta._version_change("1", old, new, classes)
    assert classes == {"words"}  # words removed beside it: read as a diff


def test_figure_lines_are_not_read_as_text() -> None:
    import batches

    why = batches._why("documents/x/1.json", {"figure-lines"}, set(), {})
    assert why == "figure lines: covered by figcheck"


def test_duplicate_pairs_and_clusters() -> None:
    import figsimilar
    from figsimilar import Figure

    def fig(key: str, where: str, sha: str, h: int, w: int = 100) -> Figure:
        return Figure(key, where, sha, w, 100, "", Path(key), dhash=h)

    figs = [
        fig("easa/cs-25/a", "staged", "s1", 0b1111),
        fig("faa/25/b", "staged", "s2", 0b1110),  # 1 bit off: near
        fig("faa/25/c", "staged", "s1", 0),  # same bytes as a, other document
        fig("faa/25/d", "staged", "s3", 0b1111, w=300),  # same hash, other shape
        fig("easa/cs-23/e", "data", "s4", 0b1111),
        fig("easa/cs-23/f", "data", "s5", 0b1111),  # data/ pair: not reported
    ]
    found = figsimilar.pairs(figs, 2)
    assert {(figs[i].key[-1], figs[j].key[-1], k) for i, j, k, _ in found} == {
        ("a", "b", "near"), ("a", "c", "exact"), ("a", "e", "near"),
        ("a", "f", "near"), ("b", "e", "near"), ("b", "f", "near"),
    }  # fmt: skip
    assert figsimilar.clusters(len(figs), found) == [[0, 1, 2, 4, 5]]
