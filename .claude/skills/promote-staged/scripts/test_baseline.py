"""baseline.py (known-good bases) and patterns.py (rewrite patterns). Run:

    PYTHONPATH=.:.claude/skills/audit-data/scripts uv run pytest \
        .claude/skills/promote-staged/scripts/
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import baseline  # noqa: E402
import items  # noqa: E402
import patterns  # noqa: E402

REL = "documents/zz/doc/1.json"
WORDS = " ".join(f"w{i}" for i in range(40))


def _write(root: Path, rel: str, obj: dict) -> None:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(json.dumps(obj), encoding="utf-8")


def _doc(*versions: tuple[str, str]) -> dict:
    return {"versions": [{"designator": d, "text": t} for d, t in versions]}


def _added_row() -> dict:
    return {
        "relpath": REL,
        "status": "changed",
        "class": ["versions-added"],
        "changes": [{"versions_added": ["A2"]}],
    }


def test_added_version_is_diffed_against_the_one_before(tmp_path: Path) -> None:
    staged, data = tmp_path / "s", tmp_path / "d"
    _write(data, REL, _doc(("A1", WORDS)))
    _write(staged, REL, _doc(("A1", WORDS), ("A2", WORDS.replace("w7", "seven"))))
    (out,) = items.document_items(_added_row(), staged, data)
    assert (out["mode"], out["reason"], out["base"]) == (
        "diff",
        "amended",
        {"designator": "A1"},
    )
    assert out["changed"] == [
        {
            "before": "w0 w1 w2 w3 w4 w5 w6",
            "base": "w7",
            "staged": "seven",
            "after": "w8 w9 w10 w11 w12 w13 w14 w15 w16 w17 w18 w19",
        }
    ]


def test_mostly_rewritten_or_baseless_version_is_read_whole(tmp_path: Path) -> None:
    staged, data = tmp_path / "s", tmp_path / "d"
    _write(data, REL, _doc(("A1", WORDS)))
    _write(staged, REL, _doc(("A1", WORDS), ("A2", "entirely new text here")))
    (out,) = items.document_items(_added_row(), staged, data)
    assert (out["mode"], out["reason"]) == ("full", "versions-added")
    # the version before A2 isn't in data/: no known-good base
    _write(data, REL, _doc(("A0", WORDS)))
    _write(staged, REL, _doc(("A0", WORDS), ("A1", WORDS), ("A2", WORDS + " x")))
    (out,) = items.document_items(_added_row(), staged, data)
    assert out["mode"] == "full"


def _tcb(rev: str, date: str, lines: list[str]) -> dict:
    return {
        "tcds": {
            "issuer": "FAA",
            "tcds_number": "A1",
            "revision": rev,
            "revision_date": date,
        },
        "certification_basis": [
            {"display_order": i, "raw_reference": r} for i, r in enumerate(lines)
        ],
    }


def test_new_tcb_is_diffed_against_the_closest_copy(tmp_path: Path) -> None:
    lines = [f"line {i}" for i in range(6)]
    data, staged = tmp_path / "d", tmp_path / "s"
    _write(data, "aircraft/m/old.json", {"tcb": [_tcb("3", "2020-01-01", lines)]})
    _write(data, "aircraft/m/older.json", {"tcb": [_tcb("2", "2019-01-01", lines)]})
    _write(
        staged,
        "aircraft/m/new.json",
        {"tcb": [_tcb("4", "2024-01-01", lines + ["line 6"])]},
    )
    row = {
        "relpath": "aircraft/m/new.json",
        "status": "new",
        "changes": [{"tcb": ["FAA A1"]}],
    }
    bases = baseline.tcds_index(data)
    (out,), _ = items.aircraft_items(row, staged, set(), bases)
    assert (out["mode"], out["reason"]) == ("diff", "tcb-rebased")
    assert out["base"]["relpath"] == "aircraft/m/old.json"  # latest revision
    assert [ln["raw_reference"] for ln in out["changed"]["lines_added"]] == ["line 6"]
    # mostly new lines: read whole
    _write(
        staged,
        "aircraft/m/new.json",
        {"tcb": [_tcb("4", "2024-01-01", ["a", "b", "c", "line 0"])]},
    )
    (out,), _ = items.aircraft_items(row, staged, set(), bases)
    assert (out["mode"], out["reason"]) == ("full", "new-file")


def _words_item(n: int, hunks: list[tuple[str, str]], **kw: object) -> dict:
    rel = f"documents/faa/23/{n}.json"
    hs = [{"before": "b", "data": d, "staged": s, "after": "a"} for d, s in hunks]
    return {
        "mode": "diff",
        "reason": "words",
        "relpath": rel,
        "relpaths": [rel],
        "designator": "23-0",
        "changed": hs,
        "hunks_total": len(hs),
        "all_hunks": hs,
        "source_context": [],
        "extracted": [],
        "source": [],
        "group": "faa/23",
        "source_key": rel,
        **kw,
    }


def test_common_substitutions_fold_into_one_sampled_pattern() -> None:
    its = [_words_item(n, [(",", "V_{S1},")]) for n in range(5)]
    its.append(_words_item(5, [("", "V_{S1}"), ("3", "8")]))  # keeps "3" → "8"
    its.append(_words_item(6, [("", "V_{S1}")], hits=["new hit"]))  # read whole
    its.append(_words_item(7, [("x", "y")]))  # rare: not a pattern
    out, pats = patterns.fold(its, random.Random(0))
    (p,) = pats
    assert p["pattern"] == {"data": "", "staged": "V_{S1}"}
    assert (p["occurrences"], p["files"], len(p["samples"])) == (6, 6, 3)
    assert [i["relpath"].split("/")[-1] for i in out] == ["5.json", "6.json", "7.json"]
    kept = out[0]
    assert [h["staged"] for h in kept["changed"]] == ["8"]
    assert kept["patterns_folded"] == 1
    assert out[1]["hunks_total"] == 1 and "patterns_folded" not in out[1]
    assert all("all_hunks" not in i for i in out)


def test_patterns_stay_within_one_document() -> None:
    its = [_words_item(n, [("", "β")]) for n in range(3)]
    other = [
        {**_words_item(n, [("", "β")]), "relpath": f"documents/faa/25/{n}.json"}
        for n in range(3)
    ]
    _, pats = patterns.fold(its + other, random.Random(0))
    assert pats == []


def test_bare_punctuation_is_never_a_pattern() -> None:
    its = [_words_item(n, [("", "|")]) for n in range(6)]
    out, pats = patterns.fold(its, random.Random(0))
    assert pats == [] and len(out) == 6
