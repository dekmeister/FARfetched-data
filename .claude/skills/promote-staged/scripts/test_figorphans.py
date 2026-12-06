"""figorphans.py: only an image nothing mentions is SAFE. Not in the repo's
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
import figorphans  # noqa: E402

UNREF = "aaaaaaaaaaaaaaaa"  # nothing mentions it
IN_DATA = "bbbbbbbbbbbbbbbb"  # a data/ document places it
IN_STAGED = "cccccccccccccccc"  # only a staged document places it


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def provision(fig: str) -> str:
    return json.dumps({"versions": [{"text": f"(a) Text.\n[[figure {fig}]]"}]})


def test_only_unreferenced_image_is_safe(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    data, staged = tmp_path / "data", tmp_path / "staged"
    figs = data / "figures" / "easa" / "cs-23"
    figs.mkdir(parents=True)
    for i in (UNREF, IN_DATA, IN_STAGED):
        (figs / f"{i}.png").write_bytes(b"\x89PNG")
    write(figs / "_figures.json", json.dumps({"figures": []}))
    write(data / "documents" / "easa" / "cs-23" / "23.1.json", provision(IN_DATA))
    write(staged / "documents" / "easa" / "cs-23" / "23.2.json", provision(IN_STAGED))
    orphans = tmp_path / "orphans.tsv"
    rels = [f"easa/cs-23/{i}.png" for i in (UNREF, IN_DATA, IN_STAGED)]
    orphans.write_text("path\n" + "\n".join([*rels, "easa/cs-23/_figures.json"]))

    verdicts = figorphans.classify(figorphans.read_orphans(orphans), data, staged)

    assert [v.path.name for v in verdicts if v.safe] == [f"{UNREF}.png"]
    by_name = {v.path.name: v for v in verdicts}
    assert "23.1.json" in by_name[f"{IN_DATA}.png"].reason
    assert "23.2.json" in by_name[f"{IN_STAGED}.png"].reason
    assert not by_name["_figures.json"].safe

    assert (
        figorphans.main(
            ["--orphans", str(orphans), "--staged", str(staged), "--data", str(data)]
        )
        == 0
    )
    rows = [r.split("\t") for r in capsys.readouterr().out.splitlines()[1:]]
    assert [r[1] for r in rows if r[0] == "SAFE"] == [str(figs / f"{UNREF}.png")]
