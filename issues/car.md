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

### CAR-6. 73 `TEXT MISSING` versions are untracked

**Importance:** high · **Scope:** 73 TEXT MISSING versions (57 reached by a certification basis) · **Effort:** L

CAR holds 73 of the dataset's 104 `TEXT MISSING` versions (CAB reissue 63, CAA
10, 2026-11-07), none with a `provenance_notes` reason, and no issue lists
them. 57 are reached by a certification basis: 51 CAB versions on 27 models
and 6 CAA versions on 16 models. The CAR parser emits the marker for a section
it can't find, so some may be parser misses rather than absent text.

**To close:** record why each is missing, then recover the text from the scans
with a parser fix or `replace_text` rows.

8 of them were whole-section deletions (CSV title "[Deleted.]"), now
`deleted: true` versions through `tools/overrides/car.tsv` (2026-11-11). One
"[Deleted.]" row is not a deletion: CAR3R-7 deleted only §3.681(b)
(`CAR3R-7.raw.txt`:863-864), so §3.681 at CAR3R-7 needs its amended text, and
`input/regs.csv` titles it wrongly. The emitter warns about it on every run.

3 were parser misses, recovered 2026-11-13 (F-20261112-03): CAB 3.84a@CAR3R-0,
3.85a@CAR3R-0 and 3.85a@CAR3R-7. The splitter took no letter-suffixed heading
(`§3.85a`), so 3.84 and 3.85 swallowed them. 3.86a@CAR3R-0 is a manifest
error (CAR-13).

6 were bracketed sections the splitter missed (CAR-9), recovered 2026-11-14:
CAA 11@CAR3-12, 12@CAR3-3, 330@CAR3-14, 364@CAR3-7, 668@CAR3-7, 771@CAR3-13.
Recovered 2026-11-14 by extractor fixes: 113@CAR3R-0 and 186@CAR3R-0 (an
OCR mark before the title, `§3.113 | Generali.`, `§ 3.186 ' Maneuvering`, so
the text sat in 112 and 185), 606@CAR3R-5 (`§ 3.606 _ Induction`; the text
sat in 551) and 700@CAR3R-1 (a page-number line `~2-` glued to its heading).
Two contents-list texts became `TEXT MISSING` the same day: CAA 3.791@CAR3-0
(the CAR3-1 reprint the baseline is read from prints 3-1's new "Identification
plate", `CAR3-1.raw.txt`:22; the 1949 "Name plate" text is only in the
CAR3-0 scans) and CAB 3.241@CAR3R-0 (its text was the "§§ 3.241 through
3.257" cross-reference in §3.364).

### CAR-7. Section boundaries are wrong in sampled CAR texts

**Importance:** medium · **Scope:** 5 sampled sections, more unknown · **Effort:** M

Found by the 2026-11-08 accuracy pilot (PROC-17), which read 20 CAR versions
against page images. 5 have a boundary or omission error:

- CAR3-0 §3.422: stops at "compliance with §". The rest of (b) and all of (c)
  are missing, about 70 words. A section reference at a line end looks like the
  cause.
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

### CAR-8. cp1252 bytes in the CAA retype

**Importance:** low · **Scope:** 48+ CAA versions (68 hits) · **Effort:** S

48 CAA versions (42 at CAR3-0) hold C1 control characters where the source has
punctuation (68 `encoding` hits in CAA versions on 2026-12-06): `\x97` for an em dash (57 places, "Subpart B\x97Flight
Requirements"), `\x92` for an apostrophe ("pilot\x92s", 17), `\x93`/`\x94` for
quotes. The retype was decoded as Latin-1 instead of cp1252. Found by the
`encoding` scan check (2026-11-12).

**To close:** decode the CAA retype as cp1252 in the extractor, re-emit, and
rewrite the scan baseline.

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

### CAR-11. CAA revision dates are adoption dates, not effective dates

**Importance:** high · **Scope:** 8 of 13 CAA revisions, some CAB; decides TCDS resolution · **Effort:** M

`caa/car-3/_document.json` `effective_date` comes from the `Effectivity Date`
column of `input/regs.csv`. For 8 of 13 amendments that column is the
adoption date printed on the narrative PDF
(`input/Regs/CAR/3/CAR3-N.raw.txt`, "Adopted:" / "Effective:" header):
CAR3-1 (data 1949-11-02, effective 1949-12-07), CAR3-3, -8, -10, -11, -12,
-13, -14 (CAR3-14: data 1956-02-07, effective 1956-03-13). CAR3-5, -6, -7, -9
are one day early (CAR3-7: data 1952-03-04, "Effective: March 5, 1952"), and
CAR3-2 is a month early (1950-01-06 vs 1950-02-06). The CAB reissue mostly
matches (CAR3R-1, -3, -6 effective; CAR3R-4 is the adoption date; the rest have
no header to compare). Found 2026-11-13 while looking up FR cites
(F-20261112-05). The dates order revisions and decide which one a TCDS date
resolves to, so a basis dated between adoption and effectiveness picks the
wrong revision.

**To close:** take each revision's date from the narrative header (an override
column, or a CAR revisions table with evidence), check the reissue dates
against the FR text in `input/Regs/CAR/FR/`, re-emit, and check that TCDS
resolution doesn't change unexpectedly.

### CAR-12. CAB amendment versions hold amendment instructions, not sections

**Importance:** high · **Scope:** 40 of 91 CAB amendment versions; format decision · **Effort:** L

The CAB reissue amendments (CAR3R-1 to CAR3R-8) are Federal Register
narratives. They print only the changed paragraphs, between `* * *`
elisions and "By amending § 3.NN …" instructions. The extractor slices the
narrative at section headings, so a CAR3R-N version is that slice, not the
section as amended. 40 of 91 non-deleted CAB amendment versions contain
`* * *`, "By amending" or "to read as follows" (2026-11-13). Examples:
120@CAR3R-5 is only the new (g), OCR-damaged ("* * * s a (g) * . 8 )"), and
it runs on into "8. By amending § 3.384"; 85a@CAR3R-7 and 1@CAR3R-7 each end
in the next item's instructions. CAR-3 (narrative instructions read as text)
and CAR-7 (CAR3R-2 §3.75 and §3.383) are instances. Found by the 2026-11-12
audit (F-20261112-03).

Since 2026-11-14 the extractor cuts each slice at the next instruction
(`§ 3.86 [Amendment]`, `5. By amending …`, a `§§ 3.124-1, 3.124-2
[Deletion]` heading, the closing `(Secs. …)` authority and `[F.R. Doc. …]`
filing lines) and ignores headings in a narrative's preamble (before "In
consideration of the foregoing"). That removed 207 `amendment-text` scan
hits from the CAB versions. What is left is the decision above, plus:

- **Instruction-only amendments stay `TEXT MISSING`.** 86@CAR3R-5 ("By
  amending § 3.86(a)(1) by deleting '1.3Vs1' and inserting in lieu thereof
  '1.5Vs1'", `CAR3R-5.raw.txt`:117-120) and 86@CAR3R-7 ("by deleting the
  words 'true indicated' and inserting in lieu thereof 'calibrated'",
  `CAR3R-7.pdf` p. 2 col. 3) print no text of §3.86, only the instruction.
  So do 184@R7 and 779@R7, and 396@R2 is named only in the preamble. These
  four held preamble or instruction text in `data/` before.
- **Partial versions.** 700@CAR3R-1 now holds only its new (a); item 2 of
  the same narrative deletes (e) and redesignates (f), which the version
  doesn't show. 85a@CAR3R-7 is the elision, (b) and the new (b)(2): it stays
  flat, because the elided (1) breaks the label sequence (a `break_before`
  row goes `flat-failed`).
- **Text the cut drops.** An instruction that quotes the new wording
  ("7. By amending § 3.343 by inserting … a new sentence to read as
  follows: …", `CAR3R-2.raw.txt`:101-104; §3.124(a)@R7; §3.690@R7) is
  no longer in the section before it, and is in no version: 343@CAR3R-2 is
  `TEXT MISSING`.

**To close:** decide what a CAB amendment version should hold. Either
compile the amended section (the previous version with the instructions
applied, checked against the narrative), or mark the version as a partial
amendment, which needs a format change (docs/DATA_FORMAT.md).

### CAR-13. `input/regs.csv` misses or misnumbers CAR sections

**Importance:** high · **Scope:** 2 manifest errors (3.86a, CAR3-4) · **Effort:** M

The CAR manifest is hand-compiled, and the extractor keeps only sections it
lists (baselines) or writes nothing for the rest (amendments). Found
2026-11-13 while fixing F-20261112-03:

- **CAB 3.86a is §3.87.** The reissue has no §3.86a. It prints "§ 3.87
  Landing requirements; airplanes of 6,000 lbs. or less" (`CAR3R-0.raw.txt`
  contents line 86, heading line 1722; line 1499 cites "§§ 3.84a, 3.85a, 3.87").
  So `86a.json` is `TEXT MISSING` and 3.86@CAR3R-0 carries all of §3.87's text.
- **CAA amendment 3-4 is missing.** regs.csv has no 3-4 rows and
  `caa/car-3/_document.json` has no CAR3-4 revision, though
  `input/Regs/CAR/3/CAR3-4_Part{1,2}_full.pdf` exist. CAR3-4 is the first CAA
  compilation to print §§3.84a, 3.85a and 3.87, so 3-4 probably added them and
  amended 3.84 to 3.86. CAA has no 3.84a, 3.85a or 3.87 at all, though
  compilations 3-4 to 3-14 print them.

**To close:** a reviewed manifest correction, kept in git with evidence (an
override table, since regs.csv is a gitignored local file). Then re-extract,
re-emit, and check TCDS resolution for CAR 3 dates between 3-3 and 3-5.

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
  real heading is missed; its title is the tail of a sentence), 255@R0,
  CAA 0@CAR3-10 "… maximum weights of.".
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
