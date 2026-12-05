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
# - `sec`: an appendix assembled from its sections (`Sec. F23.2 Part II--…`).
# - `rom`: roman numerals (`IV. Static longitudinal stability`).
# - `part`: roman Parts (`Part II - Flammability …`, `Part V. Test …`,
#   `Part I—Meteorology`): 14 CFR 25 and CS-25 Appendices F and O.
# - `lsec` / `lsub`: lettered sections and their numbered subsections
#   (`Section K6 Noise …`, `K6.1 General …`): 14 CFR 36 Appendix K.
# All but `sec` count only where they continue their run (`HeadingRun`).
SECTION_HEADING_RE = re.compile(
    r"Sec\. (?P<sec>[A-Z]\d+\.\d+[a-z]?)(?= |$)"
    r"|(?P<rom>[IVX]{1,6})\. (?=[A-Z])"
    r"|Part (?P<part>[IVX]{1,6})(?: ?[-–—] ?|\. )(?=[A-Z])"
    r"|Section (?P<lsec>[A-Z]\d{1,2})(?= [A-Z]|$)"
    r"|(?P<lsub>[A-Z]\d{1,2}\.\d{1,2})(?= [A-Z\[]|$)"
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

    A heading other than `Sec. X.N` counts only as the next one of its run, so
    the same words elsewhere stay ordinary text: roman numerals (`I.` or
    `Part I`) go I, II, III, ...; lettered sections K1, K2, ... (one letter);
    subsections K6.1, K6.2, ... only under section K6."""

    roman: int = 0  # the last roman numeral read (I = 1)
    letter: str = ""  # the lettered sections' letter, once one is read
    number: int = 0  # the last lettered section read (K6 = 6)
    sub: int = 0  # the last subsection read under it (K6.2 = 2)

    def take(self, m: re.Match[str]) -> str | None:
        """The section number heading match `m` names if it continues its
        run, and record it; None if it doesn't (the line is text)."""
        if m.group("sec"):
            return str(m.group("sec"))
        rom = m.group("rom") or m.group("part")
        if rom:
            if _roman_value(rom) != self.roman + 1:
                return None
            self.roman += 1
            return str(rom)
        if lsec := m.group("lsec"):
            letter, number = lsec[0], int(lsec[1:])
            if number != self.number + 1 or self.letter not in ("", letter):
                return None
            self.letter, self.number, self.sub = letter, number, 0
            return str(lsec)
        lsub = str(m.group("lsub"))
        head, sub = lsub.split(".")
        if head != f"{self.letter}{self.number}" or int(sub) != self.sub + 1:
            return None
        self.sub = int(sub)
        return lsub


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
