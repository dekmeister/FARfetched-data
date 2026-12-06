# EASA CS (EASA-)

CS-23, CS-25, CS-27 and CS-29 from the EASA PDFs. Pipeline:
[tools/s00_docs/EASA_CS.md](../tools/s00_docs/EASA_CS.md). Reports:
`tools/out/reports/emit_easa_cs{n}_report.tsv`. Overrides:
`tools/overrides/easa_cs.tsv`. [Index](../ISSUES.md)

## Source questions

### EASA-1. CS-29 Amdt 10 exists only as a corrigendum

ED Decision 2021/016/R. It is promoted with the corrigendum text and the
effective date 2021-12-18 borrowed from CS-27 Amdt 9.

**To close:** check against the original Amdt 10, if EASA still has it, and
confirm the date.

### EASA-2. CS-23 Amdt 2 ED Decision number conflicts

The website says 2010/007/R; the CS-23 Amdt 6 preamble says 2010/008/R.

**To close:** establish which is right.

### EASA-3. The CS-23 Amdt 1 PDF prints page 1–E–25 twice

Extract drops the repeat.

**To close:** check CS 23.1199–23.1203 at CS23-1 against the PDF.

### EASA-4. CS 23.851 at CS23-3 is said to change but doesn't

The preamble says it was amended, but the extracted text is identical
(probably only the AMC reference changed). No version is emitted.

**To close:** confirm against the PDF.

### EASA-7. CS-23 Amdt 5 and 6 texts come from republished files

They come from AMC/GM republications and have not been verified against the
original 2017/2023 files.

**To close:** compare with the originals.

### EASA-13. CS 25.807(k) appears only in the Amdt 27 PDF

It gives two versions (added at 27, removed at 28).

**To close:** ask EASA or check the ED Decisions.

## Missing or wrong text

### EASA-21. CS-29 Appendix B at Amdt 11 has no `IV.` heading

The CS29-11 PDF prints `III. Trim` and then `(a) General. The helicopter must
possess positive static longitudinal control force stability` with no
`IV. Static longitudinal stability` line (CS29-0/1 and the FAA text have it,
and the text itself cites "IV (b) to (f)"). Roman headings must run in order,
so `V.` to `IX.` aren't read either: since v20 Parts I and II lay out and
III-IX are one 9,586-character line (`section-flat III`). CS29-12 also lacks
the line. Found fixing GitHub #17; confirmed on the CS29-11 page image (p. 33)
on 2026-12-06 (TEXT-19 reader), which found no other extraction error in
III-IX.

**To close:** decide whether to add words the Amdt 11 PDF lacks. If yes, this
row (tested 2026-12-06: III-IX then lay out, with no `section-flat`):
`easa/cs-29/B29.json CS29-11 replace_text` find `type. (a) General. The
helicopter must possess`, replace `type. IV. Static longitudinal stability
(a) General. The helicopter must possess`, evidence CS29-1.pdf App. B
(`III. Trim. … appropriate to the type.` then `IV. Static longitudinal
stability` then `(a) General. …`) and the CS29-11 cross-references; the same
for CS29-12 once it's checked. If no, accept the flat III-IX.

### EASA-8. CS 25.773 at Amdt 16 is `TEXT MISSING`

The heading sits on a two-column page and the body isn't extracted, but the
text is in the PDF (CS25-17.pdf, `pdftotext -layout` line 7177).

**To close:** fix the column order in extract.

### EASA-9. `manifest_change_not_in_text` not reviewed

CS-25 has 20 (mostly Amdt 28, AMC-only or sub-word changes); CS-27 and CS-29
have 2 each.

**To close:** check each one.

### EASA-22. CS-25 Subpart J is not linked across its renumbering

Subpart J was split on 2026-11-08 into provisions keyed as printed: `A…` and
`B…` at Amdt 0 show as deleted at Amdt 1, where `J…` appear, because nothing
records that 25A901 became 25J901. TCDS citations in that form (`25J903(d1)`,
`25A901(c)`) are not read by `tcds_refs` either, so they stay unresolved.

**To close:** decide whether to link A/B to J (one provision across the
renumber, or a note), and teach `tcds_refs` the `25J…` form.

### EASA-11. Letter-spaced text in old CS-29 PDFs

"m ight", "t he" are stored as printed. Display and search suffer.

**To close:** a careful de-spacing pass, or accept it.

### EASA-12. Group headings run into the preceding paragraph in CS25-0

E.g. "Emergency Landing Conditions" at the end of 25.519. Cosmetic.

**To close:** a heading rule for CS25-0, or accept it.

### EASA-20. Collapsed spurious versions keep the older text

The 2026-11-07 cell fixes removed 12 versions that existed only because cells
were lost (CS-25 109, 1401, 562, 851 @CS25-27; 1731 @CS25-26; CS-27 397, 562,
1393, 1401 @CS27-10; CS-29 562, 1391, 1401 @CS29-11). The text in force is now
the earlier PDF's, which for re-typeset issues is often the worse reading
(CS 29.562@CS29-0 has "m etres").

**To close:** decide whether a cleaner re-typeset reading may replace the text
without a new version.

### EASA-28. CS29-0 and CS29-1 text layers split words throughout

F-20261206-08 (C29: `cont inuous`, `m aximum i cing) i s defined by t he
vari ables`) is not one appendix. In the staged tree, split-word patterns
(`t he`, `th e`, `wi th`, `m ust`, …) occur 2,326 times in 277 CS29-0
provisions and 179 times in 8 CS29-1 ones; no other EASA PDF has them. In
both PDFs, short fragments make up more than 10% of the words on most pages
(CS29-0 p.111: the gap inside a word is 2.6 pt, the gap between words
2.9 pt), so geometry can't separate them. CS29-2, -3 and -5 are clean (2, 2
and 7 pages over 10%).

A join based on the document's own vocabulary was tried on 2026-12-06 and
dropped: with almost no clean pages, the fragments (`th`, `e`, `lo`, `ad`)
look like words, and only part of each page was fixed (p.111 kept
`t he`, `l iquid`, `wat er`).

**To close:** join a pair `a b` where `ab` occurs in a clean later CS-29
amendment and `a` or `b` doesn't, on pages over the fragment threshold.
That makes extract read a second PDF, so it needs a deterministic choice
of vocabulary source. Then have readers check about 280 provisions against
the PDF. Or OCR the two PDFs.

### EASA-29. CS25-27 Appendix F ends after Part IV

F25@CS25-27 (in data/ and staged) stops at `FIGURE 5. THERMOCOUPLE
POSITION`: Parts V-VII are missing. From Amendment 27 the PDF prints each
Part's AMC after it, and the parser ends the appendix at the first such
heading (`AMC to Appendix F, Part IV – …`, p.1192; Part V starts p.1193).
Found by a reader on 2026-12-06. CS25-28 is not checked.

**To close:** in extract, skip the `AMC to Appendix F, Part …` blocks and
carry on with the next Part; re-stage; check F25@CS25-27/-28 against the
PDF.

### EASA-30. A figure redrawn without a wording change gets no version

CS25-27 Appendix C redraws Figures 1-6 in colour; Figure 4's note reads
"Dashed lines indicate possible extent of limits" where CS25-3 to -16
read "Dotted lines". The words are unchanged, so emit makes no CS25-27
version and the app shows the CS25-16 charts (reader, 2026-12-06,
F-20261206-06). data/ still has a CS25-27 version from the old logo bug,
which the next promote removes.

**To close:** the developer decides whether a changed figure image alone
should make a version.

## Titles and grouping

### EASA-6. Titles have no canonical source

Appendix titles that wrap keep half a title unless the first line ends in a
dangling word. Capitalised headings (CS-25 Amdt 27+) keep the earlier
mixed-case title, some titles are table headers (L25 "Strength Value"), and
wrapped paragraph titles keep only their first line.

**To close:** spot-check `canonical_title` and fix the cases found.

### EASA-16. A subpart renamed without a new version keeps its old name

The grouping style is done (`Subpart D — Design and Construction`;
rule in docs/DATA_FORMAT.md §Grouping labels). Left: `grouping_at_time`
is the heading over a version's text when it was printed, so a later rename
with no new version doesn't reach it. CS-25 Subpart H was renamed "…System" →
"…Systems" at CS25-27 (PDF read), and its 16 provisions have only a CS25-5
version, so the app's view at CS25-27 shows "…System". `current_grouping`
is right, and the app merges the two names on the current page.

**To close:** accept it, or a document-level grouping list with names per
revision (a contract change; rejected for now in the review).

## Tables and extraction robustness

### EASA-17. Tables the geometry reader doesn't build

Extract now finds tables on every page from geometry (`cs_tables.py`,
tools/s00_docs/EASA_CS.md §Tables): ruled grids in the 2003-2012 PDFs and
shaded cells in Word 2016+ PDFs, written in flat form, joined over page
breaks with repeated headers dropped. That removed the spurious versions
(145@CS25-3, 397@CS25-27/28, 509@CS25-1/22/27, 511@CS25-1/22, R25@CS25-27,
E29@CS29-11/12) and 17 `suppress` plus 16 `replace_text` rows. Left:

- **Borderless tables** (no rules, no shading) still read as loose words, in
  column order where columns straddle the page centre: CS 25.851 (dot-leader
  rows, all versions), 807@CS25-12/18/19/26, 812@CS25-0/3/5/12,
  621@CS25-0/1, 1397@CS25-0, 1453@CS25-0, F25@CS25-0/2/4/27, and most
  CS-23/27/29 tables in the PDFs of 2003-2012. Emit compares versions on
  their plain words, so a version starting in such a PDF keeps its loose
  text until the next real amendment.
- **`table_unread`** (extraction report): grids with a figure or formula
  inside, kept as words: CS-23 A23, C23 (CS23-0..4), CS 29.815 (CS29-6..9),
  and a few figure frames (CS 25.331).
- **Sub-rows inside one cell**: since 2026-12-06 a ruled band whose
  first-column lines each have a numeric value on their row is split into
  sub-rows (`pdf_tables._stacked_rows`; K25, L25, 1391, 1395, 1435, 1453,
  397(c) aileron rows read against the PDFs). Left as one cell: 397(c)'s
  elevator `Stick` and `Wheel (symmetrical)` (CS25-0) and the whole
  pilot-forces table at CS25-18 (445 N under three labels); CS 23.143's
  table (CS23-0 p.21), whose wrapped values sit between the row labels;
  807's first table (seating by Type I-IV, CS25-0/-4), one row with its
  empty cells lost; 509's load numbers.
- **Layout falls back to flat**: 143@CS25-13..27 and N25 (3 versions) hit a
  label sequence break, and flat text can't hold a table (structure report
  `table-flattened`). The 143 footnote marks `(1)`–`(3)` after the table are
  superscript in print. Written as `(N)`, layout reads them as labels, so
  they need `^{(N)}` or `no_break` rows.
- **Title-only change**: 1093's retitling at CS25-27 ("Powerplant Icing" to
  "Air intake system de-icing and anti-icing provisions") showed only
  because table noise made a version there. Emit doesn't version a title
  change on its own.
- Header rows of a ruled grid are marked only when a top-row cell spans
  rows; shaded tables mark them by fill.
- D27@CS27-10 is a version because the CS27-10 PDF leaves out Table I's
  `30–100 MHz | 50 | 50` row (CS27-9 and the CS-29 tables have it). It reads
  as printed. Whether that is a publishing omission (a `suppress` row) is
  the developer's call.

**To close:** a borderless reader (aligned word columns inside a body, or
dot-leader rows), or `replace_text` rows writing the table, for the
provisions above; then `^{(N)}` for the 143 footnotes.

### EASA-14. Extraction heuristics are layout-specific

- CS-25 Appendix F stays flat at CS25-6 (`flat-failed`): its source prints
  no `Part III –` heading (p.199 opens at "(a) Criteria for Acceptance";
  none in the text layer or as an image), so no heading rule can structure
  it. Figures now stay near their marks (`figure-shifted`), but two are
  off (reader, 2026-12-06): Part VI Figure 8 sits after `(3) Report the
  flame propagation distance.`, about four paragraphs before its place
  between (5) and (6); the five Part II seat-cushion figures (p.194-198)
  follow the end of Part III's text. A `break_before` row for the missing
  heading's place, or accept. CS25-8 and -12 are structured since the
  2026-12-06 column fixes (F-20261206-02).
- Column order still fails where a figure splits a two-column page (CS25-8..10
  p. 1-C-4); fixed by an override, not in code.
- `_header_lines`, the `listed` heuristic and the AMC heading pattern are
  pattern-based.

**To close:** ongoing watch: look for paragraphs whose length jumps without a
manifest entry when new PDFs are added.

### EASA-15. Small extract/emit improvements

- discover should record the corrigendum Decision (2022/010/R) in the
  catalogue notes.
- `amdt_markers` are unused by emit, but could cross-check versions.

**To close:** implement both.

### EASA-24. Control characters in CS-27 C27 at CS27-6

Garbled PDF extraction: the text reads `(See AC 29-2C Change \x1a dated
\x17\x03)HEUXDU\\\x03\x15\x13\x14\x19 and AMC material to CS–29)`. The search
index drops control characters, so this can't break a snippet, but the words are
wrong in `text` too. Found while building search (schema v12).

**To close:** correct the text with an override row, against the PDF.

### EASA-26. Text of another section mixed into a provision

Three versions stay `flat-failed` (TEXT-6) because extract put another
section's words into them, found by the TEXT-5/6 source check (2026-11-14):

- 25.333@CS25-18: 25.331 text read in by column order.
- 29.1415@CS29-0 and @CS29-5: the next section, "CS 29.1419 lce
  protection", merged in (the OCR'd `lce` hides the heading).

**To close:** fix the column order and the heading match in extract;
re-stage and check the three versions against their pages.

### EASA-31. Text past an appendix's last section stays in that section

Found reading CS-23 A23 and CS-25 S25 against their PDFs (TEXT-19,
2026-12-06):

- A23@CS23-0: Tables 1 and 2 and Figures A1-A7 (their captions and notes)
  follow A23.13 with no heading, so the A23.13(d) line runs on into them.
- S25@CS25-27: the AMC book's running header and title leak onto the end of
  S25.60 (`… CS 25.795(b), (c) and (d). GENERAL ACCEPTABLE MEANS OF
  COMPLIANCE (AMC) GENERAL ACCEPTABLE MEANS OF COMPLIANCE (AMC)`, p. 1283).
  CS25-19 and CS25-21 are clean.

**To close:** end S25 at `[Amdt 25/21]` in extract (or a `replace_text`
row); decide how A23's trailing tables and figures are laid out (their own
top-level lines).

### EASA-27. CS 27.561: paragraph (c) glued to (b)(3)(v), one version only

`cs-27/561.json` has one version, CS27-0, and its text runs "(v) Rearward –
1.5 g (c) The supporting structure must be designed …" and "(5) Rearward –
1.5 g (d) Any fuselage structure …" on one line each, so (c) and (d) are
not paragraphs. EASA.R.008 AS 350 B3 cites "CS 27.561 (c) Amdt. 3"; the
build can't find (c) (found 2026-12-01; the reference is withheld,
ETCDS-24). Whether CS-27 Amendment 3 changed 27.561 isn't checked.

**To close:** fix the layout, check 27.561 at CS27-3 against the source,
re-stage CS-27.
