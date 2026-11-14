"""Published relations between provisions (docs/DATA_FORMAT.md §Relation file,
docs/SQLITE.md §Relations).

A relation source is one table an issuer printed, such as the FAA's
former-to-new cross-reference for Part 23 at Amendment 23-64. Every row's
former side is read at the source's `from` revision and its new side at its
`to` revision, and both must be in force there. A paragraph that the linked
version lacks is counted, not fatal: the table can be loose, and the row's
printed cells stay beside it.

This module must not touch the certification basis or similarity: a relation
says what an issuer published about two provisions, nothing about an aircraft.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from typing import Any

from certbuild.aircraft import doc_index
from certbuild.lookups import issuer_id_for
from certbuild.provisions import document_id_for
from certbuild.resolve import DocIndex
from certbuild.sources import Source, integrity_context
from certbuild.text.paragraphs import paragraph_ref_paths


def check_relation_paths(relations: list[Source]) -> list[str]:
    """A source lives at relations/{issuer}/{slug}.json."""
    errors: list[str] = []
    for s in relations:
        want = f"{s.doc['issuer'].lower()}/{s.doc['slug']}"
        got = f"{s.path.parent.name}/{s.path.stem}"
        if got != want:
            errors.append(f"{s.path}: expected at relations/{want}.json")
    return errors


@dataclass
class ParagraphCounts:
    verified: int = 0
    unmatched: int = 0
    unverifiable: int = 0
    # Endpoints the side's revision has already deleted (a table can list a
    # provision removed long before it was printed).
    not_in_force: int = 0


@dataclass
class RelationStats:
    """Paragraph checks per source slug (`issuer/slug`)."""

    paragraphs: dict[str, ParagraphCounts] = field(default_factory=dict)


@dataclass(frozen=True)
class _Side:
    doc: DocIndex
    revision_id: int
    ordinal: int
    label: str  # "FAA/23 at 23-63"


def _side(
    conn: sqlite3.Connection, side: dict[str, str], where: str
) -> tuple[_Side | None, list[str]]:
    key = f"{side['issuer']}/{side['document']}"
    doc_id = document_id_for(conn, side["issuer"], side["document"])
    if doc_id is None:
        return None, [f"{where}: unknown document {key}"]
    idx = doc_index(conn, doc_id, side["document"])
    rev = idx.revisions.get(side["at"])
    if rev is None:
        return None, [f"{where}: unknown revision {side['at']!r} in {key}"]
    return _Side(idx, rev[0], rev[1], f"{key} at {side['at']}"), []


def _endpoint(
    side: _Side, endpoint: dict[str, str], counts: ParagraphCounts, where: str
) -> tuple[tuple[int, int | None] | None, list[str]]:
    """(provision id, version in force at the side's revision, or None when
    that revision has already deleted it). A number the document hasn't
    printed by then fails."""
    number = endpoint["number"]
    pid, why = side.doc.provision_at(number, side.ordinal)
    if pid is None:
        return None, [f"{where}: {why}"]
    version = side.doc.pick(pid, side.ordinal, set())
    if version is None:
        return None, [f"{where}: {number} is not yet printed in {side.label}"]
    if version in side.doc.deleted:
        counts.not_in_force += 1
        return (pid, None), []
    return (pid, version), []


def _count_paragraph(
    conn: sqlite3.Connection,
    paragraph: str | None,
    version_id: int | None,
    counts: ParagraphCounts,
) -> None:
    if paragraph is None:
        return
    if version_id is None:
        counts.unverifiable += 1
        return
    paths = {
        p
        for (p,) in conn.execute(
            "SELECT path FROM provision_paragraphs "
            "WHERE provision_version_id = ? AND path IS NOT NULL",
            (version_id,),
        )
    }
    missing = paragraph_ref_paths(paragraph, paths)
    if not paths:
        counts.unverifiable += 1
    elif missing:
        counts.unmatched += 1
    else:
        counts.verified += 1


def _resolve_row(
    conn: sqlite3.Connection,
    row: dict[str, Any],
    sides: tuple[_Side, _Side],
    counts: ParagraphCounts,
    where: str,
) -> tuple[int | None, list[tuple[int, str | None]], list[str]]:
    """(former provision id, new (provision id, paragraph) list, failures)."""
    frm, to = sides
    failures: list[str] = []
    from_pid: int | None = None
    if "from" in row:
        hit, errs = _endpoint(frm, row["from"], counts, f"{where} from")
        failures += errs
        if hit is not None:
            from_pid = hit[0]
            _count_paragraph(conn, row["from"].get("paragraph"), hit[1], counts)
    targets: list[tuple[int, str | None]] = []
    for t in row.get("to", []):
        hit, errs = _endpoint(to, t, counts, f"{where} to {t['number']}")
        failures += errs
        if hit is not None:
            targets.append((hit[0], t.get("paragraph")))
            _count_paragraph(conn, t.get("paragraph"), hit[1], counts)
    return from_pid, targets, failures


def _row_faults(
    row: dict[str, Any],
    from_pid: int | None,
    targets: list[tuple[int, str | None]],
    where: str,
) -> list[str]:
    failures: list[str] = []
    new_ids = [p for p, _ in targets]
    if from_pid is not None and from_pid in new_ids:
        failures.append(f"{where}: relates a provision to itself")
    if len(set(new_ids)) != len(new_ids):
        failures.append(f"{where}: lists the same new provision twice")
    printed = (row["new"], row["new_title"])
    for gap in row.get("to_gaps", []):
        if not any(gap["cited"] in text for text in printed):
            failures.append(f"{where}: gap {gap['cited']!r} is not in the new cells")
    return failures


def _insert_row(
    conn: sqlite3.Connection,
    source_id: int,
    seq: int,
    row: dict[str, Any],
    sides: tuple[_Side, _Side],
    counts: ParagraphCounts,
    where: str,
) -> list[str]:
    from_pid, targets, failures = _resolve_row(conn, row, sides, counts, where)
    failures += _row_faults(row, from_pid, targets, where)
    if failures:
        return failures
    frm, to = sides
    row_id = conn.execute(
        "INSERT INTO relation_rows (source_id, seq, page, former, former_title, "
        "new, new_title, from_document_id, from_provision_id, from_paragraph) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            source_id,
            seq,
            row["page"],
            row["former"],
            row["former_title"],
            row["new"],
            row["new_title"],
            frm.doc.document_id,
            from_pid,
            row.get("from", {}).get("paragraph"),
        ),
    ).lastrowid
    for k, (pid, paragraph) in enumerate(targets):
        conn.execute(
            "INSERT INTO relation_targets (row_id, seq, source_id, to_document_id, "
            "to_provision_id, to_paragraph) VALUES (?, ?, ?, ?, ?, ?)",
            (row_id, k, source_id, to.doc.document_id, pid, paragraph),
        )
    for k, gap in enumerate(row.get("to_gaps", [])):
        conn.execute(
            "INSERT INTO relation_target_gaps (row_id, seq, cited, reason) "
            "VALUES (?, ?, ?, ?)",
            (row_id, k, gap["cited"], gap["reason"]),
        )
    return []


def _duplicate_rows(rows: list[dict[str, Any]], label: str) -> list[str]:
    """Two rows that say exactly the same thing are an extraction fault."""
    seen: dict[str, int] = {}
    errors: list[str] = []
    for seq, row in enumerate(rows):
        key = repr((row.get("from"), row.get("to"), row.get("to_gaps")))
        if key in seen:
            errors.append(f"{label} row {seq}: repeats row {seen[key]}")
        seen.setdefault(key, seq)
    return errors


def insert_relations(
    conn: sqlite3.Connection, relations: list[Source], stats: RelationStats
) -> list[str]:
    """Insert every source and its rows; return every failure."""
    failures: list[str] = []
    for s in relations:
        doc = s.doc
        label = f"relation {doc['issuer']}/{doc['slug']}"
        frm, errs_f = _side(conn, doc["from"], f"{label} from")
        to, errs_t = _side(conn, doc["to"], f"{label} to")
        failures += errs_f + errs_t + _duplicate_rows(doc["rows"], label)
        if frm is None or to is None:
            continue
        counts = stats.paragraphs.setdefault(
            f"{doc['issuer']}/{doc['slug']}", ParagraphCounts()
        )
        with integrity_context(s.path):
            source_id = conn.execute(
                "INSERT INTO relation_sources (issuer_id, slug, kind, title, "
                "published_in, publication_cite, published_on, source_url, note, "
                "from_document_id, from_revision_id, to_document_id, to_revision_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    issuer_id_for(conn, doc["issuer"]),
                    doc["slug"],
                    doc["kind"],
                    doc["title"],
                    doc.get("published_in"),
                    doc["publication_cite"],
                    doc["published_on"],
                    doc["source_url"],
                    doc.get("note"),
                    frm.doc.document_id,
                    frm.revision_id,
                    to.doc.document_id,
                    to.revision_id,
                ),
            ).lastrowid
            assert source_id is not None
            for seq, row in enumerate(doc["rows"]):
                failures += _insert_row(
                    conn, source_id, seq, row, (frm, to), counts, f"{label} row {seq}"
                )
    return failures


def relation_report(conn: sqlite3.Connection, stats: RelationStats) -> dict[str, Any]:
    """Per source: rows, links, gaps, rows with no new or no former provision,
    and the paragraph checks."""
    out: dict[str, Any] = {}
    for sid, key, kind in conn.execute(
        "SELECT s.id, i.code || '/' || s.slug, s.kind FROM relation_sources s "
        "JOIN issuers i ON i.id = s.issuer_id ORDER BY 2"
    ):
        rows, no_from, no_new = conn.execute(
            "SELECT count(*), sum(from_provision_id IS NULL), "
            "sum(NOT EXISTS (SELECT 1 FROM relation_targets t WHERE t.row_id = r.id) "
            "    AND NOT EXISTS (SELECT 1 FROM relation_target_gaps g "
            "                    WHERE g.row_id = r.id)) "
            "FROM relation_rows r WHERE r.source_id = ?",
            (sid,),
        ).fetchone()
        links, pairs = conn.execute(
            "SELECT count(*), count(DISTINCT r.from_provision_id || '-' || t.to_provision_id) "
            "FROM relation_targets t JOIN relation_rows r ON r.id = t.row_id "
            "WHERE t.source_id = ?",
            (sid,),
        ).fetchone()
        gaps = dict(
            conn.execute(
                "SELECT g.reason, count(*) FROM relation_target_gaps g "
                "JOIN relation_rows r ON r.id = g.row_id WHERE r.source_id = ? "
                "GROUP BY g.reason ORDER BY g.reason",
                (sid,),
            ).fetchall()
        )
        p = stats.paragraphs.get(key, ParagraphCounts())
        out[key] = {
            "kind": kind,
            "rows": rows,
            "links": links,
            "provision_pairs": pairs,
            "gaps": gaps,
            "rows_without_former": no_from or 0,
            "rows_without_new": no_new or 0,
            "paragraphs_verified": p.verified,
            "paragraphs_unmatched": p.unmatched,
            "paragraphs_unverifiable": p.unverifiable,
            "endpoints_not_in_force": p.not_in_force,
        }
    return out
