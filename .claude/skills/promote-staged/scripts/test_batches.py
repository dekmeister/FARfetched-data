"""items.py and batches.py on the delta.py row shapes. Not in the repo's
testpaths; run:

    PYTHONPATH=.:.claude/skills/audit-data/scripts uv run pytest \
        .claude/skills/promote-staged/scripts/
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import batches  # noqa: E402
import items  # noqa: E402
import packing  # noqa: E402
import scopes  # noqa: E402


def _tcb(issuer: str, number: str, raw: str = "14 CFR Part 23") -> dict[str, object]:
    return {
        "tcds": {"issuer": issuer, "tcds_number": number, "revision": "1"},
        "certification_basis": [{"raw_reference": raw}],
    }


@pytest.fixture
def staged(tmp_path: Path) -> Path:
    for rel, tcbs in {
        "aircraft/m/new.json": [_tcb("FAA", "A00071CE")],
        "aircraft/m/old.json": [
            _tcb("FAA", "A1", "Part 23 amdt 2"),
            _tcb("EASA", "E1"),
            _tcb("FAA", "SAME"),
        ],
    }.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(json.dumps({"tcb": tcbs}), encoding="utf-8")
    return tmp_path


def test_new_file_row(staged: Path) -> None:
    row = {
        "relpath": "aircraft/m/new.json",
        "status": "new",
        "changes": [{"tcb": ["FAA A00071CE"]}],
    }
    out, notes = items.aircraft_items(row, staged, set())
    assert [(i["mode"], i["reason"], i["tcds"]["tcds_number"]) for i in out] == [
        ("full", "new-file", "A00071CE")
    ]
    assert notes == []


def test_new_tcb_identical_to_data_is_skipped(staged: Path) -> None:
    row = {
        "relpath": "aircraft/m/new.json",
        "status": "new",
        "changes": [{"tcb": ["FAA A00071CE"]}],
    }
    known = {items._tcb_sig(_tcb("FAA", "A00071CE"))}
    out, notes = items.aircraft_items(row, staged, known)
    assert out == [] and "identical" in notes[0]


def test_changed_file_row(staged: Path) -> None:
    line_change = {
        "tcb": "FAA A1",
        "lines_added": [{"raw_reference": "Part 23 amdt 2"}],
        "lines_removed": [{"raw_reference": "Part 23"}],
    }
    holder_only = {"tcb": "FAA SAME", "tcds": [{}, {"holder": "X"}]}
    row = {
        "relpath": "aircraft/m/old.json",
        "status": "changed",
        "changes": [
            {"top_fields": {"model": ["a", "b"]}},
            line_change,
            holder_only,
            {"tcb_added": "EASA E1"},
            {"tcb_removed": "FAA GONE"},
        ],
    }
    out, _ = items.aircraft_items(row, staged, set())
    got = [(i["mode"], i["reason"], i["tcds"]["tcds_number"]) for i in out]
    assert got == [("full", "tcb-added", "E1"), ("diff", "basis-lines", "A1")]
    diff = out[1]
    assert diff["changed"]["lines_added"][0]["raw_reference"] == "Part 23 amdt 2"
    assert diff["unchanged_lines"] == 0


def test_dedup_merges_shared_tcds() -> None:
    a = {
        "relpath": "aircraft/m/a.json",
        "relpaths": ["aircraft/m/a.json"],
        "group": "m",
        "mode": "diff",
        "x": 1,
    }
    b = {
        **a,
        "relpath": "aircraft/n/b.json",
        "relpaths": ["aircraft/n/b.json"],
        "group": "n",
    }
    merged = items.dedup([a, b])
    assert len(merged) == 1 and merged[0]["relpaths"] == [
        "aircraft/m/a.json",
        "aircraft/n/b.json",
    ]


def test_word_hunks_have_context() -> None:
    h = items.word_hunks("one two three four", "one two 3 four")
    assert h == [{"before": "one two", "data": "three", "staged": "3", "after": "four"}]


def test_hits_match_by_designator(tmp_path: Path) -> None:
    checks = tmp_path / "c.tsv"
    checks.write_text(
        "length-jump\tdocuments/faa/25/F25.json\t25-142\tx\n", encoding="utf-8"
    )
    scan = tmp_path / "s.tsv"
    scan.write_text(
        "check\tissuer\tdocument\tkey\tdesignator\tfield\tmatch\tcontext\n"
        "stray-symbols\tFAA\t26\t1\t26-0\ttext\t`\tctx\n",
        encoding="utf-8",
    )
    hits = batches.load_hits([checks, scan])
    assert set(hits) == {
        ("documents/faa/25/F25.json", "25-142"),
        ("documents/faa/26/1.json", "26-0"),
    }


def _item(mode: str, reason: str, n: int, size: int = 100) -> dict[str, object]:
    rel = f"documents/faa/23/{n}.json"
    return {
        "mode": mode,
        "reason": reason,
        "relpath": rel,
        "relpaths": [rel],
        "group": "faa/23",
        "source_key": rel,
        "pad": "x" * size,
    }


def test_pack_respects_token_target_and_modes() -> None:
    its = [_item("diff", "words", n, 40_000) for n in range(3)] + [
        _item("field", "field-flag", 9)
    ]
    packed = batches.pack(its, 40_000)
    assert [len(b) for b in packed] == [1, 1, 1, 1]
    assert packed[0][0]["mode"] == "field"


def test_pack_mixes_modes_of_one_family_and_fills_leftovers() -> None:
    a = [_item("diff", "words", n) for n in range(2)] + [
        _item("field", "field-flag", 5),
        _item("figure", "figure-flag", 6),
    ]
    b = {**_item("diff", "words", 7), "relpath": "documents/easa/cs-25/1.json"}
    b["source_key"] = b["relpath"]
    packed = packing.pack(a + [b], 110_000)
    assert len(packed) == 1  # one reader: family leftovers share the batch
    assert packing.modes_of(packed[0]) == ["field", "diff", "figure"]


def test_pack_weighted_item_limit() -> None:
    its = [_item("full", "new-file", n) for n in range(5)]
    assert [len(b) for b in packing.pack(its, 10**9)] == [4, 1]  # MAX_ITEMS full = 4
    mixed = [_item("diff", "words", n) for n in range(12)] + [
        _item("full", "new-file", n) for n in range(3)
    ]
    # 12/24 + 2/4 = 1.0 fits; the third full item does not
    assert [len(b) for b in packing.pack(mixed, 10**9)] == [14, 1]


def test_same_hunks_across_versions_are_one_item() -> None:
    def v(des: str, ctx: str) -> dict[str, object]:
        return {
            **_item("diff", "layout-only", 1),
            "designator": des,
            "title": f"t {des}",
            "changed": [{"before": "a", "data": "b", "staged": "c"}],
            "hunks_total": 1,
            "source_context": [{"slice": ctx}],
        }

    out = items.merge_same_hunks([v("25-1", "x"), v("25-2", "y"), v("25-3", "z")])
    assert len(out) == 1
    one = out[0]
    assert one["family_size"] == 3
    assert [a["designator"] for a in one["also"]] == ["25-2", "25-3"]
    assert [s["slice"] for s in one["source_context"]] == ["x", "z"]
    other = {**v("25-4", "q"), "changed": [{"before": "a", "data": "b", "staged": "d"}]}
    assert len(items.merge_same_hunks([v("25-1", "x"), other])) == 2


def _unit_item(rel: str, reason: str, size: int) -> dict[str, object]:
    return {
        "mode": "diff",
        "reason": reason,
        "relpath": rel,
        "relpaths": [rel],
        "source_key": rel,
        "pad": "x" * size,
    }


def test_scopes_pack_units_split_big_ones_and_filter(tmp_path: Path) -> None:
    picked = [
        _unit_item("documents/easa/cs-25/1.json", "words", 30_000),
        _unit_item("documents/easa/cs-25/2.json", "layout-only", 1_600_000),
        _unit_item("documents/faa/23/1.json", "words", 20_000),
        _unit_item("aircraft/bell/a.json", "basis-lines", 20_000),
        _unit_item("deviations/faa/1.json", "deviation-new", 1_000),
    ]
    rows = [
        {"relpath": "aircraft/bell/a.json", "status": "new"},
        {"relpath": "aircraft/bell/b.json", "status": "changed"},
    ]
    plan = scopes.build(picked, rows, 250_000, 110_000)
    names = [[(e["unit"], e["part"]) for e in s["entries"]] for s in plan["scopes"]]
    assert names[0][0] == ("documents/easa/cs-25", "main")
    assert ("documents/easa/cs-25", "samples") in [x for n in names for x in n]
    assert plan["too_big"] == ["documents/easa/cs-25 (samples)"]
    assert all(s["est"] <= 250_000 or len(s["entries"]) == 1 for s in plan["scopes"])
    air = next(e for s in plan["scopes"] for e in s["entries"] if "bell" in e["unit"])
    assert air["unit"] == "aircraft/bell/new" and air["prefixes"] == [
        "aircraft/bell/a.json"
    ]
    dev = plan["scopes"][-1]["entries"][-1]
    assert dev["unit"] == "deviations/faa"  # deviations last
    # path + part filtering and the spec loader
    path = tmp_path / "scopes.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    first = scopes.load_scope(f"{path}:1")
    assert scopes.allows(picked[0], first) and not scopes.allows(picked[1], first)
    assert not scopes.allows(picked[2], first) or any(
        e["unit"] == "documents/faa/23" for e in first
    )
    assert scopes.matches("figures/easa/cs-25/ab.png", ["figures/easa/cs-25/"])
    assert not scopes.matches("figures/easa/cs-250/ab.png", ["figures/easa/cs-25/"])


def test_downscale_shrinks_samples_first() -> None:
    pools = {
        "must": [_item("diff", "words", 0)],
        "fields": {},
        "optional": {
            "layout-only": [
                _item("diff", "layout-only", n, 8_000) for n in range(1, 9)
            ],
            "markup-only": [],
            "new-file": [],
        },
    }
    args = batches.parse_args(["--delta", "d", "--out-dir", "o", "--budget", "40000"])
    out, settings, steps = batches.plan_batches(args, pools)
    assert steps and steps[0] == "class_sample=4"
    assert any(i["reason"] == "words" for b in out for i in b)
    assert batches.total(out) <= 40_000 or settings["class_sample"] == 0


def test_deviation_records_are_sampled_and_fields_pooled(tmp_path: Path) -> None:
    rel = "deviations/easa/1.json"
    rec = {
        "issuer": "EASA",
        "record_id": "1",
        "kind": "elos",
        "stage": "final",
        "title": "T",
    }
    (tmp_path / rel).parent.mkdir(parents=True)
    (tmp_path / rel).write_text(json.dumps(rec), encoding="utf-8")
    row = {"relpath": rel, "kind": "deviation", "status": "new", "class": ["new-file"]}
    item = items.deviation_item(row, tmp_path)
    assert (
        item is not None
        and item["mode"] == "full"
        and item["reason"] == "deviation-new"
    )
    assert batches.est(item) >= batches.BASE["full-dev"]
    assert items.deviation_item({**row, "status": "changed"}, tmp_path) is None
    fields_path = tmp_path / "fields.jsonl"
    lines = [
        {
            "relpaths": [rel],
            "field": f,
            "where": "file",
            "old": None,
            "new": "v",
            "status": "ok",
            "note": "",
            "source": None,
            "excerpt": None,
            "kind": k,
        }
        for f, k in [
            ("deviation.title", "listed"),
            ("deviation.make", "listed"),
            ("deviation.stage", "derived"),
            ("deviation.kind", "derived"),
        ]
    ]
    fields_path.write_text(
        "".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8"
    )
    flags, passes = batches.field_items(fields_path)
    assert not flags
    assert set(passes) == {batches.LISTED_POOL, "deviation.stage"}
    assert len(passes[batches.LISTED_POOL]) == 2


def test_cited_passes_have_their_own_small_sample(tmp_path: Path) -> None:
    def line(n: int, status: str) -> dict[str, object]:
        return {
            "relpaths": [f"documents/caa/car-3/{n}.json"],
            "field": "publication_cite",
            "where": f"version CAR3-{n}",
            "old": None,
            "new": f"17 FR {n}",
            "status": status,
            "note": "",
            "source": f"FR-{n}.txt p.1",
            "excerpt": {"text": "page"},
            "kind": "cited",
        }

    fields_path = tmp_path / "fields.jsonl"
    rows = [line(n, "ok") for n in range(10)] + [line(99, "flag")]
    fields_path.write_text("".join(json.dumps(r) + "\n" for r in rows), "utf-8")
    flags, passes = batches.field_items(fields_path)
    assert len(flags) == 1 and flags[0]["excerpt"] == {"text": "page"}
    assert set(passes) == {batches.CITED_POOL} and len(passes[batches.CITED_POOL]) == 10
    pools = {
        "must": flags,
        "fields": passes,
        "optional": {"layout-only": [], "markup-only": [], "new-file": []},
    }
    s = {
        "field_sample": 20,
        "cite_sample": 4,
        "class_sample": 8,
        "new_docs": 24,
        "dev_sample": 16,
    }
    picked = batches.select(pools, s, 0)
    assert sum(i["reason"] == "field-sample" for i in picked) == 4
