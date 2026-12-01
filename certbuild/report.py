"""The build report (cert_basis_report.json) and git state (docs/SQLITE.md §Build).

Report-only: nothing here goes into the SQLite contract except through
pipeline.py.
"""

from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path
from typing import Any, TypedDict

from certbuild.aircraft import ParagraphRefStats
from certbuild.citations import CitationStats, citation_report
from certbuild.figures import figure_report
from certbuild.ddl import SCHEMA_VERSION
from certbuild.provisions import TextStats
from certbuild.relations import RelationStats, relation_report
from certbuild.search import search_report
from certbuild.similarity import similarity_report


def git_sha(data_dir: Path) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(data_dir), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.strip() or None


def git_dirty_paths(data_dir: Path) -> list[str] | None:
    """Uncommitted changes under data_dir (repo-relative), or None outside git.

    Reported, not stored in the DB: build_info.git_sha names HEAD, and this
    says whether the build also included files HEAD doesn't have.
    """
    try:
        out = subprocess.run(
            ["git", "-C", str(data_dir), "status", "--porcelain=v1", "-z"]
            + ["--untracked-files=all", "--", "."],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    paths: list[str] = []
    fields = iter(out.stdout.split("\0"))
    for entry in fields:
        if not entry:
            continue
        paths.append(entry[3:])
        if "R" in entry[:2] or "C" in entry[:2]:
            next(fields, None)  # the rename/copy source follows
    return sorted(paths)


class EntryCoverage(TypedDict):
    entries: int
    with_references: int
    without_references: int


class Unresolved(TypedDict):
    total: int
    resolve_to_nothing: int


class Coverage(TypedDict):
    """How much of each certification basis has references at all.

    This counts whether references exist, not whether they are right: a model
    with references can still point at the wrong provision.
    """

    entries: dict[str, dict[str, EntryCoverage]]
    tcbs: dict[str, Unresolved]
    models: Unresolved
    models_resolving_to_nothing: list[str]


def coverage_report(conn: sqlite3.Connection) -> Coverage:
    entries: dict[str, dict[str, EntryCoverage]] = {}
    for issuer, entry_type, total, without in conn.execute(
        """
        SELECT i.code, e.entry_type, count(*),
               sum(NOT EXISTS (SELECT 1 FROM cert_basis_refs r
                               WHERE r.entry_id = e.id))
        FROM cert_basis_entries e
        JOIN tcb t ON t.id = e.tcb_id
        JOIN tcds d ON d.id = t.tcds_id
        JOIN issuers i ON i.id = d.issuer_id
        GROUP BY i.code, e.entry_type
        ORDER BY i.code, e.entry_type
        """
    ):
        entries.setdefault(issuer, {})[entry_type] = {
            "entries": total,
            "with_references": total - without,
            "without_references": without,
        }
    tcbs: dict[str, Unresolved] = {
        issuer: {"total": total, "resolve_to_nothing": nothing}
        for issuer, total, nothing in conn.execute(
            """
            SELECT i.code, count(*),
                   sum(NOT EXISTS (SELECT 1 FROM cert_basis_entries e
                                   JOIN cert_basis_resolved x ON x.entry_id = e.id
                                   WHERE e.tcb_id = t.id))
            FROM tcb t
            JOIN tcds d ON d.id = t.tcds_id
            JOIN issuers i ON i.id = d.issuer_id
            GROUP BY i.code
            ORDER BY i.code
            """
        )
    }
    nothing = [
        f"{manufacturer} / {model}"
        for manufacturer, model in conn.execute(
            """
            SELECT mf.name, m.model_designation
            FROM aircraft_models m
            JOIN manufacturers mf ON mf.id = m.manufacturer_id
            WHERE NOT EXISTS (SELECT 1 FROM tcb t
                              JOIN cert_basis_entries e ON e.tcb_id = t.id
                              JOIN cert_basis_resolved x ON x.entry_id = e.id
                              WHERE t.model_id = m.id)
            ORDER BY mf.name, m.model_designation
            """
        )
    ]
    total = conn.execute("SELECT count(*) FROM aircraft_models").fetchone()[0]
    return {
        "entries": entries,
        "tcbs": tcbs,
        "models": {"total": total, "resolve_to_nothing": len(nothing)},
        "models_resolving_to_nothing": nothing,
    }


def read_state(path: Path) -> dict[str, Any]:
    """A JSON file `tools/` keeps beside the data, or {} if there isn't one."""
    if not path.exists():
        return {}
    state: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return state


# TypedDict rather than dataclass: keeps the return dict-serialisable for the report.
class BuildReport(TypedDict):
    schema_version: int
    tables: dict[str, int]
    documents: dict[str, dict[str, int]]
    text_missing: int
    deleted: int
    provenance: dict[str, int]
    structured_versions: int
    flat_versions: int
    label_gaps: int
    paragraph_refs_verified: int
    paragraph_refs_unverifiable: int
    similarity: dict[str, int]
    search: dict[str, int]
    coverage: Coverage
    citations: dict[str, Any]
    relations: dict[str, Any]
    figures: dict[str, Any]
    promotion: dict[str, Any]
    source_checks: dict[str, Any]
    git_dirty: bool | None
    git_dirty_paths: list[str]
    unresolved_references: list[str]


def _document_counts(conn: sqlite3.Connection) -> dict[str, dict[str, int]]:
    return {
        f"{issuer}/{slug}": {
            "revisions": revs,
            "provisions": provs,
            "versions": vers,
            "renumbered": renum,
        }
        for issuer, slug, revs, provs, vers, renum in conn.execute(
            """
            SELECT i.code, d.slug,
              (SELECT count(*) FROM document_revisions r
               WHERE r.document_id = d.id),
              (SELECT count(*) FROM provisions p WHERE p.document_id = d.id),
              (SELECT count(*) FROM provision_versions v
               WHERE v.document_id = d.id),
              (SELECT count(DISTINCT v.provision_id) FROM provision_versions v
               JOIN provisions p ON p.id = v.provision_id
               WHERE v.document_id = d.id AND v.number <> p.number)
            FROM documents d JOIN issuers i ON i.id = d.issuer_id
            ORDER BY i.code, d.slug
            """
        )
    }


def build_report(
    conn: sqlite3.Connection,
    unresolved: list[str],
    text_stats: TextStats,
    para_stats: ParagraphRefStats,
    citation_stats: CitationStats,
    relation_stats: RelationStats,
    dirty_paths: list[str] | None,
    promotion: dict[str, Any],
    source_checks: dict[str, Any],
) -> BuildReport:
    tables = [
        r[0]
        for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' "
            "AND name NOT IN (SELECT name FROM pragma_table_list "
            "WHERE type = 'shadow') ORDER BY name"
        )
    ]
    # Table names come from sqlite_master, not from data. FTS5's own shadow
    # tables are left out: they say nothing about the data.
    counts = {
        t: conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in tables
    }
    documents = _document_counts(conn)
    return {
        "schema_version": SCHEMA_VERSION,
        "tables": counts,
        "documents": documents,
        "text_missing": conn.execute(
            "SELECT count(*) FROM provision_versions WHERE text_missing"
        ).fetchone()[0],
        "deleted": conn.execute(
            "SELECT count(*) FROM provision_versions WHERE deleted"
        ).fetchone()[0],
        "provenance": dict(
            conn.execute(
                "SELECT provenance, count(*) FROM provision_versions "
                "GROUP BY provenance ORDER BY provenance"
            ).fetchall()
        ),
        "structured_versions": text_stats.structured,
        "flat_versions": text_stats.flat,
        "label_gaps": text_stats.label_gaps,
        "paragraph_refs_verified": para_stats.verified,
        "paragraph_refs_unverifiable": para_stats.unverifiable,
        "similarity": similarity_report(conn),
        "search": search_report(conn),
        "coverage": coverage_report(conn),
        "citations": citation_report(conn, citation_stats),
        "relations": relation_report(conn, relation_stats),
        "figures": figure_report(conn),
        "promotion": promotion,
        # Null for a document no upstream check covers.
        "source_checks": {**dict.fromkeys(documents), **source_checks},
        "git_dirty": None if dirty_paths is None else bool(dirty_paths),
        "git_dirty_paths": dirty_paths or [],
        "unresolved_references": unresolved,
    }
