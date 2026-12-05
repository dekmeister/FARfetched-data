"""Build the approved figures tree to match the approved documents.

The build fails both on a figure line whose image isn't in data/figures/ and
on a listed image that no figure line places, so the figures promoted must
match the provisions promoted. For every document that has staged figures,
this writes $S/approved/figures/{issuer}/{document}/ holding exactly the
images that the documents promotion leaves (data/documents with
$S/approved/documents laid on top) place, taken from the staged folder or
data/, and a `_figures.json` listing just those (data/'s entry when data/
already has the figure, so a held-back change to an entry stays held).
A document whose result equals data/ is skipped.

    PYTHONPATH=. uv run python .claude/skills/promote-staged/scripts/approved_figures.py \\
        --approved $S/approved --staged $ST

Prints one `<issuer>/<document>/_figures.json` per folder written (the
`--accept` paths for `promote --figures`); summary on stderr. Writes only
under --approved/figures.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from figcheck import EXTENSIONS, placements  # noqa: E402

from tools.s00_common.figures import FIGURES_FILE


def _load(path: Path) -> dict[str, Any] | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def approved_folder(
    issuer: str, doc: str, staged: Path, data: Path, approved: Path
) -> tuple[dict[str, Any], dict[str, Path]] | None:
    """(manifest, id -> image file) for one document, or None when it equals
    data/ (nothing to promote)."""
    staged_dir = staged / "figures" / issuer / doc
    data_dir = data / "figures" / issuer / doc
    new = _load(staged_dir / FIGURES_FILE) or {"figures": []}
    old = _load(data_dir / FIGURES_FILE)
    placed = set(placements(approved, data, issuer, doc))
    entries: dict[str, tuple[dict[str, Any], Path]] = {}
    for folder, manifest in ((staged_dir, new), (data_dir, old or {"figures": []})):
        for e in manifest["figures"]:  # data/ second: its entry wins
            if e["id"] in placed:
                ext = EXTENSIONS[e["media_type"]]
                entries[e["id"]] = (e, folder / f"{e['id']}.{ext}")
    head = {k: v for k, v in (old or new).items() if k != "figures"}
    order = [e["id"] for e in new["figures"]] + [
        e["id"] for e in (old or {"figures": []})["figures"]
    ]
    ids = sorted(entries, key=order.index)
    manifest = {**head, "figures": [entries[i][0] for i in ids]}
    if old == manifest or (old is None and not ids):
        return None
    return manifest, {i: entries[i][1] for i in ids}


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--approved", type=Path, required=True, help="$S/approved")
    p.add_argument("--staged", type=Path, default=Path("tools/out/staged"))
    p.add_argument("--data", type=Path, default=Path("data"))
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out_root = args.approved / "figures"
    written = 0
    for folder in sorted((args.staged / "figures").glob("*/*")):
        issuer, doc = folder.parent.name, folder.name
        result = approved_folder(issuer, doc, args.staged, args.data, args.approved)
        if result is None:
            continue
        manifest, files = result
        out = out_root / issuer / doc
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        for fid, src in files.items():
            shutil.copyfile(src, out / src.name)
        text = json.dumps(manifest, indent=2) + "\n"  # as io.atomic_write_json
        (out / FIGURES_FILE).write_text(text, encoding="utf-8")
        staged_n = len((_load(folder / FIGURES_FILE) or {"figures": []})["figures"])
        print(f"{issuer}/{doc}/{FIGURES_FILE}")
        print(
            f"{issuer}/{doc}: {len(files)} figures "
            f"({staged_n - len(files)} staged ones placed by no approved file)",
            file=sys.stderr,
        )
        written += 1
    print(f"{written} figure folders written to {out_root}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
