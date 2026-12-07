# FAA regulations (FAA-)

14 CFR Parts 23, 25, 26, 27, 29 and 36, from DRS and eCFR. Pipeline:
[tools/s00_docs/FAA_REGS.md](../tools/s00_docs/FAA_REGS.md). Overrides:
`tools/overrides/faa_regs.tsv`. [Index](../ISSUES.md)

## Undeclared or doubtful amendments

### FAA-1. 23-56 and 23-60 are undeclared and unexplained

**Importance:** low · **Scope:** 2 amendments (23-56, 23-60) · **Effort:** S

DRS has no document for either. A Federal Register full-text search found no
rule naming them, and eCFR and the DRS CSV don't list them. That is absence
of evidence, not proof they were never issued. A TCDS citing either as a
range endpoint is rejected by the build ("unknown revision"), which is
intended until a source turns up.

Not yet checked: a general web search, FAA's amendment-history tables, and FR
rules from 2002-03..2007-08 (23-56) and 2008-12..2011-08 (23-60) read by hand.

**To close:** find a source that declares or rules out each number.

### FAA-4. 25-118 is a DRS `Sec. 0.0` "inadvertently skipped" number

**Importance:** low · **Scope:** 1 amendment (25-118) · **Effort:** S

It is deliberately not declared. A TCDS citing "through 25-118" needs a human
decision (probably 25-117).

**To close:** decide how a TCDS range ending at 25-118 resolves, when one
appears.

### FAA-5. 27-41 and 29-48 have no DRS document

**Importance:** low · **Scope:** 2 amendments (27-41, 29-48) · **Effort:** S

Both are undeclared. Same question as FAA-1.

**To close:** as FAA-1.

### FAA-6. Part 36 numbering above 36-32 is unconfirmed

**Importance:** low · **Scope:** Part 36 gap list 36-33..36-54 · **Effort:** S

The manifest assumes contiguous numbering, so its Part 36 gap list runs
36-33..36-54 (36-32 is from 2022). None has a DRS document and they probably
never existed (the "36-54" of 2002 is a misprint of 36-24, see FAA-23).

**To close:** confirm from FAA's amendment history that 36-32 is the latest,
then stop listing the gap.

## Dates and citations

### FAA-3. Part 23 Appendix E at 23-2 has no confirmed date

**Importance:** low · **Scope:** 1 version (E23@23-2) · **Effort:** S

DRS gives 07/08/1965 for Appendix E at 23-2 (regs.csv agrees), while §23.25 of
the same amendment says 1965-08-01. Until an override with evidence exists,
E23@23-2 is `TEXT MISSING`.

- Searched: FR 1965-06-29, -06-30, -07-01 and -07-08 (govinfo scans, OCR);
  they hold no Part 23 rule other than Amdt 23-1 (30 FR 8261). The manifest
  has no FR cite for 23-2 (Docket 2029, issued 1965-06-24).
- Not yet searched: FR 1965-06-25/26 and 07-02..07.
- Lead: a search snippet of FAA's Part 23 certification-basis summary table
  (faa.gov `.../small_airplanes/certification_basis/part23_summary/`, 403 on
  direct fetch, unverified) lists 23-2 as effective 8/1/1965, "Limited Weight
  Credit for Airplanes Equipped with Standby Power", which fits Appendix E and
  §23.25. archives.federalregister.gov issue slices have a text layer but
  need exact page ranges (`issue_slice/1965/7/3/8516-8519.pdf` is a Part 25
  rule, not 23-2).

Related, lower priority: the `drs_date` overrides for 25-46 (§25.629), 25-60
(§25.855) and 29-3 (§29.1505) rest on majority evidence only (one DRS
document disagreeing with the amendment's others); why it differs is not
established.

**To close:** find the FR publication of 23-2 and add a `drs_date` override
with it as evidence; confirm the three majority-based overrides if they ever
matter.

### FAA-12. Amendment-level FR cites point at the rule's first page

**Importance:** low · **Scope:** every manifest-level FR cite · **Effort:** M

Where a section has no eCFR CITA cite, the cite comes from the amendment
manifest (`fr_cite_source=manifest_amendment`): the rule's first page, not
the section's own page.

**To close:** refine per section if needed.

### FAA-16. `faa_rules_published()` can miss FR documents

**Importance:** low · **Scope:** 1 version plus the lookup · **Effort:** S

The daily FAA listing missed FR doc 96-2082 (61 FR 5171, Amdt 23-50,
1996-02-09), although the FR API serves it by docket. Separately,
§23.573@23-48 text reflects the 2008 technical amendment (73 FR 19746), not
the 1996 wording.

**To close:** check the agency filter before relying on this lookup (see
PROC-3); decide whether §23.573@23-48 needs the original wording.

### FAA-20. Amendment-level cites for 25-148 and 25-151 are the corrections'

**Importance:** low · **Scope:** 2 amendment cites (25-148, 25-151) · **Effort:** S

The manifest gives 88 FR 2813 and 88 FR 44032 (the corrections); the rules are
87 FR 75704 and 88 FR 39152. Section-level CITA cites are right. Related to
FAA-12.

**To close:** check the `source_url`/`publication_cite` those versions carry
and fix the amendment cite.

## Missing or withheld versions

### FAA-10. `TEXT MISSING` that DRS cannot supply

**Importance:** low · **Scope:** 2 versions · **Effort:** S

- §G25.1@25-141: DRS's "Appendix G--Reserved" stub with no text; not in
  data/ (no version is emitted for it).
- Part 36 Appendix C@36-24 (no DRS text; the version is dropped by the
  deletion rule).

**To close:** recheck if another source turns up.

### FAA-15. Part 23 versions not emitted or `TEXT MISSING`

**Importance:** low · **Scope:** 3 versions · **Effort:** S

- B23.1/B23.11@23-42 are not emitted.
- §1567@23-13 (DRS has no 23-13 document) and §903@23-54 (`skip_human`) are
  `TEXT MISSING`.

**To close:** a source for each, or a recorded decision that they stay.

### FAA-18. `TEXT MISSING` in Parts 25, 27 and 29

**Importance:** medium · **Scope:** 12 versions · **Effort:** M

No DRS document and the date predates eCFR point-in-time data (the
`text_missing` rows of `incomplete_faa_{25,27,29}.tsv`):

- Part 25: §733@25-48, §1181@25-11, Appendix M25@25-125.
- Part 27: §87@27-0, 27-14, 27-21 (height-velocity envelope).
- Part 29: §967@29-26, §1019@29-10, §1093@29-3, §1303@29-12, §1521@29-3.
- Part 29 Appendix B29@29-39: the subsection set differs from DRS's listing
  (B29.8 exists only at 29-31).

The FR rule texts for these amendments are amendatory instructions, not
the section text, so each gap needs the section reconstructed from the
earlier text plus the FR instruction, or a printed CFR edition of the time.

**To close:** a source for each version (an override with evidence), or a
recorded decision that they stay `TEXT MISSING`.

### FAA-23. Part 36 gaps

**Importance:** low · **Scope:** 2 Part 36 versions, 1 decision, 1 layout · **Effort:** M

Appendices A and B @36-24/36-26 and J @36-25/36-30 now assemble from their
DRS subsection documents (fixed 2026-12-07: assembly compared only listing
entries under the first subsection's `Subpart/Appendix` label, and DRS
relabels an appendix's subsections when it is renamed, e.g. "… Measurement
and Evaluation …" from 36-24, "… 7,000 Pounds" from 36-25). Restaged, not
promoted. Left:

- §1583@36-18 and Appendix F @36-9 stay `TEXT MISSING`. Neither has a DRS
  document and both predate eCFR. §1583@36-18 is the 36-11 text with
  "§ 91.56" changed to "§ 91.815" (54 FR 34330). F36@36-9 has not been checked
  in the FR (43 FR 8754, 1978). Neither FR issue is in `input/cache/`. No
  override can fill a gap: `structure_version` skips `TEXT MISSING`, so
  `text.tsv` rows never apply to it. Filling one needs an FR text source in
  extract (or a reviewed "previous version plus amendatory change" action)
  and a fetch.
- A36@36-24 and 36-26 are staged flat (`flat-failed`: "section A36.9
  repeats"). DRS's A36.9 body opens with an image and its own heading
  "Section A36.9 Adjustment of airplane flight test results." after the
  assembler's `Sec. A36.9 (…)` line. Fix it in the assembler or with a
  reviewed row.
- Appendix C before 2002 is not in the dataset. DRS subsections
  C36.1..C36.9 (36-0..36-15) are extracted but never planned: eCFR has no
  Appendix C, so the manifest has no C36 rows (24 of the 26 `orphan` files).

**To close:** an FR text source for the two gaps, the A36.9 layout, and a
decision on whether pre-2002 Appendix C should be planned.

## Extraction

### FAA-11. Part 23 must be manifested with `--as-of 2017-08-29`

**Importance:** low · **Scope:** Part 23 manifest only · **Effort:** S

The default is the newest eCFR date, which is the post-rewrite Part 23. The
docs say so, but `manifest.py` defaults to `latest_date()` regardless.

**To close:** enforce the date for Part 23 in code.

### FAA-25. Tables that DRS has only as images are missing

**Importance:** medium · **Scope:** about 12 tables in Parts 23, 26, 36 · **Effort:** M

No image is cached under `input/`, so these tables have a caption or
introducer but no cells: J23@23-57 (both HIRF tables), A23.13 Table 2 (all
four versions), A36.3/A36.4 Tables A36-1 and A36-2 (still images at 36-31),
probably J36.109, and 14 CFR 26: §26.5 Table 1 at 26-0 to 26-3 (a table from
26-5), §26.35 Tables 1 and 2 at 26-2, 26-3 and 26-7. The FR prints these Part 26
tables as text (73 FR 42444, 74 FR 31618), and eCFR has §26.35's from 2017.

**To close:** fetch the images, transcribe each table as a `text.tsv`
`replace_text` row in the flat table form (docs/DATA_FORMAT.md §Tables), with
the image as evidence.

### FAA-26. Old DRS tables mark no header row

**Importance:** low · **Scope:** all old DRS tables without a header row · **Effort:** S

rgl-era DRS tables have no `<th>` (25.1393@25-0 "Angle above or below the
horizontal plane: | Intensity"), so their first row is a data row; the
eCFR-rendered versions of the same tables have a header. A DRS-to-eCFR
version pair then differs in markup as well as words.

**To close:** decide whether a first row of all-text cells over numeric rows
may be marked a header, or leave it.

### FAA-35. Figure images that can't be fetched or placed

**Importance:** low · **Scope:** 3 figures, 2 unplaced images · **Effort:** S

FAA figures are DRS/eCFR images fetched from the Internet Archive
(tools/s00_docs/FAA_REGS.md §Figures). Left, listed in
`incomplete_faa_{part}.tsv`:

- `figure_not_fetched` (no snapshot): §25.831@25-89 (`0.D68`) and §26.35@26-7
  (`0.D58`, `0.33FC`). Two more missing images, eCFR graphics of a 2024 rule
  (`er27au24.002/.003.gif`), belong to no emitted version
  (`tools/out/reports/fetch_figures_faa.tsv`).
- `figure_in_table`: an image inside a table cell is dropped so the table
  keeps its structure (none in the current tree).

**To close:** another copy of each image (FR `img.federalregister.gov`
links where the DRS page has one), fetched into the cache by URL.

### FAA-33. Plain-text (dash-ruled) DRS tables are flattened into prose

**Importance:** medium · **Scope:** 7 DRS documents · **Effort:** M

Some rgl-era DRS records give a table as preformatted text, not `<table>`: a
centred caption, rows of dashes and one line per row. Extract only knows
HTML tables, so caption, rules and cells run onto the paragraph before them.
For example, §26.39(a)@26-2 ends "… after September 20, 2010. Table 1
------ Model--Boeing ------ 747 Series 737 Series …". Seven DRS documents
have such tables (2026-11-14 survey, a run of 30+ dashes before `<br>`):
26.39 at 26-2 and 26-3, 23.397 "Control system loads", and four records for
25.1391/25.1401 (light intensity tables).

**To close:** parse the dash-ruled block into the flat table form in
`drs_text.py` (columns may be space-aligned, so check each table), or write
`text.tsv` `replace_text` rows with the DRS record as evidence.

### FAA-27. 25.725 and 25.727 re-extract as `deleted`

**Importance:** low · **Scope:** 2 sections · **Effort:** S

A `--redo --offline` re-extract (2026-11-07) stages both as `deleted: true`
(titles "Limit drop tests." / "Reserve energy absorption drop tests.") where
`data/` has a `Reserved.` text version. The change comes from the stub rules
(`is_removed_doc`), not from tables.

**To close:** review which is right and promote separately.

### FAA-29. Part 23 from 23-64: loose ends after promotion

**Importance:** low · **Scope:** loose ends after promotion · **Effort:** M

The rewrite (§23.2005 onward) is its own document `23-amdt64` (23-64, 23-65,
69 sections; not read against the source beyond a whole-tree word check
against eCFR). Decided 2026-11-14: the two stay separate documents and the
tools pick one by level (tools/s00_docs/FAA_REGS.md §Part 23 from Amendment
23-64; docs/DATA_FORMAT.md). No contract change. The TCDS interpreter, the
TCDS citation parser and the FAA deviation emitter route citations, and the
upstream check watches eCFR Part 23 as `23-amdt64`. A prototype build of
`data/` with the new refs (35 entries, 13 aircraft files) passed with 130 more
resolved rows.

Promoted: the 13 aircraft files and two deviation records on 2026-11-15, the
`23-amdt64` document on 2026-12-06. Still open (several of those aircraft
are now unpublished, TCDS-21):

- `tools/s99_tests/compare_stages.py` stages no `23-amdt64`, so it shows these
  lines as `doc_not_in_dataset`, not resolved. Add the series to its FAA
  stages.
- A citation of 23.1457, 23.1459, 23.1529 or A23 with no amendment level
  (deviation regulation fields, ELOS lines) names the old `23`. A post-2017
  record may mean the rewrite. The record's date could decide.
- An entry with a document-wide ref to `23` and a scoped ref to one of those
  four in `23-amdt64` would hold both provisions. No TCDS line does that
  today. If one appears, the interpreter should add an exclude ref on `23`.

### FAA-30. Symbols that DRS has only as images: the rest after the symbol table

**Importance:** medium · **Scope:** 295 images (74 glyphs held) plus 4 not archived · **Effort:** M

DRS prints many symbols as small GIFs, so the text had gaps ("a power-off
glide at 1.4 ;"). Done 2026-12-07, staged, not promoted: the 1,523 small
DRS images were fetched from the Internet Archive (`fetch_figures.py
--symbols`; DRS itself has no copy), grouped into 434 glyphs by decoded
pixels, read by Sonnet readers and cross-checked by script against the same
words in other versions and eCFR. 241 glyphs (1,222 images) are rows in
`tools/overrides/faa_symbols.tsv`, which extract writes as text
(tools/s00_docs/FAA_REGS.md §Symbols). FAA Parts 23, 25, 26, 27, 29 and 36
were re-extracted offline and re-emitted: 335 staged versions change, each
only by the symbols (same lines and labels; one restored space, 23.1325@23-50
"1.8 V_{S1} with"). `data/` plus the staged FAA tree builds; the
`dropped-symbol` scan check falls from 382 FAA hits to 50, with no new hits
of any other check.

Left (`tools/out/reports/faa_symbols_held.tsv` lists each glyph with its
reading and note; `faa_symbols_occurrences.tsv` maps glyph to image URL and
section):

- **Formula images**: read and written as rows on 2026-12-07 under TEXT-11
  (82 `$$` rows in `text.tsv`, 53 in `faa_symbols.tsv`; not re-staged).
  Still held there: 61 unsure readings, 32 too complex (integrals, braces),
  a few not located. 23.341 (GitHub #24) has its n formula at 23-0/-7/-42/
  -48; 23-34's n, K_g at 23-7/-42, μ_g at 23-34/-42 and 23-0's K for
  W/S>16 are among the unsure.
- **Unsure readings with no confirming text, 64 images** (21 sections; most
  25.533, 25.1325, A23.3, A23.9, 23.1047, J36.205, 25.725): blurry
  subscripts, `(delta)` spelled out, σ versus Ω. A second reading or the FR
  text decides each. B27.9(c) (G0215, the image shows `V_{Si}`) was
  settled as `V_{YI}` from B27.2(a), 27-46 and eCFR (F-20261207-04).
- **Broken glyphs, 9 images** (23.562, 23.735, 25.175, A36.9, 25.341): the
  image doesn't show a symbol; only FR or eCFR text of the same amendment can
  supply one.
- **Not archived, 4 images** (fetch_symbols_faa.tsv `missing`).
- Lower case in subscripts that no reference text confirms was left as the
  image shows (`V_{le}`, G0159); FAA style is upper case.

**To close:** re-stage and promote FAA, then answer GitHub #24 once
23.341's formulas are in (TEXT-11); settle the unsure and broken glyphs with a
second reading against FR text, as rows in `faa_symbols.tsv`.

## Groupings

### FAA-36. H36.113 at 36-25/30 keeps the paragraph its amendment replaced

**Importance:** low · **Scope:** 2 versions (H36.113 at 36-25, 36-30) · **Effort:** S

The DRS copy of H36.113 at Amdt 36-25 (D6760A267C7B4A6D86256EC40068ECD7)
prints the new `[(iii) The temperature and relative humidity measured at 33
feet (10 meters) above the ground …]` in change brackets and then the old,
unbracketed `(iii) The temperature and relative humidity measured at aircraft
altitude …`. DRS 36-31 and eCFR carry only the 33-foot `(iii)`. 36-30 reuses
the 36-25 text. A `no_break` row (TEXT-19, 2026-12-06) keeps the second
`(iii)` in the first one's line, faithful to DRS.

**To close:** check the Federal Register (69 FR 31234) and, if it confirms
that the second `(iii)` was replaced, a `replace_text` row removing it at
36-25 and 36-30 in place of the `no_break` rows.

### FAA-31. FAA `grouping_at_time` is the present-day DRS label

**Importance:** low · **Scope:** every FAA section (needs a source) · **Effort:** L

DRS stamps today's `Subpart/Appendix` label on every historical version of a
section, so FAA `grouping_at_time` is present-day, not "the subpart at this
revision" (DATA_FORMAT says so). Evidence: DRS
`F4567343824D03458525668E00557A3A`, §36.201 at Initial (1969), status
Historical, is labelled `Subpart C [Reserved]`, yet its text is an active
noise-limits rule; every FAA section carries one label across all its
amendments (3,604 extracted documents checked, 2026-11-12). The app's view of
Part 36 at 36-0 therefore shows §36.201 under `Subpart C — Reserved`. eCFR
point-in-time starts in 2017, and no cached Federal Register text covers
Part 36.

**To close:** a source for FAA historical subpart names (FR rule texts),
then override rows per rename, if ever wanted.

### FAA-32. Part 36 reserved-subpart placeholders and §36.1100

**Importance:** low · **Scope:** 7 placeholder documents plus 36.1100 · **Effort:** S

36.400, .900, .1000, .1100, .1200, .1300 and .1400 are DRS "Subpart X is
reserved." documents (Initial, 1969) in force in `data/`; eCFR has no such
sections. Each is its own one-item `Subpart X — Reserved` group. §36.1100
(`Subpart K [Reserved]`, DRS status Current) contradicts Subpart K
Tiltrotors (36-29, §36.1101/§36.1103), so the app shows "Subpart K —
Tiltrotors / Reserved". DRS also labels §36.600@36-14 ("§ 36.699
[Reserved]", the 36.6xx Subpart G range) as Subpart C; emit would report it
`subpart_mismatch` if it were emitted (it fails `empty_text`). Related to
GitHub #19.

**To close:** read 36-29's FR text for what happened to §36.1100 (a
`deleted` version at 36-29 if it was replaced), and decide whether the
placeholders are provisions at all.

### FAA-34. Part 23 cross-reference rows whose title names 23.2615

**Importance:** low · **Scope:** 4 relation rows · **Effort:** S

The FAA's former-to-new table (81 FR 96684–96685, `data/relations/faa/part23-amdt64.json`)
prints the new title "Flight, navigation, and powerplant instruments" (23.2615)
beside 23.2610 (instrument markings) for 23.1307, 23.1321 and 23.1337(b), and
beside 23.2605 for 23.1322. Both readings fit the former sections, so the
printed numbers stand (tools/s00_docs/FAA_XREF.md §Review). Read by script
only; no one has read these sections against each other.

**To close:** read the four former sections against 23.2605, 23.2610 and
23.2615 and either keep the printed numbers or add `new` rows to
`tools/overrides/faa_xref.tsv` with that reading as evidence.
