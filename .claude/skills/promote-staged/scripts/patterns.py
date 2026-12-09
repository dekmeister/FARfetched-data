"""Rewrite patterns: one substitution repeated across many word hunks.

A re-stage that fixes one extractor rule (a Symbol-font letter, a dropped
subscript) changes the same words in hundreds of places: the 2026-12-09
probe had 1,437 FAA word hunks, most of them a handful of substitutions
(`V_{S1}` inserted 300+ times). Reading every one costs a reader per ~24
provisions to answer the same question again and again.

`fold` groups the word hunks of `words` diff items by pattern: the source
family (document or manufacturer group, as packing.family) and the data and
staged words with their edge punctuation stripped (`,` → `V_{S1},` is the
pattern '' → 'V_{S1}'). A pattern seen at least MIN_OCCURRENCES times
becomes one `pattern` item (mode diff) carrying SAMPLE occurrences, spread
across files, each with its own source slice. Hunks a pattern covers leave
their items; an item left with no hunks is dropped (its file is covered by
the pattern). Items with a new check hit keep every hunk and are read in
full as before. Patterns stay within one family, so a scope never relies on
a sample read in another scope.

Decision: one confirmed regression in a pattern's sample holds every file
the pattern covers (a substitution rule wrong once is a rule bug). The
member list is OUT_DIR/patterns.json.

Long hunks (either side over MAX_KEY chars) are real text changes, never
patterns, and so are hunks with no letter or digit (a table cell's `|`
inserted 65 times is 65 different cell boundaries, not one rule). A coarser tier (any single symbol token inserted, grouped by
shape) was tried on the 2026-12-09 probe and dropped: the items it would
have emptied had other hunks too, so it cost more than it saved.
"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

from items import MAX_HUNKS, _diff_needles, _source_slices
from packing import family
from sample import round_robin

MIN_OCCURRENCES = 5
SAMPLE = 3
MAX_KEY = 60
EDGE = ".,;:()[]\"'"

Key = tuple[str, str, str]


def key_of(item: dict[str, Any], hunk: dict[str, str]) -> Key | None:
    data, staged = hunk["data"].strip(EDGE), hunk["staged"].strip(EDGE)
    if data == staged or len(data) > MAX_KEY or len(staged) > MAX_KEY:
        return None
    if not any(c.isalnum() for c in data + staged):
        return None  # a bare `|` or `–`: table or layout structure, read in place
    return family(item["relpath"]), data, staged


def _occurrence(item: dict[str, Any], hunk: dict[str, str]) -> dict[str, Any]:
    return {
        "relpath": item["relpath"],
        "designator": item.get("designator"),
        **hunk,
        "source_context": _source_slices(
            item.get("extracted", []) + item.get("source", []), _diff_needles([hunk])
        ),
    }


def _tally(items: list[dict[str, Any]]) -> dict[Key, list[tuple[int, dict]]]:
    """Pattern key → occurrences (item index, hunk), common keys only."""
    occ: dict[Key, list[tuple[int, dict]]] = defaultdict(list)
    for n, it in enumerate(items):
        if it.get("hits") or "all_hunks" not in it:
            continue
        for h in it["all_hunks"]:
            if (k := key_of(it, h)) is not None:
                occ[k].append((n, h))
    return {k: v for k, v in occ.items() if len(v) >= MIN_OCCURRENCES}


def fold(
    items: list[dict[str, Any]], rng: random.Random
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """(items with pattern hunks folded out, pattern items). Every item
    loses its internal `all_hunks`."""
    common = _tally(items)
    pats = [_pattern_item(k, v, items, rng) for k, v in sorted(common.items())]
    out = []
    for it in items:
        hunks = it.pop("all_hunks", None)
        if hunks is None or it.get("hits"):
            out.append(it)
            continue
        left = [h for h in hunks if key_of(it, h) not in common]
        if not left:
            continue
        if len(left) < len(hunks):
            it["changed"] = left[:MAX_HUNKS]
            it["hunks_total"] = len(left)
            it["patterns_folded"] = len(hunks) - len(left)
            it["source_context"] = _source_slices(
                it.get("extracted", []) + it.get("source", []), _diff_needles(left)
            )
        out.append(it)
    return out, pats


def _pattern_item(
    key: Key,
    members: list[tuple[int, dict]],
    items: list[dict[str, Any]],
    rng: random.Random,
) -> dict[str, Any]:
    fam, data, staged = key
    by_file: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for n, h in members:
        by_file[items[n]["relpath"]].append((n, h))
    picks = round_robin(dict(by_file), SAMPLE, rng)  # files first, then repeats
    first = items[picks[0][0]]
    relpaths = sorted({r for n, _ in members for r in items[n]["relpaths"]})
    return {
        "mode": "diff",
        "reason": "pattern",
        "relpath": first["relpath"],
        "relpaths": relpaths,
        "pattern": {"data": data, "staged": staged},
        "occurrences": len(members),
        "files": len(relpaths),
        "samples": [_occurrence(items[n], h) for n, h in picks],
        "group": fam,
        "source_key": first["source_key"],
    }
