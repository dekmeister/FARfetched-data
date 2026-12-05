"""Duplicate and near-duplicate figures, for a later consolidation task.

A figure's id is its bytes' hash, so identical bytes are already one file
within a document. This finds the rest: the same bytes in two documents
(`exact`), and images that look the same but differ in bytes (`near`), such
as one drawing cut again from each amendment's PDF with a slightly different
crop or rendering. It compares the staged figures with each other and with
data/figures/ (what the database holds). Report only: promotion is never
held for a duplicate, and nothing is merged here.

    PYTHONPATH=. uv run python .claude/skills/promote-staged/scripts/figsimilar.py \\
        --staged $ST > $S/fig_similar.tsv 2> $S/fig_similar_summary.txt

Near: a 64-bit difference hash (ImageMagick: greyscale, 9x8) within
--max-distance bits, and aspect ratios within ASPECT of each other. Pairs
are joined into clusters. stdout TSV, one row per member:
cluster, kind (exact|near), member (issuer/document/id), where
(data|staged), distance (bits from the cluster's first member), width x
height, source_locator, image path. Summary on stderr: clusters by kind,
how many span documents, how many touch data/.

--items PATH writes a figure-mode reader batch (READER.md *Mode: figure*,
duplicate clusters): up to --n-items `near` clusters, those spanning
documents first, each with at most MAX_MEMBERS member images.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from tools.s00_common.figures import FIGURES_FILE

EXTENSIONS = {"image/png": "png", "image/gif": "gif", "image/jpeg": "jpg"}
ASPECT = 0.08  # aspect ratios this close (relative) can be the same figure
MAX_DISTANCE = 6  # of 64 bits
MAX_MEMBERS = 6  # images per cluster item


@dataclass
class Figure:
    key: str  # issuer/document/id
    where: str
    sha256: str
    width: int
    height: int
    locator: str
    path: Path
    dhash: int = 0


def collect(root: Path, where: str) -> list[Figure]:
    out = []
    for manifest in sorted(root.glob(f"*/*/{FIGURES_FILE}")):
        issuer, doc = manifest.parent.parent.name, manifest.parent.name
        for e in json.loads(manifest.read_text(encoding="utf-8"))["figures"]:
            path = manifest.parent / f"{e['id']}.{EXTENSIONS[e['media_type']]}"
            if path.exists():
                out.append(Figure(f"{issuer}/{doc}/{e['id']}", where, e["sha256"],
                                  e["width"], e["height"], e["source_locator"],
                                  path))  # fmt: skip
    return out


def dhash(path: Path) -> int:
    """Difference hash: each pixel brighter than its right neighbour, on a
    9x8 greyscale thumbnail (first frame)."""
    px = subprocess.run(
        ["magick", f"{path}[0]", "-background", "white", "-flatten",
         "-colorspace", "Gray", "-resize", "9x8!", "-depth", "8", "gray:-"],
        capture_output=True, check=True,
    ).stdout  # fmt: skip
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = bits << 1 | (px[row * 9 + col] > px[row * 9 + col + 1])
    return bits


def _aspect_close(a: Figure, b: Figure) -> bool:
    ra, rb = a.width / a.height, b.width / b.height
    return abs(ra - rb) <= ASPECT * max(ra, rb)


def pairs(figs: list[Figure], max_distance: int) -> list[tuple[int, int, str, int]]:
    """(i, j, kind, distance) for every duplicate pair with at least one
    staged member (data/ against itself was reported when it was staged)."""
    out = []
    for i, a in enumerate(figs):
        for j in range(i + 1, len(figs)):
            b = figs[j]
            if a.where == b.where == "data" or a.key == b.key:
                continue
            if a.sha256 == b.sha256:
                if a.key.rsplit("/", 1)[0] != b.key.rsplit("/", 1)[0]:
                    out.append((i, j, "exact", 0))
                continue  # same bytes, same document: one file already
            d = (a.dhash ^ b.dhash).bit_count()
            if d <= max_distance and _aspect_close(a, b):
                out.append((i, j, "near", d))
    return out


def clusters(n: int, found: list[tuple[int, int, str, int]]) -> list[list[int]]:
    parent = list(range(n))

    def root(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j, _, _ in found:
        parent[root(i)] = root(j)
    groups: dict[int, list[int]] = defaultdict(list)
    for i in sorted({k for p in found for k in p[:2]}):
        groups[root(i)].append(i)
    return sorted(groups.values(), key=lambda g: -len(g))


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--staged", type=Path, default=Path("tools/out/staged"))
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--max-distance", type=int, default=MAX_DISTANCE)
    p.add_argument("--items", type=Path, help="write a reader batch here")
    p.add_argument("--n-items", type=int, default=8)
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    data = collect(args.data / "figures", "data")
    known = {f.key for f in data}
    staged = [
        f for f in collect(args.staged / "figures", "staged") if f.key not in known
    ]
    figs = data + staged
    for f in figs:
        f.dhash = dhash(f.path)
    found = pairs(figs, args.max_distance)
    kinds = {(i, j): k for i, j, k, _ in found}
    n_cross = n_data = 0
    items: list[tuple[bool, dict]] = []
    counts: dict[str, int] = defaultdict(int)
    for c, group in enumerate(clusters(len(figs), found), 1):
        members = [figs[i] for i in group]
        kind = "exact" if all(
            kinds.get((a, b)) == "exact" for a in group for b in group if (a, b) in kinds
        ) else "near"  # fmt: skip
        counts[kind] += 1
        n_cross += len({m.key.rsplit("/", 1)[0] for m in members}) > 1
        n_data += any(m.where == "data" for m in members)
        first = members[0]
        if kind == "near":
            cross = len({m.key.rsplit("/", 1)[0] for m in members}) > 1
            items.append((cross, {
                "mode": "figure", "reason": "figure-duplicates", "cluster": c,
                "members": [{"figure": m.key, "where": m.where,
                             "image": m.path.as_posix(), "locator": m.locator}
                            for m in members[:MAX_MEMBERS]],
            }))  # fmt: skip
        for m in members:
            dist = (first.dhash ^ m.dhash).bit_count()
            print(f"{c}\t{kind}\t{m.key}\t{m.where}\t{dist}\t{m.width}x{m.height}"
                  f"\t{m.locator}\t{m.path.as_posix()}")  # fmt: skip
    if args.items:
        picked = [it for _, it in sorted(items, key=lambda x: not x[0])]
        with args.items.open("w", encoding="utf-8") as fh:
            for n, it in enumerate(picked[: args.n_items], 1):
                fh.write(json.dumps({"id": f"D.{n:02}", **it}) + "\n")
    total = sum(counts.values())
    print(
        f"{len(figs)} figures ({len(data)} in data/, {len(staged)} staged); "
        f"{total} duplicate clusters: {counts['exact']} exact, {counts['near']} near; "
        f"{n_cross} span documents, {n_data} include a data/ figure",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
