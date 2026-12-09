# CAR 3 (CAR-)

CAR 3 (CAA editions) and the CAB CAR 3 reissue, OCR'd from scans. Fixes are
`replace_text` overrides checked against the scans, or extractor rules.
[Index](../ISSUES.md)

### CAR-1. OCR-damaged and out-of-sequence labels leave texts flat

**Importance:** low · **Scope:** 3 versions left, 16 sequence breaks · **Effort:** S

- CAB CAR 3 reissue: `(bo)`/`(ob)` for `(b)`, `(ce)`/`(ec)` for `(c)`,
  `(ad)`/`(da)`, `G)`/`Gi)`/`(tii)` for `(i)`/`(ii)`/`(iii)`, `(0)`. The
  `inline-ocr-label` scan check (`scripts/scan_data.py`) finds them inside
  flat texts, where `ocr-label` (line starts only) can't. The 2026-12-06
  promotion of 47 CAR files fixed most (31 hits in 27 versions on 2026-11-14;
  readers found every hunk a corrected label). Left on `data/` (2026-12-06):
  `(ce)` in 233@CAR3R-0 and 383@CAR3R-2, `(ad)` in 637@CAR3R-2.
- Sequence breaks (16): e.g. 3.655 at CAR3-0/2/10 and CAR3R-0, 3.6, 3.437,
  3.667.

**To close:** `replace_text` overrides for each label, checked against the
scan.

### CAR-2. "NOTE: The following interpretation …" paragraphs are editorial

**Importance:** low · **Scope:** CAR 3 interpretation notes (count unknown) · **Effort:** S

They are not regulation text, but read as part of the paragraph before them
(see TEXT-16).

**To close:** decide whether to mark them (a note boundary) or leave them.

### CAR-3. OCR junk at the end of CAR 3 texts

**Importance:** medium · **Scope:** about 60 CAB and CAA versions · **Effort:** M

Left behind after the next group's centre heading was stripped:

- Column-bleed fragments: CAB 681@R0 "e in excess", 256@R0 "Limit force"; CAA
  596@CAR3-0 "ith at least two separate air intake", 747@CAR3-0 "‘termined by
  the availability and".
- CAA 188@CAR3-0 has OCR garbage from Fig. 3-2 in front of its caption
  (figure captions are kept on purpose).
- CAB 318@R0 "shall]": a stray bracket, probably OCR (the 1956 reissue prints
  no amendment brackets). It is a pattern: OCR reads a final `l` as `]`
  ("shal]", "contro]", "critica]") in 37 CAB and 6 CAA versions
  (`scripts/scan_data.py --check unbalanced-brackets --all`, 2026-11-12).
- A mixed-case OCR centre heading the heading strip misses: CAB 364@CAR3R-0
  "HULLS AND FLoats", 234@CAR3R-0 "GROUND Loaps" (`_is_heading_line` wants
  the last word in capitals).
- Figure lettering spliced into a sentence (fixed for CAB 159 and 173 at
  CAR3R-0, GitHub #4, #20). The `caps-run`, `gibberish` and `figure-caption`
  scan checks list the rest.

Seen by readers on 2026-11-14 and 2026-12-06, all in `data/`:

- Debris in new text: CAA 11@CAR3-12 (d)(2) `Fcate. tion … requir onditions
  … uired.`, 12@CAR3-3 ends `uance. clude all those` after the closing `]`,
  702@CAR3-14 figure 3-15/16/17 table debris run into (b), CAB 359@CAR3R-0
  keeps a leading `. . * * .` and trailing `§§ 3.359-1…tion]`, 75@CAR3R-0
  ends `USCOMM-DC~10077 a2o` and also `shal]`, `con7 tinuous`; 698@CAR3R-0's
  body still holds the next provision `3.699 Landing light installation`.
- Printing notices and OCR in unchanged text: 778@CAR3R-7 "Advise the Civil
  Aeronautics Board Part … since this printing" inside (c)(2); 744 `Maxi-mum`
  and (b), (c) run onto the end of (a)(5); 655 `(vi) Oil quantity § 3.674).
  indicator (see` and a garbled tail; 625 `FProvision`, `behirid`, `tn`; 667
  stray `;`; 82 `(QD` for (1); 222 `Nore`, `atleron`; 225 run-in heading
  `Controt System Loaps`.

**To close:** `replace_text` overrides or an extractor rule, checked against
the scans.

### CAR-4. CAB 3.304@CAR3R-7 castings table is OCR-damaged

**Importance:** low · **Scope:** 2 sections (3.304@CAR3R-7, 3.44@CAR3-0) · **Effort:** S

The table in (b) is flattened with OCR errors ("vusuai"), `{e)` should be
`(c)` (so (c) is lost and (d) shows as a gap), and amendatory text of the next
sections ("§3.304-1 [Deletion] 21. By deleting…") is appended to (d).
Sources: `CAR3R-7.raw.txt`:636-720, column layout in `CAR3R-7.txt` around
line 340.

CAA 44@CAR3-0 (definitions) is one line with a "Reference sections" column
header run into the text (F-20261112-06); 655@CAR3-2's equipment table is now
structured.

**To close:** `replace_text` rows (label, trailing text) and the table in its
flat form.

### CAR-5. OCR'd V-speed subscripts read as letters

**Importance:** medium · **Scope:** V-speeds in many CAB and CAA sections · **Effort:** M

CAR text is OCR with no geometry, so a subscript can't be told from the
letters around it: `Vu` and `Vd` for V_d, `Vy,` for V_p, `Ve min` for
V_c min, `V_.` (CAB §3.184 and many more), `Vs]` for V_s1 (CAA §3.111@CAR3-0,
GitHub #23). Fixed so far: §3.159 (CAA and CAB, GitHub #4); CAB 3.85, 3.85a
and 3.109 at CAR3R-0 (F-20261112-04). Read the scan, not the OCR letter: CAB
3.109(b)(6) OCR'd `Vy` is V_f.

**To close:** `replace_text` rows writing `V_{d}` etc., checked against the
scans (`input/Regs/CAR/3/CAR3R-*.pdf`, the CAA retype `CAR3-*_full.pdf`).

### CAR-6. Four CAR3-0 versions are TEXT MISSING

Every TEXT MISSING version now has a `missing` row in
`tools/overrides/car.tsv`; the reason is in `provenance.notes`, and emit
reports any gap without a row as `untracked`. The rest were recovered
(extractor fixes, page sidecars for CAR3R-0 pp. 14/15/17, compile rows).
Left: §§3.268, 3.269, 3.270 and 3.791 @CAR3-0. The CAR3-1 copy lacks the
page with §§3.268-3.270 and prints §3.791 as CAR3-1 amended it. The CAR3-0
scans `CAR3-00c/d_full.pdf` have no OCR sidecar: OCR them
(`s00_common/ocr.py`) and point the CAR3-0 extract at them.

### CAR-7. Section boundaries are wrong in sampled CAR texts

**Importance:** medium · **Scope:** 4 sampled sections, more unknown · **Effort:** M

Found by the 2026-11-08 accuracy pilot (PROC-17), which read 20 CAR versions
against page images. 4 still have a boundary or omission error. (§3.422, and
the same cut at a line-final "§" in §§3.146, 3.232, 3.245 and 3.386, were fixed
2026-12-09, F-20261209-07.)

- CAR3-0 §3.791: its body is the §3.792 heading and the AUTHORITY note.
- CAR3R-0 §3.735: holds §3.737 and its heading.
- CAR3R-2 §3.75 and §3.383: hold the amendment instructions that follow them.

`_prev_line_is_continuation` (tools/s01_extract/car/extract.py), which rejects
a heading after a hyphenated line, looks at the line two above the heading,
not the line just before it (found 2026-11-13). Fixing it changes CAA 185 and
186 at CAR3-0 to CAR3-2 and CAB 246, 296 and 301 at CAR3R-0 (246 grows from
606 to 3929 characters), so each change needs checking against the scans.

Word-level OCR errors are also common in the CAR3R scans (8 of 10 versions).

**To close:** check how many versions share each cause, fix the splitter, and
use `replace_text` rows for the rest.

### CAR-9. Tables of contents read into section texts

**Importance:** medium · **Scope:** 7 versions · **Effort:** M

The `toc-run` scan check found a run of five or more rising section numbers
with titles in 18 CAA and 5 CAB versions (2026-11-12). Most were sections the
CAA reprints bracket as amended (`[§ 3.652 …]`, GitHub #21): the splitter took
no bracketed heading, so the contents entry was the section's anchor. Fixed
2026-11-14 in the CAR extractor; re-emit and promote to clear them from `data/`.

Left (`toc-run`, 2026-12-06): CAA 186@CAR3-0 and 270@CAR3-0 (262 entries,
3.271 to 3.780; the CAR3-1 reprint OCR has no `§ 3.270` heading, so 270's
anchor is its contents entry; the source has only the TOC entry, so 270
should be `TEXT MISSING` as 3.791@CAR3-0 is), and CAB 246, 301 (91 entries),
564, 583 (the text is the Subpart E TOC; source line 14579 has the one
sentence body: 100 F. at sea level, decreasing 3.6 F. per thousand feet) and
727 at CAR3R-0. The splitter takes
the contents listing that opens each subpart as the end of the preceding
section, or anchors a section on its contents entry when the body heading is
OCR-damaged.

**To close:** make the splitter drop subpart contents listings, re-emit, and
check the affected sections against the scans.

### CAR-10. NPRM cites are not recorded as actions

**Importance:** low · **Scope:** 6 revisions · **Effort:** S

Several narrative amendments name the proposal they followed ("participate in
the making of this amendment (21 F.R. 3388)"): CAR3-13 (20 F.R. 369), CAR3-14
(20 F.R. 8350), CAR3R-1 (21 F.R. 3388), CAR3R-3 (22 F.R. 9116), CAR3R-5
(24 F.R. 128), CAR3R-7 (26 F.R. 5130). CAR versions carry no `actions`, so
these are dropped. Found 2026-11-13 while fixing the CAR publication cites
(the FR page of each final rule is now in `tools/overrides/car_cites.tsv`).

**To close:** emit them as `actions` of type `nprm` (reference the FR cite)
on every version of the revision, with the narrative line as evidence; check
the other narratives for the same sentence.

### CAR-14. CAR headings still mis-split from their text

**Importance:** medium · **Scope:** about 60 titles and sections · **Effort:** M

The extractor now carries a heading cut at a column wrap onto its next
lines (2026-11-14, F-20261114c-01: 85a@CAR3R-7 and about 40 CAB titles such
as "Supplementary conditions for." → "… for tail wheels."), keeps a hyphen
after a digit at a line wrap (F-20261114c-03: `§§ 3.1833.189`, also
"50foot", "30degree", `3.6073.609`), and allows one OCR mark before a
title. The `title-cut`, `lowercase-start` and `range-hyphen` scan checks
list what is left (staged tree, 2026-11-14):

- **Body begun on the heading line behind an OCR comma for its full stop:**
  CAB 440@R0 "General, Fuel tanks shall be.", 684@R0 "Battery vents, The
  battery.", 341@R0, 631@R0 "controls, (See also § 3.", 270, 637 and 667 at
  CAR3R-2. The title holds the first words of the text and the text starts
  mid-sentence. A split at `, [A-Z(]` would fix them, but needs checking
  against every heading it would change.
- **No full stop after the title:** 182@R0 "Definition of flight load
  factor The flight load factors specified."
- **False anchors:** 74@R0 "and the minimum weight as" (a cross-reference
  to §3.75 at a line start), 106@R0 "need not be exceeded, with." (§3.106's
  real heading is missed; its title is the tail of a sentence), 255@R0.
- **OCR in titles:** 113@R0 "Generali.", 636@R0 "Engine battery i tems.",
  676@R0 "indicati system", 584@R0 "jvead", 675@R0 "enegines". There is no
  override action for a title (`text.tsv` changes `text` only).
- **Hyphens lost at line wraps in compounds:** a wrap `take-` / `off` is
  joined as "takeoff" (84a@R0 had one, fixed by its override row). Only a
  hyphen after a digit is kept; a word list would be needed for the rest.

**To close:** a heading rule for the comma case checked against the scans,
`replace_text`-style rows for titles (a new override action), and the
anchor fixes, each checked with `compare_stages --full --only car`.

### CAR-15. Figures are not cut from the scans

**Importance:** medium · **Scope:** all CAR 3 figures · **Effort:** L

CAR 3's figures (V-n diagrams, Fig. 3-1, 3-2 …) are on the scanned pages;
OCR turns them into junk or splices their labels into sentences (`caps-run`,
`gibberish`, `figure-caption` scan checks). The figure pipeline (parent
docs/DATA_FORMAT.md §Figures) finds figures in born-digital PDFs only, and a
`tools/overrides/figures.tsv` row needs a `source_url`, which CAR versions
don't have (`source_url: null`).

**To close:** decide what a CAR figure cites (the scan's catalogue entry);
then find regions from the OCR word boxes (page areas with no reliable
words next to a `FIG.` caption) or write figures.tsv rows, and drop the
junk lines inside each region.

### CAR-16. Follow-ups from CAR-11/12/13 (2026-12-07)

The manifest corrections (`car_manifest.tsv`), effective dates
(`car_revisions.tsv`) and compile rows (`car_amendments.tsv`, 115 rows, 75
versions) are in tools and the tree is re-staged, but not promoted. Still
to do:

- **Resolution drop.** Building `data/` with the staged CAR 3 tree in place
  resolves 71499 TCDS references, down from 71782 (283 fewer). Find out which
  refs moved before promoting. Likely causes: the revision dates changed
  (CAR-11), CAR3-4 versions were inserted (CAR-13), or §3.86a became §3.87.
- **compare_stages can't diff the staged tree.** The committed emitter
  fails on the new override files. The extract diffs were reviewed: only
  sections that no longer swallow the next section, or contents junk that
  was dropped.
- **Compiled texts inherit base OCR.** §3.184 "crutsing"; §3.124 "1%" for
  1½; §3.702 and §3.705 figure and table OCR (see CAR-3). A
  `replace_text` fix on the base version carries into the compiled ones.
  `break_before` hints don't carry over, so §3.11 at CAR3R-6/-7 needed its
  own.
- **Figures.** New figures (3-13 at CAR3R-5, 3-12(b) at CAR3R-7) aren't
  cut (CAR-15). §3.244@CAR3R-7 is `unchanged` text.
- **Read the compiled versions against the scans.** The rows were checked
  against page images by hand, but no Sonnet read has been done yet.
- **Module size.** `s02_emit/car/emit.py` is 397 lines, over the ~350
  limit. Split it.
- **regs.csv still titles §3.681@CAR3R-7 "[Deleted.]".** R7 deleted only
  paragraph (b). The emitter keeps the previous title, but the warning still
  prints.
- **Docs.** Document the three new tables and the `missing` action in
  `tools/s00_docs/CAR.md`.

### CAR-17. Left open by the F-20261209-07..12 fixes (CAR 3 CAA)

**Importance:** medium · **Scope:** 9 sections · **Effort:** M

Fixed 2026-12-09: the C1 control characters (cp1252 decode in the extractor,
CAR-8), a section cut at a line-final "§", a heading's bracketed first
sentence, and OCR fragments in §§3.120, 3.174, 3.386, 3.700 and 3.780
(override rows). The sidecars carry such fragments because the OCR layer adds
lines the PDF's own text layer lacks. No general filter was safe: aligning
each page against `pdftotext -raw` flagged about 40 real fragments per
document. Each fragment is a `replace_text` row read against the page. What is
left:

- **§3.184 design-speed formulas are bitmaps** (V_c = 38√(W/S) for N and U,
  42√(W/S) for A; V_d = 1.40, 1.50, 1.55 V_c min; V_p = V_s√n), printed on
  pp.44-45 of CAR3-7_full.pdf. Their OCR no longer sits after §3.174, but §3.184
  still has no formula text (TEXT-11). The scans are 96 ppi: the radical
  extents, the subscripts and the V_p "N=" (probably n) are unreadable.
- **§3.186(a)@CAR3-0 formula operator.** The row writes
  `n = 2.1 + 24,000/(W + 10,000)`. The bitmap's operators look like ÷ in the
  scan, so the + comes from the rule as the same text prints it elsewhere, not
  from the pixels. §3.188's gust-factor formula is also a bitmap, and its OCR
  junk (`np,LIMITPOSITIVE*`, `ACHOHATIC`) still fills §3.188.
- **§3.233(b)@CAR3-0** holds `lO¥W.S+ 10` for a formula image.
- **§3.245@CAR3-0 (c)** holds `vertical ground ontacting ground
  simultaneously. reactions` (a page-edge fragment), and the Figure 3-11 table
  text at the end of the section.
- **Image OCR in three more sections** (found by the 2026-12-09 reader, also
  in data/): §3.267@CAR3-0 holds OCR of the Fig. 3-12 table and Fig. 3-13
  caption between (b) and its continuation; §3.354@CAR3-0 ends
  `§ 3.243. —_A_ Wer Wed`; §3.1@CAR3-7 and CAR3-10 hold `al IT-Sp ly f` in
  the "(d) Speeds —" line (CAR3-10 also after "son."). None is printed.
- **§3.700@CAR3-4 (a)** has a lone `1` after "is installed." It is printed
  there with no footnote text on the page, so it stays.
- **Source-faithful, no change:** §3.391@CAR3-4 prints `§ 3.386.[The` with no
  space. §3.703@CAR3-4 prints its subscripts as plain letters (`yo`, `y o`,
  `x o`) and ends with a `]` that has no `[`.
