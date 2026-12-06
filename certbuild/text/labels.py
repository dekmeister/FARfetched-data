"""Paragraph labels and section headings (docs/DATA_FORMAT.md §Text format).

Pure string code, like all of certbuild.text: no I/O, no sqlite3.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Provision text format: "label-line text" (docs/DATA_FORMAT.md §Text format)
#
# A text with one line is flat. A text with several lines is structured: one
# block per line; a line may open with a label group such as `(a)`, `[(4)` or
# `(c)(1)`. Depth comes from the labels (a style stack); indentation picks
# between the readings the labels allow and must agree with the chosen one.
# Indentation is always compared with other lines, never with a fixed width.

LABEL_GROUP_RE = re.compile(r"(\[ ?)?((?:\([A-Za-z0-9]{1,5}\))+)(?= |$)")
LABEL_TOKEN_RE = re.compile(r"\(([A-Za-z0-9]{1,5})\)")
# A section heading inside a provision text (rule 7). Labels restart under it.
# - `sec`: an appendix section number after `Sec.` or `Section`
#   (`Sec. F23.2 Part II--…`, eCFR's `Section B36.4 Test …`): any new number.
# - `rom`: roman numerals (`IV. Static longitudinal stability`, and with a
#   spaced dash, 14 CFR 25 App. E's `I - Limited Weight Credit …`).
# - `part`: roman Parts (`Part II - Flammability …`, `Part V. Test …`,
#   `Part I—Meteorology`, `PART II - AIRFRAME …`): 14 CFR 25 and CS-25
#   Appendices F and O. They share the roman run.
# - `plet`: lettered Parts (`Part B - Noise Measurement …`, and eCFR's small
#   capitals `part a - general`): 14 CFR 36 Appendices F to J. Their own run.
# - `lsec`: lettered sections (`Section K6 Noise …`): 14 CFR 36 Appendix K.
# - `num`: a numbered outline under the appendix's prefix: `K6.1 General`
#   under K6, `A36.2.2.1 Locations …` under A36.2.2 (14 CFR 36 App. A),
#   `N25.1 General` (CS-25 App. N), `K.1 Introduction` (STANAG 4671 App. K).
# All but `sec` count only where they continue their run (`HeadingRun`).
SECTION_HEADING_RE = re.compile(
    r"(?:Sec\.|Section) (?P<sec>[A-Z]\d+\.\d+[a-z]?)(?= |$)"
    r"|(?P<rom>[IVX]{1,6})(?:\.| [-–—]) (?=[A-Z])"
    r"|(?:Part|PART) (?P<part>[IVX]{1,6})(?: ?[-–—] ?|\. )(?=[A-Z])"
    r"|(?:Part|PART|part) (?P<plet>[A-Za-z])(?: ?[-–—] ?|\. )(?=[A-Za-z])"
    r"|Section (?P<lsec>[A-Z]\d{1,2})(?= [A-Z]|$)"
    r"|(?P<num>[A-Z](?:\d{1,3})?\.\d{1,3}(?:\.\d{1,3})*)\.?(?= [A-Z\[\"“]|$)"
)


_ROMAN_DIGITS = {"i": 1, "v": 5, "x": 10}
# Lower to upper bound of roman labels: i..xxxix. `l`, `c`, `d`, `m` are
# letters, never numerals.
_MAX_ROMAN = 39


def _roman_value(token: str) -> int | None:
    s = token.lower()
    if not s or any(ch not in _ROMAN_DIGITS for ch in s):
        return None
    total = 0
    for i, ch in enumerate(s):
        v = _ROMAN_DIGITS[ch]
        nxt = _ROMAN_DIGITS[s[i + 1]] if i + 1 < len(s) else 0
        total += -v if v < nxt else v
    if not 1 <= total <= _MAX_ROMAN or _to_roman(total) != s:
        return None
    return total


@dataclass
class HeadingRun:
    """The section headings read so far in one text (rule 7).

    A heading other than `Sec. X.N` / `Section X.N` counts only as the next
    one of its run, so the same words elsewhere stay ordinary text: roman
    numerals (`I.` or `Part I`) go I, II, III, ...; lettered Parts A, B, C,
    ...; an outline number is the first child of the last one (`A36.2.2` →
    `A36.2.2.1`) or the next sibling of it or of one of its ancestors
    (`A36.2.3`, `A36.3`), under one prefix (`A36`, `K`, `N25`). A
    `Sec.`/`Section X.N` or `Section K6` heading sets the outline's place, so
    the numbers under it follow on (`Section A36.2` → `A36.2.1`).

    `level` is the heading level of the heading last taken: 1 for a Part or a
    roman heading; for a section, its depth in the outline (`A36.2` 1,
    `A36.2.2.1` 3), one more when the text has Parts."""

    roman: int = 0  # the last roman numeral read (I = 1)
    part_letter: int = 0  # the last lettered Part read (A = 1)
    parts: bool = False  # a Part heading has been read
    prefix: str = ""  # the outline's prefix, once one is read ('A36', 'K')
    outline: tuple[int, ...] = ()  # the last outline number read
    level: int = 0

    def take(self, m: re.Match[str]) -> str | None:
        """The section number heading match `m` names if it continues its
        run, and record it; None if it doesn't (the line is text)."""
        if sec := m.group("sec"):
            prefix, _, n = sec.rpartition(".")
            self._place(prefix, (int(re.sub(r"\D", "", n)),))
            return str(sec)
        rom = m.group("rom") or m.group("part")
        if rom:
            if _roman_value(rom) != self.roman + 1:
                return None
            self.roman += 1
            self.parts = self.parts or bool(m.group("part"))
            self.level = 1
            return str(rom)
        if plet := m.group("plet"):
            value = ord(plet.upper()) - ord("A") + 1
            if value != self.part_letter + 1:
                return None
            self.part_letter, self.parts, self.level = value, True, 1
            return plet.upper()
        if lsec := m.group("lsec"):
            letter, number = lsec[0], (int(lsec[1:]),)
            if self.prefix not in ("", letter) or not _next(self.outline, number):
                return None
            self._place(letter, number)
            return str(lsec)
        return self._take_number(str(m.group("num")))

    def _take_number(self, num: str) -> str | None:
        if not self.prefix:
            prefix, _, n = num.rpartition(".")
            if n != "1" or not re.fullmatch(r"[A-Z]\d{0,3}", prefix):
                return None
            self._place(prefix, (1,))
            return num
        rest = num.removeprefix(self.prefix)
        dot = r"\." if self.prefix[-1].isdigit() else r"\.?"
        if rest == num or not re.fullmatch(dot + r"\d+(?:\.\d+)*", rest):
            return None
        numbers = tuple(int(x) for x in rest.lstrip(".").split("."))
        if not _next(self.outline, numbers, skips=True):
            return None
        self._place(self.prefix, numbers)
        return num

    def _place(self, prefix: str, numbers: tuple[int, ...]) -> None:
        self.prefix, self.outline = prefix, numbers
        self.level = len(numbers) + (1 if self.parts else 0)


def heading_number(m: re.Match[str]) -> str:
    """The number heading match `m` names, whatever its run: `B36.1` for
    `Sec. B36.1` and `Section B36.1` alike, `Part A` for `part a -`."""
    if plet := m.group("plet"):
        return f"Part {plet.upper()}"
    for name in ("sec", "rom", "part", "lsec", "num"):
        if value := m.group(name):
            return str(value)
    raise AssertionError("a heading match names no number")


def contents_line(lines: list[str]) -> bool:
    """Is the first of these lines a list of contents (rule 7)? It is when
    it opens like a heading and the next line opens with a heading of the
    same number: 14 CFR 36 Appendices A, B and F to J print their contents
    first (`Sec. A36.1 Introduction. A36.2 …`, then `Section A36.1
    Introduction`; `part a - general Sec. F36.1 Scope. part b - …`, then
    `part a - general`)."""
    if len(lines) < 2:
        return False
    first = SECTION_HEADING_RE.match(lines[0])
    second = SECTION_HEADING_RE.match(lines[1])
    return (
        first is not None
        and second is not None
        and heading_number(first) == heading_number(second)
    )


def _next(last: tuple[int, ...], new: tuple[int, ...], skips: bool = False) -> bool:
    """Does outline number `new` follow `last`: its first child, or the next
    sibling of it or of one of its ancestors? `()` is before 1. With `skips`
    (bare outline numbers, not `Section K1`), an outline's top level may also
    count in odd numbers, as CS and CFR sections do (CS-23
    App. A: `A23.1`, `A23.3`, `A23.5`), or in tens: after `X.1` or a multiple
    of ten, the next multiple of ten (CS-25 App. S: `S25.1`, `S25.10`,
    `S25.20`). Not deeper down, where `A36.3.9.2 through A36.3.9.10` is a
    cross-reference."""
    if new == (*last, 1):
        return True
    k = len(new)
    if not (1 <= k <= len(last) and new[:-1] == last[: k - 1]):
        return False
    was, now = last[k - 1], new[-1]
    if now == was + 1:
        return True
    if k > 1 or not skips:
        return False
    odd = was % 2 == 1 and now == was + 2
    tens = (was == 1 or was % 10 == 0) and now == (was // 10 + 1) * 10
    return odd or tens


def _to_roman(n: int) -> str:
    out = ""
    for value, digits in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= value:
            out += digits
            n -= value
    return out


def label_values(token: str) -> dict[str, int]:
    """Every style a label token can be read in, with its value in that style.

    Styles: `lower_alpha` (a..z, then aa, bb, ...), `number`, `lower_roman`
    (i..xxxix), `upper_alpha`, `upper_roman`. An empty result means the token
    is not a label (e.g. `(OEI)`), so its line is unlabelled.
    """
    out: dict[str, int] = {}
    if token.isdigit() and not token.startswith("0"):
        out["number"] = int(token)
    if re.fullmatch(r"([a-z])\1*", token):
        out["lower_alpha"] = 26 * (len(token) - 1) + ord(token[0]) - ord("a") + 1
    if re.fullmatch(r"([A-Z])\1*", token):
        out["upper_alpha"] = 26 * (len(token) - 1) + ord(token[0]) - ord("A") + 1
    roman = _roman_value(token)
    if roman is not None:
        out["lower_roman" if token.islower() else "upper_roman"] = roman
    return out
