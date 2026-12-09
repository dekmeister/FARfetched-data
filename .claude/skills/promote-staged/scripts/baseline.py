"""Known-good bases for new content: diff against what data/ already holds.

New content was read whole (full mode) even when data/ already holds a close
relative. data/ is published and was read when it went in, so it is the
known-good starting point. A reader then needs only what differs from it:

  version  an added version of a provision whose previous version (in the
           staged file's order) is in data/. The base is that previous
           version as staged: its own change from data/, if any, is read as
           a diff item of the same file, so the chain of reading holds. The
           hunks are then the amendment, and words carried over from the
           base are trusted as the base.
  tcb      a new TCB (new aircraft file, or one added to a file) whose TCDS
           (issuer and number) is in data/ under any file or revision. The
           base is the same revision if data/ has it (another model sharing
           the sheet), else the latest revision. Basis lines are matched by
           raw_reference, as delta.py does.

A diff is no cheaper than reading the whole thing when most of it changed:
over MAX_CHANGED of the words (or lines) changed, the item stays in full
mode. What carried-over text can't catch: an amendment the extractor missed
altogether shows no hunk. That is an extraction-wide defect, and audit-data
covers it.
"""

from __future__ import annotations

import difflib
import json
from pathlib import Path
from typing import Any

MAX_CHANGED = 0.5


def changed_share(old: str, new: str) -> float:
    """Share of the new text's words that a word diff changes."""
    a, b = old.split(), new.split()
    if not b:
        return 1.0
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    changed = sum(
        max(i2 - i1, j2 - j1)
        for op, i1, i2, j1, j2 in sm.get_opcodes()
        if op != "equal"
    )
    return min(1.0, changed / len(b))


def version_base(
    new_doc: dict[str, Any] | None, old_doc: dict[str, Any] | None, des: str
) -> dict[str, Any] | None:
    """The version before `des` in the staged file, if data/ has it too."""
    versions = (new_doc or {}).get("versions", [])
    in_data = {v.get("designator") for v in (old_doc or {}).get("versions", [])}
    i = next((n for n, v in enumerate(versions) if v.get("designator") == des), None)
    if not i:  # not found, or the first version: nothing before it
        return None
    prev = versions[i - 1]
    if prev.get("designator") not in in_data or not prev.get("text"):
        return None
    return prev


def tcds_index(data: Path) -> dict[tuple[str, str], list[tuple[str, dict[str, Any]]]]:
    """(issuer, tcds_number) → [(relpath, tcb)] for every TCB in data/aircraft."""
    out: dict[tuple[str, str], list[tuple[str, dict[str, Any]]]] = {}
    for p in sorted((data / "aircraft").glob("*/*.json")):
        rel = p.relative_to(data).as_posix()
        for tcb in json.loads(p.read_text(encoding="utf-8")).get("tcb", []):
            t = tcb["tcds"]
            out.setdefault((t["issuer"], t["tcds_number"]), []).append((rel, tcb))
    return out


def tcb_base(
    tcb: dict[str, Any], index: dict[tuple[str, str], list[tuple[str, dict]]]
) -> tuple[str, dict[str, Any]] | None:
    """The closest TCB of the same TCDS in data/: same revision first, then
    the latest revision date. Ties go to the first file in path order."""
    t = tcb["tcds"]
    cands = index.get((t["issuer"], t["tcds_number"]), [])
    if not cands:
        return None
    same = [c for c in cands if c[1]["tcds"].get("revision") == t.get("revision")]
    if same:
        return same[0]
    return max(cands, key=lambda c: str(c[1]["tcds"].get("revision_date") or ""))


def _strip_order(line: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in line.items() if k != "display_order"}


def basis_diff(old: dict[str, Any], new: dict[str, Any]) -> dict[str, list[Any]]:
    """Basis lines added, removed and re-parsed, keyed by raw_reference."""
    ol = {ln.get("raw_reference"): ln for ln in old.get("certification_basis", [])}
    nl = {ln.get("raw_reference"): ln for ln in new.get("certification_basis", [])}
    return {
        "lines_added": [nl[r] for r in nl if r not in ol],
        "lines_removed": [ol[r] for r in ol if r not in nl],
        "lines_changed": [
            {"old": ol[r], "new": nl[r]}
            for r in nl
            if r in ol and _strip_order(ol[r]) != _strip_order(nl[r])
        ],
    }


def basis_share(diff: dict[str, list[Any]], new: dict[str, Any]) -> float:
    """Share of the new TCB's lines that are added or re-parsed."""
    n = len(new.get("certification_basis", []))
    if not n:
        return 1.0
    return min(1.0, (len(diff["lines_added"]) + len(diff["lines_changed"])) / n)
