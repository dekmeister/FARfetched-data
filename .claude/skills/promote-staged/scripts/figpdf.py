"""Poppler helpers for figcheck.py: page sizes, text lines with boxes, ink
that crosses a crop's edge, page renders. Stdlib + poppler-utils only
(pdfinfo, pdftotext, pdftoppm); no PIL.

Coordinates are PDF points, top-left origin, as in a figure's
`source_locator` (`<file> p.<page> bbox <x0>,<y0>,<x1>,<y1>`).
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from html import unescape
from pathlib import Path

LOCATOR_RE = re.compile(
    r"^(?P<file>.+) p\.(?P<page>\d+) bbox "
    r"(?P<x0>[-\d.]+),(?P<y0>[-\d.]+),(?P<x1>[-\d.]+),(?P<y1>[-\d.]+)$"
)
PAD = 2.0  # tools/s00_common/pdf_figures.PAD: page round the bbox in the crop
BAND = 8.0  # points rendered round the bbox for the edge check
DARK = 128  # grey level below which a pixel is ink
MIN_CROSSINGS = 3  # ink runs across one edge before it counts as cut
PROSE_WORDS = 8  # a line this long, wholly inside a figure, is body text

_SIZE_RE = re.compile(r"Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+)")
_LINE_RE = re.compile(
    r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">'
    r"(.*?)</line>",
    re.S,
)
_WORD_RE = re.compile(r"<word [^>]*>(.*?)</word>", re.S)


@dataclass(frozen=True)
class Box:
    x0: float
    y0: float
    x1: float
    y1: float

    def inside(self, other: Box, slack: float = 0.5) -> bool:
        return (
            self.x0 >= other.x0 - slack
            and self.y0 >= other.y0 - slack
            and self.x1 <= other.x1 + slack
            and self.y1 <= other.y1 + slack
        )

    def overlaps(self, other: Box) -> bool:
        return (
            self.x0 < other.x1
            and other.x0 < self.x1
            and self.y0 < other.y1
            and other.y0 < self.y1
        )


@dataclass(frozen=True)
class Locator:
    file: str
    page: int
    box: Box


def parse_locator(text: str) -> Locator | None:
    if not (m := LOCATOR_RE.match(text)):
        return None
    box = Box(*(float(m[k]) for k in ("x0", "y0", "x1", "y1")))
    return Locator(m["file"], int(m["page"]), box)


def _run(args: list[str]) -> str:
    return subprocess.run(
        args, capture_output=True, check=True, text=True, errors="replace"
    ).stdout


@lru_cache(maxsize=None)
def page_count(pdf: Path) -> int:
    m = re.search(r"^Pages:\s+(\d+)", _run(["pdfinfo", str(pdf)]), re.M)
    return int(m[1]) if m else 0


@lru_cache(maxsize=4096)
def page_size(pdf: Path, page: int) -> tuple[float, float] | None:
    out = _run(["pdfinfo", "-f", str(page), "-l", str(page), str(pdf)])
    m = _SIZE_RE.search(out)
    return (float(m[2]), float(m[3])) if m else None


@lru_cache(maxsize=1024)
def text_lines(pdf: Path, page: int) -> tuple[tuple[Box, str], ...]:
    """Every text line on the page with its box (pdftotext -bbox-layout)."""
    out = _run(["pdftotext", "-bbox-layout", "-f", str(page), "-l", str(page),
                str(pdf), "-"])  # fmt: skip
    lines = []
    for m in _LINE_RE.finditer(out):
        words = [unescape(w) for w in _WORD_RE.findall(m[5])]
        lines.append((Box(*(float(m[i]) for i in range(1, 5))), " ".join(words)))
    return tuple(lines)


@lru_cache(maxsize=256)
def page_words(pdf: Path, first: int, last: int) -> tuple[str, ...]:
    """Lower-case alphanumeric tokens of pages first..last, in reading order."""
    out = _run(["pdftotext", "-f", str(first), "-l", str(last), str(pdf), "-"])
    return tuple(tokens(out))


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def stray_text(pdf: Path, loc: Locator) -> list[str]:
    """Flags for text the crop cuts through or swallows: a line crossing the
    crop's edge, or a body-text line wholly inside it."""
    crop = Box(loc.box.x0 - PAD, loc.box.y0 - PAD, loc.box.x1 + PAD, loc.box.y1 + PAD)
    flags = []
    for box, words in text_lines(pdf, loc.page):
        if not box.overlaps(crop):
            continue
        n = len(words.split())
        if not box.inside(crop):
            flags.append(f"text-crosses-edge: {words[:80]!r}")
        elif n >= PROSE_WORDS:
            flags.append(f"prose-inside: {words[:80]!r}")
    return flags


def _pgm(data: bytes) -> tuple[int, int, bytes]:
    """(width, height, pixels) of a binary PGM (P5, maxval 255)."""
    fields: list[bytes] = []
    i = 0
    while len(fields) < 4:
        while data[i : i + 1].isspace():
            i += 1
        if data[i : i + 1] == b"#":
            i = data.index(b"\n", i) + 1
            continue
        j = i
        while not data[j : j + 1].isspace():
            j += 1
        fields.append(data[i:j])
        i = j
    if fields[0] != b"P5":
        raise ValueError("not a binary PGM")
    w, h = int(fields[1]), int(fields[2])
    return w, h, data[i + 1 : i + 1 + w * h]


def _render_gray(pdf: Path, page: int, box: Box) -> tuple[int, int, bytes]:
    """The region at 72 dpi (1 px = 1 pt), greyscale."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "band"
        subprocess.run(
            ["pdftoppm", "-gray", "-r", "72", "-f", str(page), "-l", str(page),
             "-x", str(round(box.x0)), "-y", str(round(box.y0)),
             "-W", str(round(box.x1 - box.x0)), "-H", str(round(box.y1 - box.y0)),
             "-singlefile", str(pdf), str(root)],
            capture_output=True, check=True,
        )  # fmt: skip
        return _pgm(root.with_suffix(".pgm").read_bytes())


def cut_edges(pdf: Path, loc: Locator) -> list[str]:
    """Sides of the crop that ink runs across: dark just inside the crop's
    edge and dark just outside it, at the same place, MIN_CROSSINGS times.
    A drawing cut short shows up here; text near the figure doesn't touch."""
    b = loc.box
    region = Box(max(0.0, b.x0 - BAND), max(0.0, b.y0 - BAND), b.x1 + BAND, b.y1 + BAND)
    w, h, px = _render_gray(pdf, loc.page, region)

    def dark(x: int, y: int) -> bool:
        return 0 <= x < w and 0 <= y < h and px[y * w + x] < DARK

    left = round(b.x0 - PAD - region.x0)
    top = round(b.y0 - PAD - region.y0)
    right = round(b.x1 + PAD - region.x0) - 1
    bottom = round(b.y1 + PAD - region.y0) - 1
    sides = {
        "left": sum(dark(left, y) and dark(left - 1, y) for y in range(top, bottom)),
        "right": sum(dark(right, y) and dark(right + 1, y) for y in range(top, bottom)),
        "top": sum(dark(x, top) and dark(x, top - 1) for x in range(left, right)),
        "bottom": sum(
            dark(x, bottom) and dark(x, bottom + 1) for x in range(left, right)
        ),
    }
    if left <= 0:
        sides.pop("left")  # the crop starts at the page edge: nothing outside
    if top <= 0:
        sides.pop("top")
    return [f"cut-{s}: {n} ink runs cross the edge" for s, n in sides.items()
            if n >= MIN_CROSSINGS]  # fmt: skip


def render_page(pdf: Path, page: int, out: Path, dpi: int = 50) -> Path:
    """The whole page as PNG at `dpi` (for a reader's panel). Cached on disk."""
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page),
             "-singlefile", str(pdf), str(out.with_suffix(""))],
            capture_output=True, check=True,
        )  # fmt: skip
    return out
