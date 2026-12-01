"""Figures: the image files under data/figures/, their manifests, and the
figure lines that place them (docs/DATA_FORMAT.md §Figures, docs/SQLITE.md
§Figures).

`check_figures` runs before any insert (pipeline.load_checked), so --check
catches every fault here. Never decodes an image: only the header is read,
for its size (stdlib, no imaging library).
"""

from __future__ import annotations

import hashlib
import sqlite3
import struct
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from certbuild.sources import Source, integrity_context, provenance
from certbuild.text.markup import figure_ref
from certbuild.text.paragraphs import ParsedText


FIGURES_FILE = "_figures.json"

EXTENSIONS = {"image/png": "png", "image/gif": "gif", "image/jpeg": "jpg"}

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# JPEG start-of-frame markers (baseline, progressive, ...), which carry the size.
_JPEG_SOF = frozenset(range(0xC0, 0xD0)) - {0xC4, 0xC8, 0xCC}


def image_size(data: bytes) -> tuple[str, int, int] | None:
    """`(media_type, width, height)` read from an image's header, or None
    when the bytes are not a PNG, GIF or JPEG the header can be read from."""
    if data.startswith(_PNG_SIGNATURE) and data[12:16] == b"IHDR":
        width, height = struct.unpack(">II", data[16:24])
        return "image/png", width, height
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        width, height = struct.unpack("<HH", data[6:10])
        return "image/gif", width, height
    if data.startswith(b"\xff\xd8"):
        return _jpeg_size(data)
    return None


def _jpeg_size(data: bytes) -> tuple[str, int, int] | None:
    i = 2
    while i + 9 <= len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker == 0xFF:  # fill byte
            i += 1
            continue
        if marker in (0x01, *range(0xD0, 0xD8)):  # markers with no length
            i += 2
            continue
        (length,) = struct.unpack(">H", data[i + 2 : i + 4])
        if marker in _JPEG_SOF:
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return "image/jpeg", width, height
        i += 2 + length
    return None


@dataclass(frozen=True)
class FigureRef:
    """One figure line in a version text."""

    path: Path  # the provision file
    designator: str
    figure_id: str


def figure_refs(
    provisions: list[Source], texts: dict[str, ParsedText]
) -> dict[tuple[str, str], list[FigureRef]]:
    """Every figure line, by (issuer, document)."""
    refs: dict[tuple[str, str], list[FigureRef]] = {}
    for s in provisions:
        key = (s.doc["issuer"], s.doc["document"])
        for v in s.doc["versions"]:
            parsed = texts.get(v.get("text") or "")
            for p in parsed.paragraphs if parsed else ():
                ref = figure_ref(p.text) if p.kind == "figure" else None
                if ref is not None:
                    refs.setdefault(key, []).append(
                        FigureRef(s.path, v["designator"], ref[0])
                    )
    return refs


def _entry_faults(folder: Path, f: dict[str, Any]) -> Iterator[str]:
    """The faults of one manifest entry against its file."""
    name = f"{f['id']}.{EXTENSIONS[f['media_type']]}"
    if f["sha256"][:16] != f["id"]:
        yield f"{f['id']}: id is not the first 16 hex digits of sha256"
    path = folder / name
    if not path.is_file():
        yield f"{f['id']}: no file {name}"
        return
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != f["sha256"]:
        yield f"{name}: sha256 does not match the file"
    if (got := image_size(data)) is None:
        yield f"{name}: not a readable PNG, GIF or JPEG"
    elif got != (f["media_type"], f["width"], f["height"]):
        yield (
            f"{name}: file is {got[0]} {got[1]}x{got[2]}, manifest says "
            f"{f['media_type']} {f['width']}x{f['height']}"
        )


def _manifest_faults(s: Source, documents: set[tuple[str, str]]) -> list[str]:
    m = s.doc
    folder = s.path.parent
    errors: list[str] = []
    want = f"{m['issuer'].lower()}/{m['document']}"
    if f"{folder.parent.name}/{folder.name}" != want:
        errors.append(f"{s.path}: expected at figures/{want}/{FIGURES_FILE}")
    if (m["issuer"], m["document"]) not in documents:
        errors.append(f"{s.path}: no document {m['issuer']}/{m['document']}")
    seen: set[str] = set()
    names = {FIGURES_FILE}
    for f in m["figures"]:
        if f["id"] in seen:
            errors.append(f"{s.path}: figure {f['id']} listed twice")
        seen.add(f["id"])
        names.add(f"{f['id']}.{EXTENSIONS[f['media_type']]}")
        errors.extend(f"{s.path}: {e}" for e in _entry_faults(folder, f))
    errors.extend(
        f"{p}: a file the manifest does not list"
        for p in sorted(folder.iterdir())
        if p.name not in names
    )
    return errors


def stray_files(data_dir: Path, manifests: list[Source]) -> list[str]:
    """Files under data/figures/ outside every manifest's folder."""
    root = data_dir / "figures"
    if not root.is_dir():
        return []
    folders = {s.path.parent for s in manifests}
    return [
        f"{p}: not in a figures/{{issuer}}/{{document}}/ folder with a {FIGURES_FILE}"
        for p in sorted(root.rglob("*"))
        if p.is_file() and p.parent not in folders
    ]


def check_figures(
    data_dir: Path,
    manifests: list[Source],
    documents: list[Source],
    provisions: list[Source],
    texts: dict[str, ParsedText],
) -> list[str]:
    """Every manifest agrees with its files, every figure line names a
    figure of its own document, and every figure is placed somewhere."""
    doc_keys = {(d.doc["issuer"], d.doc["slug"]) for d in documents}
    errors = stray_files(data_dir, manifests)
    listed: dict[tuple[str, str], set[str]] = {}
    for s in manifests:
        errors.extend(_manifest_faults(s, doc_keys))
        key = (s.doc["issuer"], s.doc["document"])
        listed.setdefault(key, set()).update(f["id"] for f in s.doc["figures"])
    refs = figure_refs(provisions, texts)
    for key, rs in refs.items():
        known = listed.get(key, set())
        errors.extend(
            f"{r.path}: version '{r.designator}': figure {r.figure_id} is not "
            f"in figures/{key[0].lower()}/{key[1]}/{FIGURES_FILE}"
            for r in rs
            if r.figure_id not in known
        )
    for key, ids in sorted(listed.items()):
        used = {r.figure_id for r in refs.get(key, [])}
        errors.extend(
            f"figures/{key[0].lower()}/{key[1]}: figure {i} is placed by no figure line"
            for i in sorted(ids - used)
        )
    return errors


def insert_figures(conn: sqlite3.Connection, manifests: list[Source]) -> None:
    """Insert every figure with its bytes. Runs after insert_documents and
    before the provisions, whose figure rows point here."""
    for s in manifests:
        m = s.doc
        (doc_id,) = conn.execute(
            "SELECT d.id FROM documents d JOIN issuers i ON i.id = d.issuer_id "
            "WHERE i.code = ? AND d.slug = ?",
            (m["issuer"], m["document"]),
        ).fetchone()
        with integrity_context(s.path):
            for f in m["figures"]:
                source, notes = provenance(f)
                data = (
                    s.path.parent / f"{f['id']}.{EXTENSIONS[f['media_type']]}"
                ).read_bytes()
                conn.execute(
                    "INSERT INTO figures (document_id, figure_key, media_type, "
                    " width, height, sha256, source_url, source_locator, "
                    " provenance, provenance_notes, data) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        doc_id,
                        f["id"],
                        f["media_type"],
                        f["width"],
                        f["height"],
                        f["sha256"],
                        f["source_url"],
                        f["source_locator"],
                        source,
                        notes,
                        data,
                    ),
                )


def figure_report(conn: sqlite3.Connection) -> dict[str, Any]:
    """Figure counts and bytes, per document and in total."""
    by_document = {
        f"{issuer}/{slug}": {"figures": n, "bytes": size}
        for issuer, slug, n, size in conn.execute(
            "SELECT i.code, d.slug, count(*), sum(length(f.data)) "
            "FROM figures f JOIN documents d ON d.id = f.document_id "
            "JOIN issuers i ON i.id = d.issuer_id "
            "GROUP BY d.id ORDER BY i.code, d.slug"
        )
    }
    placed = conn.execute(
        "SELECT count(*) FROM provision_paragraphs WHERE kind = 'figure'"
    ).fetchone()[0]
    return {
        "figures": sum(v["figures"] for v in by_document.values()),
        "bytes": sum(v["bytes"] for v in by_document.values()),
        "figure_paragraphs": placed,
        "by_document": by_document,
    }
