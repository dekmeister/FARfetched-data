"""Classify figure orphans as SAFE or UNSAFE to delete.

promote.py lists figure files in data/figures/ that the staged tree no longer
has (tools/out/reports/promote_orphans_figures.tsv, `path` relative to
data/figures/). Some are images a re-stage dropped; others belong to held
files that data/ still uses. Run this after the documents and figures are
promoted, so a figure the new data/ manifest dropped counts as unreferenced:

    uv run python .claude/skills/promote-staged/scripts/figorphans.py \\
        --orphans $S/orphans_figures.tsv --staged $ST > $S/fig_orphans.tsv

An orphan is SAFE only if its id (the filename stem) appears in no
data/figures/**/_figures.json, no data/documents/**/*.json and no
$ST/**/*.json (staged documents, aircraft, figures, anything). The search is
for the id as text, so any mention counts. Everything else is UNSAFE, with
the files that mention it. A `_figures.json` is never a deletable orphan.

stdout: TSV `verdict  path  referenced_by`; `path` is the data/figures file
as given to --data (rm-ready). Summary on stderr. Read-only.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

FIGURES_FILE = "_figures.json"
ID_RE = re.compile(r"[0-9a-f]{16}")


@dataclass(frozen=True)
class Verdict:
    path: Path
    safe: bool
    reason: str  # referencing files, or why it isn't deletable


def read_orphans(tsv: Path) -> list[str]:
    with tsv.open(newline="") as f:
        return [row["path"] for row in csv.DictReader(f, delimiter="\t")]


def reference_files(data: Path, staged: Path) -> Iterable[Path]:
    """Every file whose mention of an id keeps that figure."""
    yield from sorted((data / "figures").rglob(FIGURES_FILE))
    yield from sorted((data / "documents").rglob("*.json"))
    yield from sorted(staged.rglob("*.json"))


def index_ids(files: Iterable[Path], wanted: set[str]) -> dict[str, list[Path]]:
    """For each wanted id, the files that contain it."""
    refs: dict[str, list[Path]] = {i: [] for i in wanted}
    for path in files:
        text = path.read_text(encoding="utf-8")
        for i in wanted:
            if i in text:  # plain substring: any mention keeps the figure
                refs[i].append(path)
    return refs


def classify(orphans: list[str], data: Path, staged: Path) -> list[Verdict]:
    figures = data / "figures"
    ids = {Path(o).stem for o in orphans if Path(o).name != FIGURES_FILE}
    refs = index_ids(reference_files(data, staged), ids)
    out: list[Verdict] = []
    for rel in orphans:
        path = figures / rel
        stem = Path(rel).stem
        if path.name == FIGURES_FILE:
            out.append(Verdict(path, False, "a manifest, never deleted"))
        elif not ID_RE.fullmatch(stem):
            out.append(Verdict(path, False, "name is not a figure id"))
        elif not path.is_file():
            out.append(Verdict(path, False, "not in data/figures"))
        elif refs[stem]:
            out.append(Verdict(path, False, ", ".join(map(str, refs[stem]))))
        else:
            out.append(Verdict(path, True, ""))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--orphans", type=Path, required=True, help="orphan TSV")
    p.add_argument("--staged", type=Path, required=True, help="staged root")
    p.add_argument("--data", type=Path, default=Path("data"))
    args = p.parse_args(argv)
    verdicts = classify(read_orphans(args.orphans), args.data, args.staged)
    w = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    w.writerow(["verdict", "path", "referenced_by"])
    for v in verdicts:
        w.writerow(["SAFE" if v.safe else "UNSAFE", v.path, v.reason])
    safe = sum(v.safe for v in verdicts)
    print(
        f"figure orphans: {len(verdicts)}  SAFE: {safe}  "
        f"UNSAFE: {len(verdicts) - safe}",
        file=sys.stderr,
    )
    for v in verdicts:
        tag = "SAFE  " if v.safe else "UNSAFE"
        print(
            f"{tag} {v.path}" + (f"  ({v.reason})" if v.reason else ""), file=sys.stderr
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
