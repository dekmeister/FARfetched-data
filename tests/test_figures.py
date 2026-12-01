"""Figures: figure lines in the text format, the manifest checks, and the
BLOBs in the DB (docs/DATA_FORMAT.md §Figures, docs/SQLITE.md §Figures)."""

from __future__ import annotations

import json
import sqlite3
from functools import partial
from pathlib import Path

import pytest

import factories as fx
from certbuild.errors import BuildError
from certbuild.figures import image_size
from certbuild.pipeline import build, check
from certbuild.text import (
    TextFormatError,
    figure_ref,
    parse_paragraphs,
    plain_text,
)

IMG = fx.png(3, 2, shade=1)
FID = fx.figure_id(IMG)
LINE = f"[[figure {FID}]]"

DOC = fx.document("EASA", "cs-25", [("CS25-0", 0, "2003-10-17")])
prov = partial(fx.provision, "EASA", "cs-25")


def _text(*lines: str) -> str:
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Text format


class TestFigureLines:
    def test_ref_with_and_without_caption(self) -> None:
        assert figure_ref(LINE) == (FID, None)
        assert figure_ref(f"{LINE} Figure 1 – Envelope") == (FID, "Figure 1 – Envelope")
        assert figure_ref(f"{LINE} ") is None
        assert figure_ref("[[figure ABC]]") is None

    def test_owned_by_item(self) -> None:
        parsed = parse_paragraphs(_text("(a) See figure below.", f"  {LINE} Fig 1"))
        fig = parsed.paragraphs[-1]
        assert (fig.kind, fig.label, fig.path, fig.depth) == ("figure", None, "(a)", 1)

    def test_single_figure_line_is_a_figure_only_text(self) -> None:
        (p,) = parse_paragraphs(LINE).paragraphs
        assert p.kind == "figure"

    @pytest.mark.parametrize(
        "text",
        [
            f"See {LINE}",  # flat text with the mark inside
            _text("(a) See", f"  see {LINE}"),  # mark inside a sentence
            _text("(a) See", "  {| T", f"  {LINE}", "  | 1 |", "  |}"),  # in a table
            _text("(a) See", f"  {LINE} and [[figure {FID}]]"),  # two in a line
        ],
    )
    def test_misplaced_mark(self, text: str) -> None:
        with pytest.raises(TextFormatError, match=r"\[\[figure"):
            parse_paragraphs(text)

    def test_plain_text_keeps_caption_only(self) -> None:
        assert (
            plain_text(_text("(a) See:", f"  {LINE} Figure 1")) == "(a) See: Figure 1"
        )


def test_image_size_reads_headers() -> None:
    assert image_size(fx.png(7, 5)) == ("image/png", 7, 5)
    gif = b"GIF89a" + (4).to_bytes(2, "little") + (3).to_bytes(2, "little") + b"\0" * 8
    assert image_size(gif) == ("image/gif", 4, 3)
    jpeg = (
        b"\xff\xd8\xff\xe0\x00\x04ab"  # APP0, length 4
        + b"\xff\xc0\x00\x0b\x08\x00\x06\x00\x09\x01\x01"  # SOF0: 6 high, 9 wide
    )
    assert image_size(jpeg) == ("image/jpeg", 9, 6)
    assert image_size(b"not an image") is None


# ---------------------------------------------------------------------------
# Build checks


def _stage(tmp_path: Path, text: str = LINE, **kw: object) -> Path:
    data = fx.stage(tmp_path, [DOC], [prov("A25", [fx.version("CS25-0", text=text)])])
    fx.stage_figures(data, "EASA", "cs-25", [IMG], **kw)  # type: ignore[arg-type]
    return data


def _fails(data: Path, match: str) -> None:
    errors = check(data)
    assert any(match in e for e in errors), errors


class TestChecks:
    def test_good_tree_passes(self, tmp_path: Path) -> None:
        assert check(_stage(tmp_path)) == []

    def test_unknown_figure(self, tmp_path: Path) -> None:
        data = fx.stage(
            tmp_path, [DOC], [prov("A25", [fx.version("CS25-0", text=LINE)])]
        )
        _fails(data, f"figure {FID} is not in figures/easa/cs-25/_figures.json")

    def test_orphan_figure(self, tmp_path: Path) -> None:
        _fails(_stage(tmp_path, text="plain text"), "is placed by no figure line")

    def test_sha_mismatch(self, tmp_path: Path) -> None:
        data = _stage(tmp_path)
        (data / "figures/easa/cs-25" / f"{FID}.png").write_bytes(fx.png(3, 2, 9))
        _fails(data, "sha256 does not match")

    def test_size_mismatch(self, tmp_path: Path) -> None:
        data = _stage(tmp_path, entries=[fx.figure_entry(IMG, width=4, height=2)])
        _fails(data, "file is image/png 3x2, manifest says image/png 4x2")

    def test_missing_file(self, tmp_path: Path) -> None:
        data = _stage(tmp_path)
        (data / "figures/easa/cs-25" / f"{FID}.png").unlink()
        _fails(data, f"no file {FID}.png")

    def test_unlisted_file(self, tmp_path: Path) -> None:
        data = _stage(tmp_path)
        (data / "figures/easa/cs-25/extra.png").write_bytes(IMG)
        _fails(data, "a file the manifest does not list")

    def test_stray_file(self, tmp_path: Path) -> None:
        data = _stage(tmp_path)
        (data / "figures/easa/loose.png").write_bytes(IMG)
        _fails(data, "not in a figures/{issuer}/{document}/ folder")

    def test_wrong_folder(self, tmp_path: Path) -> None:
        data = _stage(tmp_path)
        folder = data / "figures/easa/cs-25"
        m = json.loads((folder / "_figures.json").read_text())
        m["document"] = "cs-23"
        (folder / "_figures.json").write_text(json.dumps(m))
        _fails(data, "expected at figures/easa/cs-23/_figures.json")

    def test_figure_of_another_document(self, tmp_path: Path) -> None:
        doc23 = fx.document("EASA", "cs-23", [("CS23-0", 0, "2003-11-14")])
        data = fx.stage(
            tmp_path,
            [DOC, doc23],
            [fx.provision("EASA", "cs-23", "A23", [fx.version("CS23-0", text=LINE)])],
        )
        fx.stage_figures(data, "EASA", "cs-25", [IMG])
        _fails(data, "figures/easa/cs-23/_figures.json")

    def test_schema_rejects_bad_id(self, tmp_path: Path) -> None:
        data = _stage(tmp_path, entries=[fx.figure_entry(IMG, id="XYZ")])
        _fails(data, "does not match")


# ---------------------------------------------------------------------------
# The DB


def test_blob_round_trip_and_paragraph_link(tmp_path: Path) -> None:
    data = _stage(tmp_path, text=_text("(a) See figure below.", f"  {LINE} Figure 1"))
    out = tmp_path / "cert_basis.sqlite"
    report = build(data, out)
    with sqlite3.connect(out) as conn:
        blob, key, w, h = conn.execute(
            "SELECT f.data, f.figure_key, f.width, f.height "
            "FROM provision_paragraphs pp JOIN figures f ON f.id = pp.figure_id "
            "WHERE pp.kind = 'figure'"
        ).fetchone()
    assert (blob, key, w, h) == (IMG, FID, 3, 2)
    assert report["figures"]["figures"] == 1
    assert report["figures"]["bytes"] == len(IMG)
    assert report["figures"]["figure_paragraphs"] == 1


def test_build_fails_loud(tmp_path: Path) -> None:
    data = _stage(tmp_path, text="plain text")
    with pytest.raises(BuildError, match="placed by no figure line"):
        build(data, tmp_path / "cert_basis.sqlite")
    assert not (tmp_path / "cert_basis.sqlite").exists()
