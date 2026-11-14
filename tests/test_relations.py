"""Published relations (docs/DATA_FORMAT.md §Relation file, docs/SQLITE.md
§Relations): each row's sides resolve at the source's revisions, and faults
fail the build."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import factories as fx
import pytest

from certbuild.errors import BuildError
from certbuild.pipeline import build, check

OLD = fx.faa_part("23", [0, 45, 63])
NEW = fx.document(
    "FAA", "23-amdt64", [("23-64", 64, "2017-08-30")], code="14 CFR 23 (Amdt 64+)"
)
PROVISIONS = [
    fx.provision("FAA", "23", "21", [fx.version("23-0")]),
    fx.provision("FAA", "23", "301", [fx.version("23-0", text="(a) One.\n(b) Two.")]),
    fx.provision("FAA", "23", "179", [fx.version("23-0"), fx.deleted("23-45")]),
    fx.provision("FAA", "23-amdt64", "2100", [fx.version("23-64")]),
    fx.provision(
        "FAA", "23-amdt64", "2230", [fx.version("23-64", text="(a) A.\n(b) B.")]
    ),
]


def _stage(tmp_path: Path, *sources: dict[str, Any]) -> Path:
    data = fx.stage(tmp_path, [OLD, NEW], PROVISIONS)
    fx.stage_relations(data, list(sources))
    return data


def _build(tmp_path: Path, *sources: dict[str, Any]) -> tuple[Path, dict[str, Any]]:
    out = tmp_path / "cert_basis.sqlite"
    report = build(_stage(tmp_path, *sources), out)
    return out, dict(report)


def _fails(tmp_path: Path, *sources: dict[str, Any]) -> str:
    with pytest.raises(BuildError) as ei:
        _build(tmp_path, *sources)
    assert not (tmp_path / "cert_basis.sqlite").exists()
    return str(ei.value)


def _n(number: str, paragraph: str | None = None) -> dict[str, str]:
    return {"number": number, **({"paragraph": paragraph} if paragraph else {})}


def test_rows_targets_and_gaps_are_inserted(tmp_path: Path) -> None:
    rows = [
        fx.relation_row(_n("21"), [_n("2100")]),
        fx.relation_row(_n("301", "(a)"), [_n("2230", "(a)(b)"), _n("2100")]),
        fx.relation_row(_n("301", "(b)"), new="Means of Compliance"),
        fx.relation_row(
            None,
            None,
            new="",
            new_title="Intent covered under Part 34.",
            to_gaps=[{"cited": "Part 34", "reason": "doc_not_in_dataset"}],
        ),
    ]
    db, report = _build(tmp_path, fx.relation(rows))
    with sqlite3.connect(db) as conn:
        links = conn.execute(
            "SELECT r.seq, f.number, r.from_paragraph, t.seq, n.number, t.to_paragraph "
            "FROM relation_rows r "
            "LEFT JOIN provisions f ON f.id = r.from_provision_id "
            "JOIN relation_targets t ON t.row_id = r.id "
            "JOIN provisions n ON n.id = t.to_provision_id ORDER BY r.seq, t.seq"
        ).fetchall()
        gaps = conn.execute("SELECT cited, reason FROM relation_target_gaps").fetchall()
        source = conn.execute(
            "SELECT s.kind, fr.designator, tr.designator FROM relation_sources s "
            "JOIN document_revisions fr ON fr.id = s.from_revision_id "
            "JOIN document_revisions tr ON tr.id = s.to_revision_id"
        ).fetchone()
    assert links == [
        (0, "21", None, 0, "2100", None),
        (1, "301", "(a)", 0, "2230", "(a)(b)"),
        (1, "301", "(a)", 1, "2100", None),
    ]
    assert gaps == [("Part 34", "doc_not_in_dataset")]
    assert source == ("succession", "23-63", "23-64")
    counts = report["relations"]["FAA/part23-amdt64"]
    assert counts["rows"] == 4
    assert counts["links"] == 3
    assert counts["rows_without_former"] == 1
    assert counts["rows_without_new"] == 1
    assert counts["paragraphs_verified"] == 3
    assert report["tables"]["relation_targets"] == 3


def test_endpoint_deleted_before_the_revision_is_counted(tmp_path: Path) -> None:
    _db, report = _build(
        tmp_path, fx.relation([fx.relation_row(_n("179"), [_n("2100")])])
    )
    assert report["relations"]["FAA/part23-amdt64"]["endpoints_not_in_force"] == 1


def test_unmatched_paragraph_is_counted_not_fatal(tmp_path: Path) -> None:
    _db, report = _build(
        tmp_path, fx.relation([fx.relation_row(_n("301", "(z)"), [_n("2230")])])
    )
    assert report["relations"]["FAA/part23-amdt64"]["paragraphs_unmatched"] == 1


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (fx.relation_row(_n("9999"), [_n("2100")]), "row 0 from"),
        (fx.relation_row(_n("21"), [_n("2999")]), "row 0 to 2999"),
        (
            fx.relation_row(_n("21"), [_n("2100"), _n("2100", "(a)")]),
            "the same new provision twice",
        ),
        (
            fx.relation_row(
                _n("21"), to_gaps=[{"cited": "Part 34", "reason": "doc_not_in_dataset"}]
            ),
            "gap 'Part 34' is not in the new cells",
        ),
    ],
)
def test_bad_rows_fail(tmp_path: Path, row: dict[str, Any], message: str) -> None:
    assert message in _fails(tmp_path, fx.relation([row]))


def test_repeated_row_fails(tmp_path: Path) -> None:
    row = fx.relation_row(_n("21"), [_n("2100")])
    assert "row 1: repeats row 0" in _fails(tmp_path, fx.relation([row, row]))


def test_self_relation_fails(tmp_path: Path) -> None:
    src = fx.relation(
        [fx.relation_row(_n("21"), [_n("21")])],
        to={"issuer": "FAA", "document": "23", "at": "23-63"},
    )
    assert "relates a provision to itself" in _fails(tmp_path, src)


def test_unknown_revision_fails(tmp_path: Path) -> None:
    src = fx.relation([fx.relation_row(_n("21"), [_n("2100")])])
    src["from"] = {"issuer": "FAA", "document": "23", "at": "23-99"}
    assert "unknown revision '23-99'" in _fails(tmp_path, src)


def test_path_must_match_slug(tmp_path: Path) -> None:
    data = _stage(tmp_path, fx.relation([fx.relation_row(_n("21"), [_n("2100")])]))
    src = data / "relations" / "faa" / "part23-amdt64.json"
    src.rename(src.with_name("other.json"))
    assert any("expected at relations/faa/part23-amdt64.json" in e for e in check(data))


def test_row_needs_a_side(tmp_path: Path) -> None:
    row = {"page": 1, "former": "", "former_title": "", "new": "", "new_title": ""}
    data = _stage(tmp_path, fx.relation([row]))
    assert check(data)


def test_schema_rejects_unknown_field(tmp_path: Path) -> None:
    src = fx.relation([fx.relation_row(_n("21"), [_n("2100")])])
    data = _stage(tmp_path, src)
    path = data / "relations" / "faa" / "part23-amdt64.json"
    path.write_text(json.dumps({**src, "extra": 1}))
    assert check(data)
