# EASA TCDS (ETCDS-)

623 TCDS downloaded 2026-11-02 (650 files in `input/TCDS/EASA/`). The parser
(`s02_emit/easa/tcds/parse.py`) covers CS-23/25 aeroplanes and CS-27/29
rotorcraft. Pipeline:
[tools/s00_docs/EASA_TCDS.md](../tools/s00_docs/EASA_TCDS.md). Handover:
[2026-11-03-easa-tcds-handover.md](../tools/s00_docs/reviews/2026-11-03-easa-tcds-handover.md).
Coverage: `uv run python -m tools.s02_emit.easa.tcds.coverage > /dev/null`.
Widening the scope further (noise TCDS) is ROADMAP-9. [Index](../ISSUES.md)

## Pending runs

### ETCDS-15. EASA TCDS citing FAR Part 36 that still don't resolve

**Importance:** low · **Scope:** about 10 TCDS · **Effort:** M

Part 36 lines in the Environmental Protection field are now read, as are soft
hyphens, dotted dates and `App. G`. On the 2026-11-08 `data/`, these remain:

- No amendment to pick: A.026, A.056 (`14 CFR Part 36`), A.057, A.586
  (`FAR 36 Appendix F`), IM.A.352.
- A line that also cites Part 34 or 26, not in the dataset, so the whole line
  stays unresolved: A.187, A.089, IM.A.196.
- A.059: Part 36 followed by a CS 23.1529 sentence with no amendment.
- IM.A.162: "Aviation Regulations, Part 36, para 3". IM.A.352: serial-scoped
  lines naming Stage 4 "as amended by Amendment 36-1 through …" with no anchor.

**To close:** split composite lines so each citation stands alone (ETCDS-9
shape), and leave lines with no amendment unresolved.

### ETCDS-27. EASA aircraft unpublished for a confirmed blocker

**Importance:** high · **Scope:** 28 EASA TCDS, about 46 models · **Effort:** L

Part of the 150 files unpublished on 2026-12-05 (`tools/overrides/aircraft_holds.tsv`
has the model list; FAA side: TCDS-21). A reader found one of these against
the local TCDS PDF (high confidence unless noted):

- **Special conditions, ESFs, ELOS or deviations merged into run-on lines
  with their identifiers lost.** Falcon 6X (A.580 pp. 6-7: 17 SC titles in one
  line, deviations typed `other`); DA 50 C (A.639 p. 5: eight SCs in one
  line; CS-23 Amdt 4, CS-ACNS and the anti-icing-only Amdt 5 list merged, so
  23.2005/2010 read as unconditional); Cessna 525/525A/525B (IM.A.078: the
  Additions table lost its section numbers, the SC and ELOS tables collapsed,
  a 2342-character runaway on 525A, the 525-0600..0701 serial range run onto
  the previous basis); Be-200ES-E (IM.A.114: Russian Aviation Regulations
  Part 25 read as FAA Part 25 to 25-4, a runaway swallowing about 30 SCs of
  3.1.3.2, ECR numbers detached from titles); HA-420 (IM.A.352: the whole
  "EASA Airworthiness Requirements" section missing, SCs and ESFs merged);
  767-300F (IM.A.035 p. 35: the SC table split off by one row); Z-526 AFS
  (A.353: ELOS garbled, a stray `Findings:` label, one typed `exemption`);
  PZL M28-05 (A.058: S/N-block qualifiers lost or cut); C-295 (A.186: runaway
  lines of 6k, 10k and 12.5k characters, #42 read as all of CS-25 Amdt 17,
  FW-only SCs with the wrong applicability: ETCDS-16, ETCDS-20); L-420
  (A.026: `L16/I, Part II, Chapter 10` dropped); Z-143 LSi (A.028: the
  `FAR PART 36, App. G (Amdt. 36-20)` printed beside the item 10 label
  dropped).
- **Basis cut off.** 747-8 and 747-8F (IM.A.196: the reversion table 4.1
  stops after the first page, so the rest of 4.1 and 4.2-4.7 are missing);
  EMB-550 (IM.A.526: stops after SC F-15; Dev D-11/D-20, all ESFs and CS 34 /
  CS 36 missing).
- **Basis deferred to notes that are not read.** Z-242-L (A.027 Note 5);
  Cirrus SR20/SR22/SR22T (IM.A.007: Notes 4, 6 and 9, medium for 6 and 9);
  PA-46 family (IM.A.077: notes 6, 7, 9-15; whole-CS-23 references that
  ignore note 6; the SC a)/b) merge attaching CRI-F01 to the basic aeroplane);
  Avanti II (A.059: "As per para A.II.4 / .5 / .9", and #1 merges three items
  without the Mod headings that limit them).
- **Applicability lost or inverted.** PC-12/47E (A.089: the MSN 1720/2001 scope
  of 3.B.1-3.B.2 lost; 3.B.3-3.B.6 labelled "not applicable for MSN1720 and
  subsequent", the opposite of the source); Grob G 115E (A.364 H.II: the
  fatigue SC became the applicability of the HIRF SC).

Related: ETCDS-9, ETCDS-20, ETCDS-23, TCDS-7 (the 525 family).

**To close:** per cause, a parser rule (table rows as tables, sub-bullet
boundaries, note-deferred bases) or reviewed `tcds_entries.tsv` rows;
re-stage, read against the PDF, delete the model's hold row.

### ETCDS-28. Categories: a model that prints two publishes one, and the set has no aerobatic

**Importance:** high · **Scope:** about 30 models; contract decision · **Effort:** M

Where a TCDS prints "Normal / Utility" or "Utility / Acrobatic" the data
keeps one. The TCDS review counted it a blocker (TCDS-22), so these are out:
Grob G 115, G 115A-E (A.364, 7 files), G 120TP-A (A.565, "Aerobatic"), F260F
(A.586), DA 40 and DA 40 F (IM.A.022), and 15 more that miss a category only:
PZL M18/M18A/M18B and the Zlin Z 42, 142, 242, 143, 43, 526 and 726 families
(A.027, A.028, A.056, A.353). The category enum has no aerobatic, so
`g-120tp-a` ("Utility and Aerobatic") and similar cannot be written even
when read. Earlier audits also saw `z-43`, `siat-223-a1` (Normal and
Utility) and `g-120tp-a` with a category dropped (2026-11-12, 2026-11-13).

**To decide:** add an acrobatic value to the category enum (a contract change:
schema, DDL, docs, app) or map it to utility with the printed words in a
note. **To close:** then read the full category list in the parser, re-stage,
and republish the models.

### ETCDS-29. 91 models resolve to no provisions

**Importance:** medium · **Scope:** 91 models in 48 TCDS · **Effort:** L

The 2026-12-05 build of `data/` gave 91 models in 48 TCDS whose basis lines
produced no provision (unpublished, reason "resolves to no provisions" in
`aircraft_holds.tsv`). Largest groups: CEAPR (10), Piper (9), Leonardo and
SIAI-Marchetti (8), CASA C-212/CN-235 (7), Zlin (7), Dornier 228 (5), Textron
(6), Boeing (4), Aviat (4), Saab (3). Most cite JAR, BCAR, CAR 3 or an
amendment form the interpreter doesn't read (TCDS-13, ETCDS-26), or a basis
deferred to another section (ETCDS-6). Not read.

**To close:** take them by cause with a whole-corpus count first; a model
returns when at least its main basis line resolves. BUILD-12 covers the
coverage measure.

## Sources

### ETCDS-30. A109E cites FAR 27.401 at Amendment 27, which removed it

**Importance:** low · **Scope:** 1 TCDS line (EASA.R.005 Issue 26 p.26, A109E) · **Effort:** S

The line reads `27.401 Amdt. 27`. Federal Register 55 FR 38964-38966 (21 Sept
1990, effective 22 Oct 1990) removed §§27.401, 27.403 and 27.413; the FAA's
records label that rule Amendment 27-27. The build refused the reference
(F-20261209-01), so `tools/overrides/tcds_entries.tsv` now gives that line no
reference for 401 and says why. `raw_reference` is unchanged. Open:

- The same text `27.401 Amdt. 27` is on p.38 of the same PDF (another model's
  basis). It never failed the build; find out why (other model, held, or
  resolved differently) and treat it alike.
- Nothing in the pipeline looks for other TCDS that cite a section at an
  amendment that already removed it. Only a pinned reference fails loudly; one
  absorbed into a wider line passes silently. Count them across the corpus.
- What the authors meant (another paragraph, an earlier amendment) is
  unknown. Not decidable from the sources we hold.
- The 1990 issue (208 MB, govinfo `FR-1990-09-21.pdf`) was downloaded to the
  session scratchpad only. The override's evidence cites it, so it needs
  saving as a source copy in `input/` (and the backup in ETCDS-1 / PROC-10
  covers it).

**To close:** the p.38 line and the corpus count done, the FR issue kept in
`input/`.

### ETCDS-1. Only the current issue exists, locally and upstream

**Importance:** high · **Scope:** all 650 TCDS files (irreplaceable) · **Effort:** S

EASA replaces files in place, so `input/TCDS/EASA/` is irreplaceable.

**To close:** back it up (see PROC-10) and re-run the downloader
periodically to build up history.

### ETCDS-2. 29 TCDS have no downloadable file

**Importance:** low · **Scope:** 29 TCDS · **Effort:** S

Mostly withdrawn or transferred (catalogue `role=none`):

- Scheibe gliders (A.100–A.107, A.577, A.578)
- CEAPR DR series (A.510, A.551, A.552)
- BAC 1-11 and Slingsby T67
- SZD/IS gliders (A.441, A.446, A.452, A.454)
- Gulfstream IM.A.002/IM.A.016
- Hughes 369HS, EH 101-300, Viper, FLAIR-2, Schroeder, Lindstrand HS-110
- A.022/A.629 ("Transferred to outside EU")

**To close:** only if one is needed, from another source.

### ETCDS-3. 4 scanned PDFs were OCR'd

**Importance:** low · **Scope:** 4 OCR PDFs · **Effort:** S

A.200, IM.A.343, IM.E.077, P.016. Header and ID text is unreliable
(`[M.E.077`, `O1`, `Lid.`), and IM.A.343 says "Page 1 of 7" but has 8 pages.

**To close:** a parser of these must check OCR'd codes and numbers against the
PDF.

### ETCDS-4. `EASA.BA.025_Issue3.pdf` is not a TCDS

**Importance:** low · **Scope:** 1 file · **Effort:** S

It is a revocation notice that the catalogue labels `main`.

**To close:** skip it in the parser (or relabel it in the catalogue).

## Parser gaps

### ETCDS-6. Shared basis sections are not attached to models

**Importance:** medium · **Scope:** 4 TCDS (incl. TBM 700) · **Effort:** M

A section titled "General (All Models)" / "Data pertinent …" that holds a
certification basis (IM.A.071, IM.A.080, IM.A.188; reported as a warning) is
skipped, so its models get only their own section's entries, or none.
EASA.A.010 (TBM 700): Section A "GENERAL (ALL TBM700)" holds the basis and
Section B lists TBM700 A … N in one section, so nothing is staged and FAA
A60EU stays FAA-only.

**To close:** a rule for inheriting a shared basis and for which models it
covers.

### ETCDS-7. Series sections are not split into models

**Importance:** medium · **Scope:** 42 TCDS · **Effort:** L

42 TCDS, e.g. A.004 A330, A.015, A.064, IM.A.196 747-400, IM.A.229 EMB-110
"(ALL VARIANTS)". Reported "several models in one section"; nothing staged.

**To close:** read the model list (1.2 Models/Variants, the cover's "For
Models") and a rule for per-model scoped lines.

### ETCDS-8. 12 in-scope models refused as implausible designations

**Importance:** low · **Scope:** 12 models · **Effort:** M

A.004 `Passenger Models:`; A.182 `BAe 146 Model` / `AVRO 146-RJ Model`;
IM.A.001 `EMBRAER ERJ 170-100 VARIANT` / `-200 VARIANT`; IM.A.003 `(-200
VARIANT)`, `(- 300ER VARIANT)`, `(- 200LR VARIANT)`, `(F Freighter VARIANT)`;
IM.A.035 `767-300BCF (Major Design Change)`; IM.A.171 `EA500 DESIGNATION`;
IM.A.643 `CL-215-6B11 (CL-215T Variant) (Restricted Category)`. Each is a
layout the designation reader doesn't know (variant tables, "MODEL X
DESIGNATION" titles).

**To close:** fix per layout; the guard stays.

### ETCDS-9. Table-shaped basis fields split badly

**Importance:** medium · **Scope:** SC/ESF tables (A.096 and others) · **Effort:** L

3-column SC / ESF tables (Dornier A.096) come out as one entry per wrapped
row, and cross-field tables ("as per D.II.2 as amended by:") become separate
entries, like the FAA "additions" in TCDS-1.

**To close:** parse these tables as tables.

### ETCDS-10. PC-12 paragraph letters are unread

**Importance:** low · **Scope:** A.089 rows · **Effort:** S

EASA.A.089 rows such as `23.305 a (23-45)` (a letter without parentheses)
resolve without the paragraph or come out `partial`.

**To close:** accept the bare-letter form in the interpreter.

### ETCDS-11. Environmental sub-labels fold into the field label

**Importance:** low · **Scope:** all environmental lines (cosmetic) · **Effort:** S

"Environmental Protection … Noise: …": the `other` entry starts with the
sub-label. Cosmetic, but `raw_reference` should start at the value.

**To close:** split the sub-label off.

### ETCDS-13. "basis cites no CS/JAR/FAR 23 or 25" misses indirect bases

**Importance:** low · **Scope:** 76 TCDS · **Effort:** M

76 TCDS, many correctly (sailplanes, CS-22). Some are aeroplanes whose basis
points elsewhere ("same as …", L-410). (A330-941 in A.004 was a running
header the parser missed; since 2026-11-14 its basis is read and the
headline guard refuses it, ETCDS-16.)

**To close:** distinguish the two before trusting the out-of-scope count.

### ETCDS-21. Rotorcraft variant sections repeat the model designation

**Importance:** medium · **Scope:** 30 rotorcraft sections · **Effort:** M

Since rotorcraft came into scope (2026-11-14), 30 rotorcraft sections are
refused as "duplicate designation; merge by hand". Most are the EASA.R.009
EC135 layout: one section per variant, with `1.2 Model EC135 P1` and
`1.3 Variant EC135 P1(CDS)`. `model_info` takes the Model field first, so
the CDS and CPDS sections of one model clash. Also EASA.R.010 (BK117 C-2,
D-2), R.011 (BO105 C), R.114 (AB412), IM.R.106 (412EP), IM.R.121 (R44),
IM.R.131 (269D), IM.R.512 (206B).

**To close:** decide whether a variant section is its own model (the
Variant field as the designation) or one model with several bases, then fix
`model_info` and re-run coverage.

### ETCDS-22. Rotorcraft with CAR 6 / CAR 7 bases are out of scope

**Importance:** low · **Scope:** about 10 rotorcraft models · **Effort:** S

Rotorcraft whose basis cites only CAR 6 (or CAR 7) are refused as "basis
cites no CS/JAR/FAR 27 or 29": EASA.IM.R.122 (Enstrom 280/F-28 series),
IM.R.131 (Schweizer 269A–C-1), IM.R.512 (Bell 206A, 206L, 206L-1, 206L-3,
407). Correct while CAR 6 / 7 aren't in the dataset; the same as CAR 3
aeroplanes. Check IM.R.512 206L / 407 against the PDF: field 2 there also
prints "FAR Part 27, dated 2 October 1964", so some may be scoped wrongly.

**To close:** read IM.R.512 per model, and revisit once a CAR 6 / 7 source is
ingested.

### ETCDS-20. A scope heading applies to the rest of its field

**Importance:** medium · **Scope:** long nested bases (C-295 and others) · **Effort:** M

A citation-free line ending in ':' is the `applicability` of every item
after it in the field, until the next scope. In long nested bases it
overreaches: in the C-295 (EASA.A.186) "• For HIRF:" is the applicability of
"- For Powerplant − FAR 25.901 …" and "9.11 For modification DC10973-E …",
and "• Plus for Safety" of "9.13 For modification …". Found while fixing
F-20261112-10 (page footers), which split these items apart.

**To close:** end a scope at a sibling or shallower heading (`- `, `9.N`),
by indent or label depth.

### ETCDS-19. `_tcds.json` State of Design often holds the wrong field

**Importance:** low · **Scope:** 137 TCDS, about 30 wrong · **Effort:** S

`state_of_design` in the EASA fragments' `_tcds.json` (2026-11-12 parse) is
set on 137 of 594 TCDS. On about 30 it holds a neighbouring label or value,
not an authority: "Certification Application Date" (16, e.g. EASA.IM.A.228,
whose A.I.3 is the CAA of Israel), "Certification Basis", "Type
Certification", "5", "9", "Type Certificate MS 880 B: 26-October-1961". The
rest name the authority in many forms ("FAA", "Federal Aviation
Administration (US)", "Transport Canada Civil Aviation (TCCA)"). Nothing
applies it: it's evidence for link candidates only, and `_suggest_primary`
reads `validation`, not this.

**To close:** read the value of the State-of-Design field (A.I.3 "Certifying
Authority" on IM TCDS), not the next label; normalise to a country, then
check the 137 again.

### ETCDS-17. A category printed outside the model section is not read

**Importance:** low · **Scope:** 8 TCDS (rows exist) · **Effort:** S

The parser reads a model's category from its own section. Eight TCDS print it
elsewhere, in a general section ("2. Airworthiness Category: Large Aeroplanes":
A.096, A.192, A.407, IM.A.009, IM.A.162, IM.A.196, IM.A.211, IM.A.595) or in
prose (A.187 "certificated in Airworthiness Category Large Airplane under FAR
25", A.580 "large aeroplane category"). Rows in
`tools/overrides/tcds_categories.tsv` cover them since 2026-11-12, quoting the
text.

**To close:** read the general section's category field. The rows for those
TCDS then become stale (fatal) and are deleted in the same change.

### ETCDS-23. Leftovers of the two-column layout fix

**Importance:** medium · **Scope:** 5 held files and about 10 leftovers · **Effort:** M

The 2026-11-15 fix (word-box column gaps, label-column sub-items, hanging
indents; F-20261114g-01..06) leaves these, found by the whole-tree checks
(`scan_data` `basis-*`, audit-data `checks.py`) on the staged tree:

- EASA.R.146 AS 355 N (two columns) and NP (one column; its sub-items are
  read since F-20261201) print 2.1 as several paragraphs that stay one line:
  "FAR 27 Amdt. 20 included such as modified by CTC 27." / "Plus the
  following paragraphs of [FAR 27] Amdt. 21: 27.21, …" / (N) "Performance of
  AS 355 N Supplement 11-2 …" / (NP) "Plus … Amdt. 23: §923" and the FAR 29
  "Equivalence Category A" list. The line has `references: []` (`runaway-line`
  on NP, 1525 characters). No clean rule splits a sentence end in a
  code-led list (one tried on 2026-12-01 split run-on rows across the corpus).
- EASA.R.105 EC 155 B / B1 exemption "- JAR 631 Bird Strike …" (the TCDS
  drops the `29.`) has neither a citation nor a gap: tokens must look like
  sections, and a gap reason for a malformed number would be a contract
  change (schema enum and DDL CHECK). Citation overrides only `withhold` or
  `allow`.
- EASA.R.516 H160-B prints a bullet glyph over some codes; pdftotext gives
  it as a leading `-` ("-SC F-01 - …", "-ESF D-15 - …"), kept verbatim in
  `raw_reference`.
- An ESF note row ("- Note: this Equivalent Safety Finding is not applicable
  for aircraft modified with Major Change E- 8194 …", EASA.R.010 BK117 D-3)
  is now its own `elos` line instead of being glued to the next ESF; it is
  a caveat on the line after it, not an ESF.
- Not checked by script: AS 350 B2's HIRF / lightning SC (F-01, F-02)
  applies only with the VEMD major modification, printed in the value text,
  so `applicability` stays null; AS 350 B3 ELOS "Powerplant Instrument
  Markings (G-01 (X1)) for a/c incorporating MOD OP-4305 …" keeps its scope
  inside `raw_reference` (F-20261114g-06).

- Five Airbus Helicopters files wait in staged (not promoted, 2026-12-02):
  AS 355 F1, F2, N, NP and EC 130 T2. F1's line #2 interleaves the two
  columns (`Floatation System (EFS) (removable parts P/N` inside
  `raw_reference`, cut out of `applicability`); F2 splits 2.1 at the
  semicolon; N and NP are the runaways above; they all hold the unreferenced
  FAR 29 `29-45 through 29-79` and FAR 27 Amdt lists (ETCDS-26).
- Read before the 2026-12-02 re-stage and not re-checked since: EC 225 LP #2
  merges `(F-09), see Note 7` with the MOD 07-53048 / Note 8 paragraph; EC 130
  B4 #6 appends the footnote `(*) : see Note 2` to the E-01 exemption; EC 155 B
  #7-#13 store the sub-headings `Reversions to FAR 29` and `Exemption from JAR
  29 first issue` as `applicability`; AS 350 B3 #10-#15 carry the right
  column's `as above (3.2) and:` in `applicability`; wrapped identifiers
  `99A05290- 00`, `(G- 02)`, `E- 8194` (check `[A-Z]- \d{2,}` in
  `raw_reference`).
- Small, from the 2026-12-02 promotion: BO 105 LS A-3 / LSA-1
  `raw_reference` starts with the source's `- ` bullet where data/ had none
  (inconsistent with other EASA files); the `n/a` of 8.2 Emission and the
  6.1/6.2 heading text were dropped when `See TCDSN … n/a` was split (BO 105
  A/D, BK117 D-3/D-3m, EC 635); `Note: not applicable with Major Change
  E-8194` is a line of its own with no `applicability` (BK117 D-3/D-3m,
  AS 350 B3, EC 130 B4), and AS 350 B3 ELOS #16 keeps its MOD condition in
  `raw_reference`.

**To close:** split AS 355 N / NP 2.1 into its paragraphs (an entry row
per model, or a rule that holds over the corpus); decide on a gap reason
for unreadable section numbers; type ESF note rows as notes on the next
line.

### ETCDS-24. AS 350 B3 CS 27.561(c) is withheld until the CS-27 text is fixed

**Importance:** low · **Scope:** 1 model (AS 350 B3) · **Effort:** S

EASA.R.008 AS 350 B3 2.3 "as above (2.2) with requirement CS 27.561 (c)
Amdt. 3, …" reads as cs-27 561 (c) at CS27-3, but `cs-27/561.json` holds one
version (CS27-0) whose (c) is glued to the end of (b)(3)(v), so the build
fails on the paragraph. An entry row in `tools/overrides/tcds_entries.tsv`
gives `references: []` and a note (2026-12-01).

**To close:** fix the CS-27 text (EASA-27), then drop both rows and
re-stage.

### ETCDS-26. Regulation lines that state an amendment and still have no references

**Importance:** medium · **Scope:** about 35 lines in about 25 TCDS · **Effort:** L

Left after F-20261201 (stated amendments on rotorcraft and the corpus-wide
rules, 2026-12-01). Each is unread on purpose or for want of a clean rule;
none has a wrong reference.

- No document on the line: EC 175 B "- Appendix E Amdt.4 limited to
  HELIONIX step 3.2 …" (EASA.R.150; the CS 29 is only the field's first
  line).
- Section numbers without their part: EC 130 T2 2.2 "§305, §307, §351 …"
  under "CS 27 Amdt. 3 … as replacement of the same numbered paragraphs of
  JAR 27" (EASA.R.008).
- Table rows under a level printed above them, one entry each: R66 "CS-27
  Amdt. 8, dated 14 June 2021: CS 27.1; …" and the 13 rows after it
  (EASA.IM.R.507); "CS 27.571." under the same header on R22 Beta / R44 II
  (EASA.IM.R.120 / R.121); A109E skid-gear rows "FAR 27.67 Amdt. 23; …" with
  a "dated 24/08/99" item (EASA.R.005).
- Mixed or wrapped lists: A109E "FAR 27 with Amdt. 1 to 8 included, FAR 29
  Paragraph 29.903 (b) “…”, FAR 27.25 Amdt. 11; …", A109K2 "FAR 29.903 (b),
  (c), (e) Amdt. 31, … JAR 29.1027 (a) Base Amdt., …" (JAR 29 isn't in the
  dataset), Enstrom 480B "FAR 27.1185, 27.1137 as amended by 27-37" and "CS-27
  Appendix A27.4 of CS 27 Amdt. 3" (EASA.IM.R.122), A109S "CS-27 Amdt. 3 …
  for the new or changed parts".
- A scope the parser can't separate from the citation, so the references are
  withheld: AW119MKII "For Pilot and Copilot Crashworthy Seats installation
  kit … the following paragraphs of the CS-27 Amdt. 6 … apply: CS 27.561; …"
  (EASA.R.005), C-212-EE "For model C-212-EE: For FMS, IEDS and EFIS, FAR Part
  25 … 25-87" (EASA.A.187), PA-46-500TP "For PA-46-500TP aeroplanes equipped
  with the factory installed G1000 NXI … is CS-23 amdt.3" (EASA.IM.A.077; it
  used to read as all of CS-23 at Amdt. 3 for every aircraft), Gulfstream
  G280 "• For pitot tube modification (G25-10089) CS 25 Amendment 26 for
  25.1324" (EASA.IM.A.348).
- A level for some installations only: AW169 "CS-29 Amdt. 6 … for the
  following installations and affected areas only: - Kit …" (EASA.R.509).
- A line with a second scope in the middle: A109E "For Emergency floats …"
  line before the split, R22 Beta "§ 27.1559 … For the symmetrical
  horizontal stabilizer installation: …" (now split), A109E "27.1555 Amdt. 21;
  … For “Equivalent Category A” operations … JAR 29.45 …".
- A table split over entries: Bell 430 "Except for the following paragraphs
  at Amdt. 29-9:" (EASA.IM.R.114); the list also holds 29.1309 at 29-9 and,
  in the next block, at 29-24.
- A bare amendment number before sections beside a left-column scope the
  parser drops: PZL M28-05 "FAR 23, Amendment 48: 23.572, …" next to "for
  airplanes S/N AJE00301 and up for service life extension" (EASA.A.058).
- An appendix the sections would drop: BK117 D-3 / D-3m "CS-29 Amdt. 2 for
  the requirements listed below: CS 29.1, … CS 29 Appendix B.V, CS 29 Appendix
  B.VII;" (EASA.R.010). That line also sits under "- For the remaining areas,
  systems, parts or appliances:" but has no `applicability` (ETCDS-20).
- Not attempted: EMB-505 "RBAC 23 … equivalent to 14 CFR Part 23, amendment:
  [23-]64 (23.2010, …)", G280 "14 CFR Part 25, Amdt 25-1 trough 25-120 and
  Amdt 25-122 for§25.1317", EMB-550 "Certification Specification 25,
  Amendment 18 … except … a) CS 25 paragraphs at amendment 7: …", AS 355 F2
  "Performance of … were established in accordance with FAR 29 requirements
  Part 29-45 through 29-79" (no basis level).
- Citations with no entry or a gap (F-20261201-09): EC 225 LP `JAR 29 App B
  §IV`; H160-B `CS-29, Appendix B VIII …`; EC 130 B4 `JAR 27.785(*) (a),(b),(j)`
  keeps the gap but drops the paragraphs; AS 355 F / F2 FAR 29 `29-45 through
  29-79` unlinked (no amendment printed).
- Line boundaries seen while checking: Textron 700 "CS 25.853(g) at CS-25
  Amendment 23 …" runs on into CS-ACNS, CS-FCD, CS-MMEL and CS-SIMD lines
  (EASA.IM.A.620; its reference is right).

**To close:** take them one shape at a time, each with a whole-corpus count
first; entry rows only for one-offs.

## Decisions needed

### ETCDS-25. A line that puts sections at another level than the basis line

**Importance:** medium · **Scope:** about 10 rotorcraft TCDS; contract decision · **Effort:** L

The build resolves each entry on its own (DATA_FORMAT §Resolution rules: a
scoped ref replaces a document-wide one only within its entry), so a line
that changes the level of sections another line states can't say so:

- Reversions, left unread (the developer's decision, 2026-12-01): AS 332
  L2 deviations "- reversion to FAR 29 Amdt. 12 for FAR 29.603" and the
  Amdt. 14 / "original requirements" ones (EASA.R.002, under "FAR 29 with
  Amdts. 29-1 to 29-24"); EC 225 LP "Reversion to FAR 29, Amdt. 24 as follows:
  • FAR 29.561 (b)(3) …"; EC 155 B / B1 "Reversions to FAR 29:" exemptions
  (cited, with the heading as `applicability_notes`). A reference at the
  older level would leave the section at both levels in
  `cert_basis_resolved`.
- Newer levels, read since F-20261201, have the same overlap: H160-B "-
  Certification Specifications for Large Rotorcraft, CS-29 Amendment 3 …
  except for the following:" plus "- 29.917, 29.927, and 29.1585 of CS-29
  Amdt. 5" (EASA.R.516); EC 175 B "CS 29, Amdt. 2" plus "- CS 29.1309 (a), …
  Amdt. 4"; and across documents, AS 350 B3 / EC 155 B1 "CS 27 [29] … to
  replace the same numbered paragraphs of FAR 27 [JAR 29]". The resolved
  basis lists the section at both levels (or in both documents).

**To decide:** a contract change that lets one entry's scoped refs replace
another entry's level (an `effect` such as `replaces`, or an entry-level
link), or keep showing both levels and say so in the app.

### ETCDS-18. "As defined in CRI A-01, latest Issue, and below" is a regulation entry

**Importance:** low · **Scope:** 12 lines in 7 TCDS · **Effort:** S

12 lines in 7 EASA TCDS (whole-corpus run, 2026-11-13, by regex), e.g.
EASA.IM.A.042 Issue 9 A.II.4 "Certification Basis: As defined in CRI A-01,
latest Issue, and below". They are typed `regulation` with no references, so
they count as unresolved, though they point at a certification review item
that isn't published and add nothing the lines below don't state.

**To decide:** type them `other` corpus-wide (a parser rule in
`items.entry_type_for`, not one row per TCDS), or keep them as unresolved
regulation lines.

### ETCDS-16. A330 lines cite all of CS-25

**Importance:** high · **Scope:** A330 (2 models), 6 more models, C-295 · **Effort:** M

Found on 2026-11-08 by reading a sample of aircraft references against the TCDS
PDFs. EASA.A.004 Issue 70 (A330), 2 models:

- 15 entries reading "Plus the following CS 25 paragraphs applicable at Amdt N" are
  headers for the paragraph list on the next line. The parser reads each as a
  whole-document reference, so the model resolves to all of CS-25 at that amendment.
  The listed paragraphs sit in a following entry with `references: []`. The build
  and coverage report both count this as a success.
- (Fixed 2026-11-12: the page footer `Issue: 70 [A330-743L] Date: 30/10/2026`
  is page furniture, and the "- Certification Requirements" heading is a scope.)

In the same sample, 8 of 400 `raw_reference` values were not found verbatim in the
PDF with either text extraction. All 8 are EASA, and most join table cells or
columns (see ETCDS-9). Sampled FAA references matched their PDF lines.

Since 2026-12-01 a line naming an appendix that no reference holds is
`partial` (`tcds_refs._unread_appendix`), so the G280 "CS 25 Amendment 13,
Appendix Q" and GVII-G500 / G600 "CS 25 Appendix S, Amendment 19" / "CS 25
Appendix Q Amendment 13 (…)" lines have no references and those three models
stage (G280, G500, G600; their other lines are unchanged). The A330 and 680A
shapes below still trip the guard.

Since 2026-11-12 the headline guard (`tools/s00_common/tcds_guard.py`) refuses
a model with whole-document references to one airworthiness document at two
levels, so these models are no longer staged. Both A330 files were removed from
`data/` on 2026-11-13 (they blocked the v13 build); the A330 returns when this
is fixed and restaged. The guard refuses the same shape on 6 more models,
judged from `raw_reference` only, not read against the PDFs:

- EASA.IM.A.033 680A: "a) CS-25 Amendment 2", "b) CS-25 Amendment 4", … each
  read as all of CS-25, each followed by a "CS 25 paragraphs Applicability"
  table.
- EASA.IM.A.348 G280: "For steep approach landing modification (G25-10059) CS 25
  Amendment 13, Appendix Q" as all of CS-25.
- EASA.IM.A.595 GVII-G500, GVII-G600: "CS 25 Appendix S, Amendment 19" and "CS 25
  Appendix Q Amendment 13 (for Aircraft with ASC 014 …)" as all of CS-25.
- EASA.A.187 C-212-EE: "For model C-212-EE: For FMS, IEDS and EFIS, FAR Part 25 …
  25-87" as all of Part 25 for the whole aeroplane.

Same cause, not caught (same level as the headline): EASA.A.637 P2012 "CS-23
Amdt.4 § 783(d)(e)" and its neighbours each carry a whole-CS-23 reference.

Since the two-column fix (2026-11-15) EASA.A.186 C-295 is refused the same
way: its `−` (U+2212) list rows are read as rows, so "- CS 25, Amendment 15,
dated 23 July 2014" and "- CS 25 Amendment 16 …" stand alone as the headers
of the paragraph lists under "4.3 Certification basis revised for major
significant modifications …" and "9.N For modification … elect to comply:",
each read as all of CS-25 (headlines CS25-15 and CS25-16). Before, a longer
line absorbed them and they had no references. `data/aircraft/
airbus-defence-and-space-s-a/c-295.json` is now an orphan of the staged
tree; keep it until this is fixed and the C-295 is staged again.

**To close:** attach a "the following paragraphs" header to its list, read a
section or appendix named on the line as the scope, re-check the TCDS above
against their PDFs, and stage them again.
