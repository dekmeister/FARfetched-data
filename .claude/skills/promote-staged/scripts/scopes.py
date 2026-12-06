"""Split a promotion that is over budget into runs a session can finish.

batches.py calls this when the whole tree costs more than --budget. The units
are what can't be split without losing context:

  documents   `(issuer, document)`; the document's figures go with it
  aircraft    `(manufacturer group, new | changed)`
  deviations  the issuer

A unit's cost is the estimate for reading its items alone (packing.total).
Units go in the order documents, aircraft, deviations (a deviation record
that cites a document comes after that document's scope), and are packed in
order into scopes of at most the budget, so similar units stay together.
A unit over the budget splits into `main` (words, versions, basis lines,
flags: the must-read) and `samples` (the optional readings); a part that is
still over the budget is flagged `too_big` and needs an explicit larger budget
(at most the hard stop).

scopes.json: {"budget", "scopes": [{"n", "est", "items", "entries":
[{"unit", "part", "est", "items", "prefixes"}]}], "too_big": [unit ...]}.
An entry's `prefixes` are relpath prefixes (a trailing `/` matches a
directory, anything else a whole path); `part` is null (everything) or
`main` | `samples`. Run one scope with `--scope scopes.json:N` in batches.py
(and, to cut fields.py's work, in delta.py).
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from packing import DEFAULT_BATCH_TOKENS, family, pack, total

KIND_ORDER = {"documents": 0, "aircraft": 1, "deviations": 2}
# optional readings (batches.py samples these); the rest is the must-read
SAMPLE_REASONS = {
    "field-sample",
    "layout-only",
    "markup-only",
    "new-file",
    "deviation-new",
    "figure-sample",
}


def part_of(item: dict[str, Any]) -> str:
    """New aircraft TCBs are always read (batches.py), so they are `main`."""
    if item["reason"] in SAMPLE_REASONS and not item["relpath"].startswith("aircraft/"):
        return "samples"
    return "main"


def unit_of(relpath: str, status: dict[str, str]) -> str:
    """`documents/<issuer>/<document>`, `aircraft/<group>/<new|changed>`,
    `deviations/<issuer>`. `status` is relpath → delta status."""
    parts = relpath.split("/")
    if parts[0] in ("documents", "figures"):
        return "documents/" + family(relpath)
    if parts[0] == "aircraft":
        return f"aircraft/{parts[1]}/{status.get(relpath, 'changed')}"
    return "/".join(parts[:2])


def matches(relpath: str, prefixes: list[str]) -> bool:
    return any(
        relpath == p or (p.endswith("/") and relpath.startswith(p)) for p in prefixes
    )


def _prefixes(unit: str, rows: list[dict[str, Any]]) -> list[str]:
    kind, *rest = unit.split("/")
    if kind == "documents":
        return [f"documents/{rest[0]}/{rest[1]}/", f"figures/{rest[0]}/{rest[1]}/"]
    if kind == "aircraft":
        return sorted(r["relpath"] for r in rows if _row_unit(r) == unit)
    return [f"{unit}/"]


def _row_unit(row: dict[str, Any]) -> str:
    return unit_of(row["relpath"], {row["relpath"]: row["status"]})


def build(
    picked: list[dict[str, Any]],
    rows: list[dict[str, Any]],
    budget: int,
    batch_tokens: int = DEFAULT_BATCH_TOKENS,
) -> dict[str, Any]:
    status = {r["relpath"]: r["status"] for r in rows}
    by_unit: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in picked:
        by_unit[unit_of(it["relpath"], status)].append(it)
    entries: list[dict[str, Any]] = []
    too_big: list[str] = []
    for unit in sorted(by_unit, key=lambda u: (KIND_ORDER[u.split("/")[0]], u)):
        its = by_unit[unit]
        pre = _prefixes(unit, rows)
        whole = total(pack(its, batch_tokens))
        parts: list[tuple[str | None, list[dict[str, Any]]]] = [(None, its)]
        if whole > budget:
            parts = [
                (p, sub)
                for p in ("main", "samples")
                if (sub := [i for i in its if part_of(i) == p])
            ]
        for part, sub in parts:
            cost = total(pack(sub, batch_tokens))
            if cost > budget:
                too_big.append(unit + (f" ({part})" if part else ""))
            entries.append(
                {
                    "unit": unit,
                    "part": part,
                    "est": cost,
                    "items": len(sub),
                    "prefixes": pre,
                }
            )
    return {
        "budget": budget,
        "scopes": _fill(entries, budget),
        "too_big": too_big,
    }


def _fill(entries: list[dict[str, Any]], budget: int) -> list[dict[str, Any]]:
    scopes: list[dict[str, Any]] = []
    for e in entries:
        if not scopes or scopes[-1]["est"] + e["est"] > budget:
            scopes.append({"n": len(scopes) + 1, "est": 0, "items": 0, "entries": []})
        s = scopes[-1]
        mate = next(
            (
                x
                for x in s["entries"]
                if x["unit"] == e["unit"] and x["part"] != e["part"]
            ),
            None,
        )
        if mate:  # both halves of a unit in one scope: the whole unit
            mate.update(part=None, est=mate["est"] + e["est"])
            mate["items"] += e["items"]
        else:
            s["entries"].append(dict(e))
        s["est"] += e["est"]
        s["items"] += e["items"]
    return scopes


def table(plan: dict[str, Any]) -> str:
    lines = [f"{len(plan['scopes'])} scopes of at most ~{plan['budget']:,} tokens:"]
    for s in plan["scopes"]:
        units = ", ".join(
            e["unit"] + (f" [{e['part']}]" if e["part"] else "") for e in s["entries"]
        )
        lines.append(
            f"  scope {s['n']}: ~{s['est']:,} tokens, {s['items']} items: {units}"
        )
    if plan["too_big"]:
        lines.append("  too big for one run: " + ", ".join(plan["too_big"]))
    return "\n".join(lines)


def load_scope(spec: str) -> list[dict[str, Any]]:
    """`scopes.json:N` → the scope's entries."""
    path, _, n = spec.rpartition(":")
    scopes = json.loads(Path(path).read_text(encoding="utf-8"))["scopes"]
    return next(s["entries"] for s in scopes if s["n"] == int(n))


def prefixes_of(entries: list[dict[str, Any]]) -> list[str]:
    return [p for e in entries for p in e["prefixes"]]


def allows(item: dict[str, Any], entries: list[dict[str, Any]]) -> bool:
    """Is this reading item in the scope (by path, and by part)?"""
    return any(
        matches(item["relpath"], e["prefixes"]) and e["part"] in (None, part_of(item))
        for e in entries
    )
