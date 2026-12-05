"""Figure reading items (mode `figure`, READER.md *Mode: figure*) from
figcheck.py's figures.jsonl.

Every `flag` and `unverifiable` figure is must-read (`figure-flag`), up to
FLAG_CAP per (source, flag kind): one extractor defect in one PDF (a drawing
cut into strips, say) flags dozens of figures the same way, and three
readings settle the pattern. The rest of such a group is `capped`: listed in
plan.json, decided with the group, not read. New or
changed figures that passed are sampled (`figure-sample`): `fig_sample` per
document, stratified by source PDF; web figures whose bytes match their
cached download get at most WEB_SAMPLE per document, since only placement is
left to look at. `same` figures and `error` ones (the build fails on those;
no reader needed) are never read.

An item holds the image to look at, the page it was cut from (rendered at 50
dpi, with the bbox in that render's pixels), the script's flags, and the text
around the figure line in the version that places it.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

from sample import round_robin

WEB_SAMPLE = 4
FLAG_CAP = 3  # must-read figures per (source, flag kind)
KEEP = (
    "id", "issuer", "document", "status", "kind", "image", "width", "height",
    "locator", "source", "cached", "page", "bbox", "page_image", "bbox_px",
    "flags", "verdict", "context",
)  # fmt: skip


def _item(row: dict[str, Any], reason: str) -> dict[str, Any]:
    ctx = row.get("context") or {}
    rel = ctx.get("relpath") or f"figures/{row['issuer']}/{row['document']}"
    figure = {k: row[k] for k in KEEP if k in row and k != "context"}
    return {
        "mode": "figure",
        "reason": reason,
        "relpath": rel,
        "relpaths": sorted({p[0] for p in row.get("placed", [])} or {rel}),
        "designator": ctx.get("designator"),
        "figure": figure,
        "placed_by": row.get("placed", []),
        "text_around": {k: ctx[k] for k in ("before", "line", "after") if k in ctx},
        "group": f"{row['issuer']}/{row['document']}",
        "source_key": row.get("source") or f"{row['issuer']}/{row['document']}",
    }


def flag_group(row: dict[str, Any]) -> str:
    """`<source> | <flag kinds>`: figures flagged for one reason in one PDF."""
    kinds = sorted({f.split(":")[0].split("-")[0] for f in row["flags"]})
    return f"{row.get('source') or row['document']} | {'+'.join(kinds)}"


def load(
    path: Path | None,
) -> tuple[list[dict], dict[str, list[dict]], list[dict], dict[str, list[str]]]:
    """(must-read items, sample pools by document, error rows, capped figure
    ids by flag group)."""
    must: list[dict] = []
    capped: dict[str, list[str]] = defaultdict(list)
    seen: dict[str, int] = defaultdict(int)
    pools: dict[str, list[dict]] = defaultdict(list)
    errors: list[dict] = []
    if path is None:
        return must, pools, errors, capped
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["verdict"] == "error":
            errors.append(row)
        elif row["status"] == "same":
            continue
        elif row["verdict"] in ("flag", "unverifiable"):
            group = flag_group(row)
            seen[group] += 1
            if seen[group] > FLAG_CAP:
                capped[group].append(f"{row['issuer']}/{row['document']}/{row['id']}")
                continue
            item = _item(row, "figure-flag")
            item["flag_group"] = group
            must.append(item)
        else:
            pools[f"{row['issuer']}/{row['document']}"].append(
                _item(row, "figure-sample")
            )
    return must, pools, errors, capped


def sample(pools: dict[str, list[dict]], n: int, rng: random.Random) -> list[dict]:
    """n per document, stratified by source; WEB_SAMPLE for web figures."""
    picked: list[dict] = []
    for doc in sorted(pools):
        by_source: dict[str, list[dict]] = defaultdict(list)
        for it in pools[doc]:
            fig = it["figure"]
            key = "web" if fig.get("kind") == "web" else str(fig.get("source"))
            by_source[key].append(it)
        web = by_source.pop("web", [])
        picked += round_robin(by_source, n, rng)
        picked += round_robin({"web": web}, min(n, WEB_SAMPLE), rng)
    return picked
