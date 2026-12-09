"""Cost estimates and reader batches for batches.py.

An item's cost is BASE[mode] plus its payload (JSON chars / 4 tokens). Each
batch pays READER_OVERHEAD on top: a reader loads READER.md and the source
PDFs before it reads anything.

Batches are packed by source family, across modes. The family is the
document (`easa/cs-25`, for documents and their figures), the manufacturer
group (aircraft) or the issuer (deviations): the things that share a source.
One reader gets a family's field, diff, full and figure items, so it opens
each source once, and small leftovers of different families share a batch.
A batch is full when its estimated tokens reach the target or when its items
use up the weighted item limit (MAX_ITEMS: the number of items of one mode a
batch can hold alone).
"""

from __future__ import annotations

import json
from typing import Any

READER_OVERHEAD = 40_000
# full-tcds: a whole basis against the PDF; full-doc: one new provision
# full-dev: one deviation record against its listing entry
BASE = {
    "field": 3_000,
    "diff": 2_000,
    "full-tcds": 8_000,
    "full-doc": 8_000,
    "full-dev": 1_500,
    "figure": 3_700,  # two images (crop + 50 dpi page) and the text around
}
MAX_ITEMS = {"field": 40, "diff": 24, "full": 4, "figure": 16}
MODES = ("field", "diff", "full", "figure")
DEFAULT_BATCH_TOKENS = 110_000


def est(item: dict[str, Any]) -> int:
    mode = item["mode"]
    if mode == "full":
        mode = (
            "full-tcds"
            if "tcds" in item
            else "full-dev"
            if "deviation" in item
            else "full-doc"
        )
    base = BASE[mode] * len(item.get("samples") or [None])  # a pattern: per sample
    return base + len(json.dumps(item, ensure_ascii=False)) // 4


def family(relpath: str) -> str:
    """The source family of a relpath: `easa/cs-25`, `aircraft/<group>`,
    `deviations/<issuer>`. Figures count with their document."""
    parts = relpath.split("/")
    if parts[0] in ("documents", "figures"):
        return "/".join(parts[1:3])
    return "/".join(parts[:2])


def _order(item: dict[str, Any]) -> tuple[str, int, str]:
    return family(item["relpath"]), MODES.index(item["mode"]), item["source_key"]


def pack(items: list[dict[str, Any]], target: int) -> list[list[dict[str, Any]]]:
    """Batches of mixed modes, a family's items together (see module doc)."""
    batches: list[list[dict[str, Any]]] = []
    cur: list[dict[str, Any]] = []
    size, load = READER_OVERHEAD, 0.0
    for it in sorted(items, key=_order):
        cost, weight = est(it), 1 / MAX_ITEMS[it["mode"]]
        if cur and (size + cost > target or load + weight > 1.0):
            batches.append(cur)
            cur, size, load = [], READER_OVERHEAD, 0.0
        cur.append(it)
        size += cost
        load += weight
    if cur:
        batches.append(cur)
    return batches


def modes_of(batch: list[dict[str, Any]]) -> list[str]:
    present = {i["mode"] for i in batch}
    return [m for m in MODES if m in present]


def total(batches: list[list[dict[str, Any]]]) -> int:
    return sum(READER_OVERHEAD + sum(est(i) for i in b) for b in batches)
