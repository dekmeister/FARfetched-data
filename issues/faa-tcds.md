# FAA TCDS and aircraft (TCDS-)

FAA TCDS parsing into `data/aircraft/`. Pipeline:
[tools/s00_docs/FAA_TCDS.md](../tools/s00_docs/FAA_TCDS.md). Aircraft
overrides: `tools/overrides/aircraft_links.tsv`, `aircraft_holds.tsv`.
[Index](../ISSUES.md)

## Pending runs

### TCDS-12. Part 36 lines the re-parse left without references

**Importance:** medium · **Scope:** 16 lines, about 10 models · **Effort:** M

The re-parse landed in b3ca90c: 69 models and 88 entries gained `references`.
On the 2026-11-08 `data/`, these FAA lines still cite Part 36 and have none
(16 entries, more than the 7 first listed):

- No amendment to pick: "FAR 36 as amended on the date of certification"
  (A00003SE, 4 models), and the PC-12 open range "Amendments 36-1 through
  amendment in effect at the time of U.S. Type Certification" (A78EU, 2).
- Composite lines that do name an amendment: A25SO PA-46-310P and -350P (2 on
  -350P), -500TP ("FAR 36, Appendix G, Amendment 36-22"), -600TP, -701TP,
  PA-46R-350T, and A00007SE Kodiak 100.
- A37CE 208: two Part 36 notes sit inside an entry typed `special_condition`.

**To close:** leave the first group at `references: []` unless a rule for
"as amended on the date of certification" is agreed. Fix the rest in the parser
or with a reviewed `tools/overrides/tcds_entries.tsv` row.

### TCDS-21. FAA aircraft unpublished for a confirmed blocker

**Importance:** high · **Scope:** 13 FAA TCDS, about 24 models · **Effort:** L

The 2026-12-05 TCDS review unpublished 150 aircraft files, one row each in
`tools/overrides/aircraft_holds.tsv` (the model list is there). On the FAA
side a reader found, against the local TCDS PDF, one of these (most with high
confidence):

- **Basis stops early or lines are lost.** A00003SE T240 (SC 23-160-SC, ELOS
  ACE-99-02 and Exemption 10605 after the S/N T24002049 line, p. 12);
  A00018AT HA-420 (six ELOS: ACE-15-09, -10, -11, -15, AT15774AT-A-F-1,
  AT16447AT-A-A-1, p. 6-7; the same TCDS also lost operational statements);
  A00072CE PC-24 (item 8 ditching cut after one line, so 23.807 and
  23.1415(a)(b) are lost, p. 7-8); A00059SE E1000 (ELOS memo number
  TC11773SE-A-F-1 lost and typed `regulation`; the second ELOS A-F-2
  missing); A00012NY DA 62 (the last ELOS merged with the separate
  "Exemption:" section, so Exemption 17927 has no line of its own).
- **A paragraph list read as one paragraph.** 3A12 172R/172S: 23.562 (a),
  (b)(2), (c)(1)-(3), (c)(4) at 23-44 parse as (c)(4) only.
- **Option and serial scopes nested wrongly.** A25SO PA-46-350P/500TP/600TP/
  701TP (11 defects: options nested under the SB1195B antenna serials, the
  Avidyne list split across a page and its tail shown as basic basis,
  non-Halon extinguisher scoped to NXi, ELOS memo numbers shifted by one,
  model-wide items under the landing-gear warning inhibit option, a
  whole-Part 23 reference that ignores the stated 23.562/23.573 exclusion);
  A19SO PA-44-180T (PA-44-180 option lines attributed to the T); A37CE 208
  (one runaway special-condition line with no references, the G1000 S/N scope
  lost on 23-20..23-57, the 208B/G1000/PT6A-140 additions missing); A60EU
  TBM 700 (#19-22 take the preceding ENVIRO heading's applicability); A1WI
  525B (the "Exceptions" line has no references, so the excepted sections
  resolve at the wrong amendment; basis stops after the ELOS).

Related: TCDS-1, TCDS-3, TCDS-7, TCDS-12, TCDS-16 (same causes, not yet
fixed). The EASA side of the same hold is ETCDS-27.

**To close:** fix each cause in the FAA TCDS parser or with reviewed
`tcds_entries.tsv` rows, re-stage, read the TCDS against the PDF, delete the
model's hold row, then `promote --aircraft`. Two shared causes cover most
files: scope nesting (A25SO, A19SO, A37CE, A60EU) and a basis that ends early
(A00003SE, A00018AT, A00072CE, A00059SE, A00012NY).

### TCDS-22. Hold review: policy calls and untriaged findings on kept aircraft

**Importance:** medium · **Scope:** 212 kept aircraft, 248 findings · **Effort:** L

The same 2026-12-05 review read the 271 other published files (212 kept) and
made these calls, which can be revisited:

- A verbatim line with no `references` was not a blocker, even a reversion or
  override line, so kept models can show a later amendment than the TCDS
  requires.
- A category the TCDS gives but we don't publish *was* a blocker (12 files
  are out for that alone; readers had rated it major): ETCDS-28.
- Basis content deferred to notes elsewhere in the TCDS counted as missing.

Not done: the kept files' own findings (200 major, 48 minor, counted per
model) were not triaged. Their text is only in
`tools/out/tcds_review_2026-12-05/` (gitignored, so local: back it up with
PROC-10). The earlier per-run findings on aircraft that are still published
(2026-11-12 to 2026-12-02) are subsumed by this review plus ETCDS-23, -25
and -26. Also: the tools test `test_da40_golden_is_the_promoted_file` fails
while the DA 40 is unpublished, and the `reason` column of every hold row
points at `reviews/DATA_FINDINGS.md` entries that no longer exist.

**To close:** triage the 248 findings by manufacturer into the items above
(or fix them), settle the hold policy, make the DA 40 test follow the hold
(or republish the DA 40), and rewrite the `reason` column to name TCDS-21 /
ETCDS-27 to -29.

### TCDS-23. Boeing 737 (A16WE Rev 82) is partly built and not selected

**Importance:** medium · **Scope:** 17 models, one TCDS · **Effort:** L

The multi-model work (shared basis lines copied to the models their scope
names; decisions D1–D7 in `docs/DATA_FORMAT.md` and `docs/SCHEMA_HISTORY.md`)
is promoted for A2NM (757) and A16NM. For A16WE, the 737 Classic (-100 … -500,
six models) and NG Section VII parts A–D (-600/-700/-800) are built and
committed (tools `858927e`) but not read and not promoted. A16WE is not in
`overrides/faa_tcds_selection.tsv`, so a rebuild stages none of it. Don't add
it until the first point below is decided.

- **Part E (737-800BCF) parses wrongly.** Its three grid tables (Section/Amdt/
  Applies To, the 25-0 thru 25-138 exceptions table, SC/exemption/ELOS) are
  vertically centred cells. Text parsing glues 20+ rows per entry, duplicates
  one, and drops rows 25.1301–36.103 and the "25-0 through 25-138 with
  exceptions" headline. **Decision needed:** build grid parsing now
  (`pdf_grid.py`), or hold the -800 back until it exists.
- **Sections VIII–X (-700C, -900, -900ER)**, the same pass as part A. The
  scratch build fails on 25.853(d)(3) at 25-72 (-700C, -900; as A2NM:
  `references: []` plus a note row) and on 25.831(a)(g) at 25-41 (-900ER);
  one 3,595-character glued ESF entry on the -900; about 30 unreferenced
  regulation lines each on -700C and -900.
- **737 MAX (Table A-1)** is a grid with merged cells across models.
  `pdftotext` can't tell a merged cell from a single one; the PDF draws real
  cell rules that `pdftocairo -svg` exposes. A prototype on pp. 72–106
  recovered 600 rows, 90 varying by model. Plan: a reusable extractor plus a
  second method (cell tiling from word centres) that fails loud on
  disagreement. Per cell: an amendment gives an entry with a scoped ref
  `to: 25-N`; `NA` gives `references: []`; `N/A` (D4, recommended: an `other`
  entry with `references: []`); blank gives no entry; System/Area and Notes go
  to `applicability`. The 737-8 whole-part headline gets `references: []` (D5,
  recommended). Appendix rows (`F25.3`) map to the single `F25` provision, so
  `references: []` at first. D6, how much of the 600 rows readers check:
  proposed all 90 varying rows, a 5% sample of the rest, every `NA`,
  `(See Note)` and appendix row.
- **A16WE golden test** for all staged models; extend `test_a16we_classic.py`
  for the NG rules; document the NG rules in `tools/s00_docs/FAA_TCDS.md`;
  then Sonnet reading of Classic and NG; then add to the selection list.
- **Split `s02_emit/faa/tcds/segments.py`** (about 620 lines, limit about 350).
- **Two minor reading findings, unlogged:** SPX/G100 ESF entry 22 glues the
  25.1203(a) ESF to the lead-in of 23-24; entry 25 glues the optional-
  requirements intro and its two rows.
- **Before promoting anything from A16WE:** scratch build (copy `data/` to the
  scratchpad, add the staged models, `build.py --data-dir … --out …`) and read
  the levels in `cert_basis_resolved`. Goldens pin no provisions, so only the
  build catches a missing paragraph.
- **Related, not started:** EASA port of the shared-block rules (IM.A.503
  C90A/GT/GTi, then IM.A.071 and IM.A.188; `scope`/`copy` are fatal in the EASA
  parse today), which closes ETCDS-6 (its TBM 700 example is wrong: that TCDS
  keys its basis by variant in B.II) and narrows ETCDS-7 and TCDS-5. Parts 26
  and 34 aren't in the dataset, so 737 lines citing them stay unresolved
  (TCDS-13).

**To close:** the part E decision, the steps above, and promotion of the 737
models. The full handover is in git:
`git log -- reviews/2026-11-10-multi-model-tcds-proposal.md`.

## Parser gaps

### TCDS-14. Model heading numerals that skip a value

**Importance:** low · **Scope:** 22 unselected TCDS · **Effort:** M

After the 2026-11-11 heading fixes, 22 aircraft TCDS still have numerals that
skip, run backwards or start after I (engine TCDS left out). The sequence
guard refuses the model before each gap, so a missed heading can't merge into
it, but each case needs reading: either a heading shape the parser still
misses, or a TCDS that really numbers that way.

- Start after I: 1A14 (III), A-655, A-675, A-787, H5NE, TC_1 (II), H9SW (IV).
- Skip: 1H15 I→III, 2A3 XIV→XVI, 3A23 XXXVIII→XXVIII, 4A21 IV→II, 4A26
  II→IV, 7A14 XII→XIV, A14SO XXII→XXV, A17WE I→IV, A1NM I→III→V→VII, A1PC
  III→VI→V, A21EA-1 V→VII, A2PC IV→I, A43NM II→IV, A16EU II→I, T00003NY II→VI.

None is in `faa_tcds_selection.tsv`. Scan: run `find_model_headings` /
`numeral_gaps` over `pdftotext -layout` text of `input/TCDS/FAA/`.

**To close:** read each against its PDF; fix the parser for real heading
shapes, and leave a true numbering to the guard's warning.

### TCDS-1. Cirrus-style "additions" layered on a base line

**Importance:** medium · **Scope:** Cirrus family and others; decision · **Effort:** M

A00009CH SR20/22/22T and others. The scoped additions ("For aircraft
equipped with Garmin G1000 …: 14 CFR 23.1308 thru Amendment 23-57") are
separate entries, with the equipment/serial scope as verbatim
`applicability`. Options: (a) keep that; (b) structured applicability
(ROADMAP-5); (c) an entry-level "supersedes entry N for scope S" link.

**To close:** a decision, before Cirrus is promoted.

### TCDS-3. A designation appears twice on one TCDS

**Importance:** medium · **Scope:** 49 TCDS · **Effort:** M

A19SO `PA-44-180`, A37CE `208B`; 49 TCDS in the corpus. Such models are not
staged. Some are continuation pages repeating a multi-model heading (A3EU).

**To close:** a merge rule (two `tcb` entries, or one list with scoped
`applicability`) or a merge per TCDS.

### TCDS-4. EASA CS-23 citations on FAA TCDS are unresolved

**Importance:** low · **Scope:** 1 TCDS (A57CE) · **Effort:** S

A57CE DA 62 (17 lines, "Significant Regulatory Differences … CS-23"). The
interpreter now reads `CS 23.573 Damage tolerance … (CS 23, amendment 2)`
and `(CS 23, Initial issue)` as a section at that level, and `CS 23.0049` as
23.49 (tools, 2026-11-13); `data/` still has `references: []` on those lines.
The "equivalent to 14 CFR Part 23 … through 23-55" line stays FAA.

The DA 62 is unpublished (TCDS-21: A00012NY's exemption), so this closes
only with that fix.

**To close:** re-parse A57CE, restage the aircraft and promote.

### TCDS-5. Cover models not matched to headings

**Importance:** medium · **Scope:** 397 TCDS, 1,151 designations · **Effort:** L

397 TCDS and 1,151 designations (as of 2026-11-01), e.g. 1A2/1A4 PA-18/PA-20
variants, 1G1/1G10, 1H11. Top skip reasons: no category on heading 227, no
certification basis 153 (+45), no model headings 65, zero entries 11.

**To close:** work through the skip reasons before the parser runs wider.

Narrowed 2026-11-11: headings with no separator, a deep indent, a dated
model list or a page-top repeat are now read, and a cover "737-300 Series"
matches heading "737-300" (A16WE: 16 unmatched to 0). The counts above
predate that.

A cover spelling that differs from the heading by a space still warns: A00011LA
Rev 13 cover "GA8-TC320", heading "II. GA8-TC 320" ("cover models with no model
heading parsed: GA8-TC320"). Both models stage; only the warning is wrong.

Re-count of the category skips, 2026-11-12 (939 Current aircraft TCDS, by
regex, not read): 600 models in 236 TCDS had no category on the heading. 94
(about 45 TCDS) print one elsewhere that the parser misses, e.g. A28NM "I.
Type A318-100 Series Transport Category Airplanes", A21NM a wrapped "Transport
Category", 4A21 "(Transport Aircraft)". 383 (100 TCDS) print none but cite a
Part: 255 of them are balloons (Part 31, no category in the closed set), 10
21.17(b) special class. 123 (89 TCDS) show nothing detectable (gliders, pre-CAR
3 types). A category no TCDS prints now needs a reviewed row in
`tools/overrides/tcds_categories.tsv` (A2NM has one); it is never inferred.
Detail: `reviews/2026-11-12-multi-model-blockers.md` Q1, in git at acadefc.

### TCDS-6. 3A12 "Equivalent Safety Items" header-row serials

**Importance:** low · **Scope:** 1 TCDS, 3 serials · **Effort:** S

17261445, 17261578, 17265685 are applied to both items under the row. It
isn't clear whether they scope both items or only the airspeed one.

The 172R and 172S are unpublished (TCDS-21: 23.562 parsed as (c)(4) only).

**To close:** check the PDF when the 172 is re-staged.

### TCDS-7. Citation 525-family parse gaps

**Importance:** medium · **Scope:** Citation 525 family, 3 models · **Effort:** M

- Serial applicability isn't picked up when combined with an "except the
  following paragraphs applicable for Engines and FADECs" list, or with
  non-contiguous serial sets ("525-0600 thru 525-0684, 525-0686 thru
  525-0701").
- Several ELOS in one line aren't split (525B display 21 holds ACE-00-01A plus
  two others).
- Sub-paragraphs (4a/4b, 6.a.1/6.a.2) should usually be separate entries.
- The 525 "Additions" tables aren't parsed.

**To close:** parser fixes, checked against
`data/aircraft/textron-aviation-inc/525*.json`.

### TCDS-8. `tcds.source_url` is not filled for FAA TCDS

**Importance:** low · **Scope:** all FAA TCDS · **Effort:** S

**To close:** fill it in the FAA parser.

### TCDS-9. Restricted-category TCDS without a certification-basis field

**Importance:** low · **Scope:** 7 restricted-category TCDS · **Effort:** S

Air Tractor A17SW; 7 of 201. Reported and not staged; the schema can't
represent them, by decision.

**To close:** revisit only if they are wanted.

### TCDS-15. Part 26 compliance outside the basis blocks: only A2NM's form is read

**Importance:** low · **Scope:** 7 TCDS · **Effort:** M

A Part 26 field label in a "Data Pertinent to …" section is now a basis block
for that section's models (tools `s02_emit/faa/tcds/part26.py`,
s00_docs/FAA_TCDS.md). A2NM's four models gain p. 7: the §21.101(g)
statement (no amendment, `references: []`) and 26.11 at 26-0; 26.43, .45,
.47, .49 at 26-1; 26.33 at 26-3, which resolve once Part 26 is promoted.

Left, from a scan of the other seven (scripted, not read; none is selected
in `faa_tcds_selection.tsv`, so nothing of theirs stages today):

- In a **model section**, after the basis block has ended: A20EU (three
  models, the statement as prose with no label), A21EA ("Part 26 –
  Continued Airworthiness" as a two-column label), A58NM and T00063IB
  ("Part 26 of the Federal Aviation Regulations:" at col 0). The rule
  deliberately skips model sections.
- In a pertinent section but **past label position** (col 9+), inside
  basis layouts the parser doesn't find as a block: A56NM (col 35),
  T00011AT (col 18-20, five sections; Legacy 650 "14 CFR Part 26:" holds
  exemption text).
- A57NM ERJ 190-100/-200 (col 8) is read by the rule: the statement only,
  plus the page footer "13 of 20 A57NM", which the furniture stripper
  leaves in that TCDS. Its § 26.43/.45/.47 lines above the label are a
  compliance table, not read.
- Most of these give only the §21.101(g) sentence, which names no
  amendment; A57NM -300/-400 ("including Amendments 26-1 through 26-6")
  already sit inside a block.

**To close:** when one of these TCDS is selected, read its Part 26 lines
and widen the rule (model sections, or the label's column) with that TCDS
as the test.

### TCDS-16. A paragraph excluded from the basis can't be expressed

**Importance:** low · **Scope:** about 12 TCDS; contract change · **Effort:** L

An `exclude` reference takes no `paragraph` (docs/DATA_FORMAT.md). A2NM 757-300
"25.858(a) Cargo Compartment Fire Detection System — not part of the TC basis":
the row stays visible with `references: []`, and the headline "Part 25 …
through 25-85" still holds 25.858 (the 25-54 version) with (a) in it. Decided
2026-11-12: accept for now, since the resolved grain is the provision version
and (b)–(d) do apply.

Other paragraph-level "not part of the basis / not applicable / does not apply /
except (x)" lines found by text scan, not read: A21EA, A-817, A14EA, A1NM
(25.803(c)(8)), A20WE (25.1103(d)), A21EA-1, A28NM, T00001SE (25.812(g)),
A16WE ("25.807 (except (g)) 94"), A46EU, A77EU, H1NE. Some give the paragraph
another level rather than excluding it. None is resolved in `data/` today.

**To close:** when a case changes something a user filters on (or at the 737 NG,
A16WE), read these lines and decide on a contract change (exclude with a
paragraph: schema, `certbuild/resolve.py`, a `cert_basis_resolved`
representation, `SCHEMA_VERSION`, the app).

### TCDS-17. Older "referenced above may be accessed" notes end the basis

**Importance:** medium · **Scope:** A58NM (A380), T00063IB (A350), A60NM · **Effort:** M

A pointer note inside a basis ("NOTE: The FAA Special Conditions referenced
above may be accessed at internet location: http://www.airweb.faa.gov/…" or
"…rgl.faa.gov…") is read as a `NOTE` field label, so the block ends there and
the findings, exemptions and environmental standards after it are lost. Seen
by a corpus diff on 2026-11-12, not read against the pages: A58NM (A380) and
T00063IB (A350) lose their ELOS lists, exemptions and Parts 34/36. A60NM
keeps its lines because its note is indented, but the note stays as an entry.
Only the DRS wording ("may be accessed via the Dynamic Regulatory System",
A16NM) is skipped today: widening it to the airweb/RGL wording removed the
note A60NM uses as the end of its special-conditions list, and its ELOS items
then took the special-condition type.

**To close:** skip the airweb/RGL notes too, with the note ending the open
family segment (as a blank-separated paragraph does), and check A58NM,
T00063IB and A60NM with the corpus line diff.

### TCDS-19. "FAR 36.1(a)(2) … amendments 1 through N" is not read

**Importance:** medium · **Scope:** 342 lines in 66 TCDS · **Effort:** M

342 regulation lines in 66 FAA TCDS (whole-corpus run, 2026-11-13, counted by
regex, not read) cite Part 36 by its applicability paragraph: A00011LA Rev 13
p. 5 "FAR 36.1(a)(2), dated December 1, 1969 with amendments 1 through 24
…". `interpret` gives `no_pattern`, so the noise basis has no reference.
§36.1(a)(2) is the paragraph that makes Part 36 apply to propeller-driven
small airplanes, so the line states Part 36 through the amendment named. For
GA8 and GA8-TC 320 this is a reviewed `tcds_entries.tsv` row
(`{36 to 36-24}`, `{36 to 36-28}`).

**To close:** read "36.1(a)(…)" followed by an amendment range as Part 36 as a
whole in `tcds_refs.interpret`, run the corpus diff, and drop the two A00011LA
rows once the parser gives the same references.

## Process

### TCDS-20. Manufacturer names: former names aren't published, and the corpus has more variants

**Importance:** medium · **Scope:** 51 name groups; former-name decision · **Effort:** M

`tools/overrides/manufacturers.tsv` (typed rows: `spelling`, `renamed`,
`distinct`, optional TCDS scope; built 2026-11-13) gives each company one
name and keeps lookalike companies apart. Rows are written only when a
staged TCDS needs one. Two things are left:

- **Selecting more FAA TCDS will stop assemble for review.** The FAA and EASA
  catalogues hold 736 aircraft holder names, 51 groups of them sharing a
  `company_key` (Piper Aircraft Inc. / Piper Aircraft, Inc.; The Boeing
  Company / BOEING COMPANY (THE); Bellanca Aircraft Inc. / Corporation;
  Grob Aircraft AG / SE, a change of legal form, so `renamed`). Each needs a
  row when its second spelling is staged. Different companies that look
  alike in the catalogue: Textron Aviation / Textron Aviation Defense, Bell
  Textron / Bell Textron Canada, Airbus / Airbus Canada Partnership /
  Airbus Helicopters, Helio Aircraft Corporation / Helio Aircraft LLC. A
  bare "Diamond Aircraft Industries" (one FAA TCDS) can be either Diamond
  company: it takes a TCDS-scoped row.
- **Former names and marques aren't published.** Since v13 (2026-11-13)
  each TCB keeps its printed holder (`tcds.holder`) and each manufacturer a
  display group (`manufacturer_group`, `tools/overrides/manufacturer_groups.tsv`),
  but a name that is neither is still unsearchable: someone searching
  "Cessna" or "Israel Aircraft Industries" doesn't reach Textron or GALP
  models (the app hard-codes `cessna → textron`). Marques are the same
  problem: Textron Aviation Inc. holds the Cessna, Beechcraft and Hawker TCs,
  and a group is per company, so all three show as one. The TCDS print the history ("TC Holder Record: Israel Aircraft
  Industries, LTD. transferred ownership … to Gulfstream Aerospace LP on
  March 26, 2002"; A60EU: "changed from DAHER AEROSPACE to DAHER AIRCRAFT,
  SAS on August 19, 2025").

**To close:** the first closes itself as TCDS are selected (assemble names
each lookalike group, in `manufacturers.tsv` and `manufacturer_groups.tsv`).
The second is a contract decision: a `former_names` list, or a
`manufacturer_names` table, filled from the TCDS holder records rather than
from override rows. A marque would be a TCDS-scoped name, decided with it.
Also: when EASA.A.004 (A330) is staged, AIRBUS S.A.S. joins the Airbus
lookalike group and needs a `manufacturer_groups.tsv` row ("Airbus").

### TCDS-10. Path collisions when the parser runs on the whole corpus

**Importance:** low · **Scope:** 24 fragments · **Effort:** S

On a whole-corpus run, `aircraft.assemble` staged 1,446 of 1,470 fragments: 24
collide on path because the same designation appears under two TCDS
(PA-36-285/-300/-375 on A9SO and A10SO; OH-13H on H5SW/H7SW). `assemble`
fails loud and leaves them unstaged. Not visible today (the staged set is the
TCDS in `tools/overrides/faa_tcds_selection.tsv`).

**To close:** an `aircraft_links.tsv` row per pair if it is one type design,
else a holder/designation difference from the TCDS. List them with `uv run
python -m tools.s02_emit.aircraft.assemble`.

### TCDS-13. Most regulation lines on aircraft have no references

**Importance:** high · **Scope:** 1,074 of 1,794 regulation entries · **Effort:** L

From the 2026-11-13 `data/`, FAA and EASA together:

- 1,074 of 1,794 `regulation` entries have no `references` (FAA 253 of 732,
  EASA 821 of 1,062). Some are fragments, so this is an upper bound. The
  audit check `regulation-no-refs` now counts only lines that name a document
  `data/` holds (14 CFR 23/25/26/27/29/36, CS-23/25/27/29, CAR 3): 594.
- The interpreter's reason for each, with tools as of 2026-11-13: EASA
  `no_pattern` 651, `partial` 100, `doc_not_in_dataset` 68; FAA `no_pattern`
  110, `unknown_revision` 45 (23-64 and later: FAA-29), `partial` 43,
  `doc_not_in_dataset` 38 (includes lines whose section isn't in the
  document at that level).
- 14 CFR 27, 14 CFR 29, CS-27 and CS-29 are referenced by no aircraft
  (ROADMAP-9, ROADMAP-10).

Fixed in tools on 2026-11-13, waiting for a restage and promotion (25 lines,
none with references today): "Amendment. 23-62" and "Amndt. 23 -64" (A25SO,
A19SO, A00003SE), the DA 62 CS form (TCDS-4), "CS-23 Amendment 4: 23.853, …"
(level, colon, sections: PZL M28, G 115E), and the ELOS citation "14 CFR §
23. 807(e)" (A62CE P2006T, citations not references).

Forms seen in the audits (F-20261112-08, F-20261113-09) that
the interpreter still doesn't read:

- A level given by date: "FAR 23.1559 effective March 1, 1978", "FAR 23.1545
  effective December 1, 1978" (Cessna 172 and 206 families, about 40 lines),
  "CS-23 of 14 Nov 2003" (EMB-500). Readable only by matching the date to a
  revision's `effective_date`, which `KnownDocuments` doesn't load.
- A subpart scope: "FAR 23 Subpart B as amended through Amendment 23-45"
  (PZL Wilga and Koliber, 11 lines, `partial`). Needs subpart membership at
  that level.
- The PC-12/47E compact table: "23.1331 a,b1-2, c (23-43)", "23.571 a
  (23-45)" (paragraphs without brackets).
- "FAR 23 incl. Amendment 23.1 and 23.2" (SIAT 223, a dotted designator);
  "Amendments 23-1 through 1- 23" (R3000, garbled range).
- Cross-references to another field: "(for applicable amendments see
  A.II.4)" on the Piper EASA TCDS, "As per para. A.II.5".
- Amendment 23-64 and later: fixed in tools 2026-11-14 (FAA-29), waiting
  for a restage and promotion. On the 2026-11-14 staged tree, 35 of the 56
  lines that cite 23-64+ or §23.2xxx resolve (plus the 408's whole-part line,
  A00016WI not staged). The rest are forms in this list, independent of
  FAA-29: a level before the list across a note ("as amended by Amendment
  23-64 (see NOTE 9): 14 CFR 23.2010 and 23.2325(g)", 3A12, A4CE); "Appendix
  A" in a section list (TBM 700); a level-less trailing "§ 23.2005
  Certification Level …" or "§ 23.2010 … DDS" (Bristell B23, PC-24, PC-12);
  titles between sections (Kodiak 200); a paragraph range "23.2270 (a) – (d)"
  (DA 42); the 408's optional design regulations, which state no level.
- List headers split from their sections: "Additions for 14 CFR Part 23
  Amendment 64:" (3A12, A4CE) and A37CE's "Additions for … 14 CFR Part 23 as
  amended by Amendment 23-64 (see NOTE 9):" are entries of their own, and the
  sections are the next entry ("23.2000, 23.2005, 23.2010, 23.2325(g),
  23.2510", `no_pattern`). The interpreter now refuses the header a
  document-wide ref; joining the two entries is a TCDS layout fix.
- An unclosed "(Note:" on a basis line (one of the F-20261112-08 leads).
- Sections the dataset lacks at the cited level: CS 23.1310 at CS-23
  Amendment 4 (PZL M28; no `cs-23/1310.json`).
- Elect-to-comply lines on Textron 4000 (#36-38) and lines split mid-list at
  page breaks (pa-46-500tp #3-#5, pa-44-180t #5, a-1a #1/#2): the split is
  F-20261112-09, not a reading gap. Since 2026-12-01 two of them would read
  (comma paragraph lists), but with the wrong scope (A25SO PA-46-350P Avidyne
  Entegra list cut at p.10/11, PA-46-500TP G1000 Phase III list cut at
  p.14/15), so entry rows withhold their references.
- Composite G1000 "Additions" tables on 206H/T206H and 172S, CS-25 on
  700/C-295, and JAR 25 on MD-90-30/717-200 (JAR: not in the dataset).

Other causes seen in a sample:

- Documents not in the dataset: JAR (34 of the 114 TCBs cite it; ROADMAP-3
  ranks it low), BCAR, 14 CFR 34.
- Date-and-amendment prose ("FAR Part 23, effective 1 February 1965, as amended
  by …").
- Basis lines split where they wrapped ("February 1965, Amendment 23-1 thru
  23-31").
- Inline exceptions that a reference can't state without a judgement. A2NM
  757-200/200CB/200PF headline (p. 7): "Part 25 with Amendments 25-1 through
  25-45 … except Section 25.109 Amendment 25-42, …, 25.365(e)(1) and (2)
  Amendment 25-54 (aft cargo compartment); 25.365(e)(1) and (2) Amendment 25-0
  (forward cargo compartment) …". The parser leaves it `partial`, so those
  three models have no Part 25 headline reference (and the headline guard
  can't see it). It looks expressible by a `tcds_entries.tsv` row: the
  headline `to 25-45`, scoped refs for the -46/-49 sections, and
  25.365(e)(1)(2) at 25-54 as a paragraph ref with the compartment split in
  `applicability_notes` (forward = 25-0, the version 25-45 already gives).
  Two judgements first: whether "25.901(d)," takes the 25-46 that ends its
  list, and whether a whole-row/paragraph-row pair is the right reading of a
  compartment split. Not read against the rendered page yet.
- Mixed levels in one line. A16NM Astra SPX and Gulfstream 100 (and the G150
  through its 1A copy): "14 CFR Part 25 … Amendments 25-1 through 25-54,
  plus Subpart B, Flight, Sections 25.21 through 25.255, and Subpart E,
  Powerplant, Sections 25.901 through 25.945, and 25.1011 through 25.1207,
  including Amendments 25-1 through 25-80, which have been applied to the
  changes …" has no references, so those models have no Part 25 headline;
  the 14 rows listed under it at 25-80 resolve. One entry can't hold Part 25
  at 25-54 and those ranges at 25-80. G150 25.981 "(\*\*)" ("GALP elected to
  comply with 25.981 at amendment 25-102 except for paragraph 25.981 (c)")
  has no references and is excluded from the 1B headline, so the G150's
  resolved basis has no 25.981 at all (what (c) is held at isn't stated).

**To close:** restage and promote the 25 lines fixed in tools, then fix the
remaining forms in order of models gained (date levels first), and report
what is left (BUILD-12).
