# Data findings log

Inbox of data problems found by the `promote-staged` and `audit-data` skills,
waiting for triage. Triage moves each entry into `issues/<area>.md` (or a
GitHub issue), fixes it, or dismisses it, then deletes the entry here. Each
finding is a lead read by a subagent against the local source copy; confirm it
against the source before acting. Delete this file when it is empty.

## 2026-11-12 audit-data (seed 949374)

- **Scope:** 80 provision versions from 13 documents (faa/23 6, faa/25 6,
  faa/27 6, faa/29 7, faa/36 6, easa/cs-23 7, cs-25 6, cs-27 6, cs-29 6,
  caa/car-3 6, cab/car-3-reissue 6, nato/stanag-4671 6, dod/mil-hdbk-516 6),
  20 TCDS (10 FAA, 10 EASA). Focus: none. 0 versions without a local source.
- **Reading:** 102 items read by 17 Sonnet subagents (readers added 2 items
  outside the sample: faa/36 36-8 and the pc-12 FAA A78EU block; both are
  counted). Nobody could not-check an item. One medium-confidence blocker
  (F-20261112-02 CAR3-0 §576) went to a second reader, who confirmed it, but
  both readers had compared it with the wrong document (dismissed 2026-11-13:
  `sample.py` gave CAR3-0 items the 1945 Part 03 scans). Nothing
  below is "verified" beyond what a reader checked against the source; the
  readers mostly used pdftotext / cached DRS HTML, not page images.
- **Result:** 13 blocker, 61 major, 46 minor findings in 43 of 102 items
  (59 ok; "ok" includes items whose only finding is source-faithful). Per
  document (items ok / with issues):

  | Document | ok | issues |
  |---|---|---|
  | caa/car-3 | 1 | 5 |
  | cab/car-3-reissue | 2 | 4 |
  | easa/cs-29 | 2 | 4 |
  | easa/cs-25 | 3 | 3 |
  | easa/cs-23 | 5 | 2 |
  | faa/36 | 6 | 2 |
  | faa/23, faa/25, faa/27 | 5 each | 1 each |
  | dod/mil-hdbk-516 | 5 | 1 |
  | easa/cs-27, faa/29, nato/stanag-4671 | all ok | 0 |
  | **TCDS (20)** | 1 | 19 |

  Provisions: about 29% of items have a defect. The old CAR 3 texts (OCR,
  wrong revision, section boundaries, publication_cite) are worst, then EASA
  CS-29 and formulas anywhere. TCDS: 19 of 20 have a defect, but nearly all
  are `references: []` and line-split/typing problems, not wrong text
  (`raw_reference` matched the source in every line a reader compared).
- **Automated (whole tree):** `build.py --check` clean. First audit run, so no
  earlier counts to compare with. `scan_data --all` 2425: regulation-no-refs
  1174, cite-suspect 184, length-jump 178, duplicate-paragraph 153,
  label-gap 128, short-text 107, duplicate-line 106, text-missing 96,
  length-drop 75, no-source-url 73, heading-in-text 48, title-suspect 36,
  same-as-previous 29, split-amendment 21, runaway-line 14,
  amendment-unreferenced 3. `checks.py` 3166: split-word 738,
  dropped-symbol 408, formula-glyphs 405, stray-symbols 223, stray-braces 207,
  amendment-text 219, figure-caption 201, caps-run 141, private-use 98,
  encoding 92, dot-leaders 64, scrambled-equation 63, lowercase-start 58,
  truncated-end 54, unbalanced-brackets 47, numeric-run 33, toc-run 30,
  basis-list-header 20, basis-footer 18, basis-heading 18, trailing-heading 17,
  literal-escape 6, gibberish 3, vspeed-ocr 2, ocr-label 1. Sample hits:
  146 leads. Real-defect leads: cite-suspect (CAR publication_cite, 3 of 4
  confirmed), label-gap (25.795 run-together labels, CAR3R-0 `(bo)`),
  length-drop on CAR3R-5. False positives: length-drop on 23.959 and 29-17,
  length-jump on MIL-HDBK-516, title-suspect on 36-16, duplicate-paragraph on
  29.1521 and 25.903(c) (source repeats).
- **Reader plumbing note:** the batch `extracted` paths for CS-27/CS-29
  items pointed at cs-23/cs-25 files; `sample.py` has a lookup bug (data is
  fine).

### F-20261112-01 · blocker · formula · scrambled or missing display formulas

Formulas read in row order, or lost entirely because DRS has them as images.
Row order: `easa/cs-29/1401.json` CS29-0 (effective intensity, also a
flattened (f) table), `easa/cs-25/562.json` CS25-17 (HIC), `easa/cs-25/335.json`
CS25-0 and CS25-27 (V_B gust formula, K_g and μ fractions). Missing images:
`faa/36/F36.json` 36-16 ("following formula: Where: D_{50}…" with no
equation), `faa/23/443.json` 23-34 (gust load, K_gt, μ, c̄), `faa/27/B27.json`
27-44 (V_Y, V_NE, V_MIN IFR symbols gone: "utilized instead of for
compliance", "trimmed at ;"; 27-19 probably the same), `faa/25/795.json` 25-145
("sphere of diameter (where H_{0}…").
- Data: `faa/27/B27.json` 27-44: `means instrument climb speed, utilized instead of for compliance`
- Source: DRS `<img>` GIF symbols in the SectionRule HTML (cached DRS JSON)
- Suggested area: already ISSUES TEXT-11 (display formulas), FAA-30 (image-only symbols)
- Promotion: n/a

### F-20261112-06 · major · structure · texts that are one flat line

`easa/cs-25/335.json` CS25-27 (7068 chars, no newlines), `easa/cs-23/729.json`
CS23-0, `caa/car-3/655.json` CAR3-2 (equipment table), `caa/car-3/44.json` CAR3-0 (definitions, also a
"Reference sections" column header run into the text). Also run-together
paragraphs: `faa/25/795.json` 25-145 ((c), (e), (f) mid-line),
`faa/36/201.json` 36-8 ((a)/(b), (3)/(c); source has `<br>`), `faa/36/F36.json`
36-16 (section headings ` Sec. F36.103` run onto the previous paragraph, TOC
read as text), `easa/cs-29/1457.json` CS29-11 and `easa/cs-23/729.json` (heading
note `(See AMC 23.729 (g)` with unclosed paren).
- Suggested area: already ISSUES TEXT-6, TEXT-8, TEXT-12, CAR-9 (TOC in text)
- Promotion: n/a

### F-20261112-07 · major · ocr · EASA CS spaced-out words

`easa/cs-29/1401.json`, `1337.json`, `1363.json` (CS29-0): "cert ification",
"m ore", "p owerplant an d", "usi ng". The source PDF text layer has the same
gaps (the rendered page reads normally), so the data copies the source but
the text is wrong for a reader. Unmarked V-speed subscripts too: `VSI` for
`VS1` in `easa/cs-23/161.json` CS23-0 (source layer), and only 22 of 449
CS-23 files use `V_{`.
- Suggested area: already ISSUES EASA-11 (letter-spaced text)
- Promotion: n/a

### F-20261112-09 · blocker · tcds-lines · TCDS lines dropped or split

`aircraft/honda-aircraft-company-llc/ha-420.json` (FAA A00018AT rev 11): six
ELOS lines dropped (ACE-15-09, -10, -11, -15, AT15774AT-A-F-1,
AT16447AT-A-A-1; only ACE-15-08 kept); the drawing line split so only "later
FAA approved revision." survives; operational statements (VFR/IFR, ditching,
icing, RVSM, steep approach) dropped; ELOS/SC table columns interleaved.
Split mid-list at page breaks: pa-46-500tp #3/#4/#5, pa-44-180t line #5
starts mid-block, aviat a-1a #1/#2 split at "1. February 1965", pc-12 ICAO
Annex 16 line, textron 4000 #38 swallows the next elect-to-comply line.
- Suggested area: issues/faa-tcds.md (TCDS-)
- Promotion: n/a

### F-20261112-11 · major · tcds-entry-type · wrong entry types, categories and applicability

skycar: item 9 Equivalent Safety Findings and `CRI E-02 (ESF)` typed
special_condition; CS-36 / ICAO Annex 16 typed special_condition (should be
`other`). Categories lost: `z-43` (Normal and Utility, data normal),
`siat-223-a1` (Normal and Utility, data normal), `g-120tp-a` (Utility and
Aerobatic, data utility; schema has no aerobatic). S/N applicability dropped
(null) though the source has `S/N … and On`: tu206a (FAR 36, 23.1545),
ha-420 (Part 36 lines, SC 23-287). da-62 `DAI elected` sibling lines get
different `entry_type`.
- Suggested area: already ISSUES ETCDS-17 (category outside model section); otherwise issues/easa-tcds.md and issues/faa-tcds.md
- Promotion: n/a

### Check candidates

Each is a pattern a script could find across the whole tree.

For `scripts/scan_data.py` (provision text and metadata):
1. **Flat text:** a version with 3 or more `(a)`, `(b)`, `(c)` style labels and
   0 newlines. Catches CS25-27, CAR3R-85, CAR3R-109, CS23-729, CAR3-2 (655).
2. **Missing image formula:** `following formula:` or `computed as follows:`
   directly followed by `Where`/`where--` with no equation; `of for`, ` at ;`,
   a leading ` = ` with an empty symbol; a paragraph ending mid-clause such as
   `diameter (where`. Catches 36-16, 23-34, 27-44, 25-145.
3. **Scrambled formula:** `⎡ ⎢ ⎣ ⎧ ⎪ ⎫ ⎬` glyphs in text, or `0 ⋅ 2`, `∫ I(t)dt`
   remnants outside a `$$…$$` block. Catches CS25-17, CS25-27, CS29-1401.
4. **Authority text in `publication_cite`:** the field contains `By the Civil
   Aeronautics Board`, `Secretary`, `(SEAL)`, `/s/`, `last printed`, starts
   with `(Secs.`, or contains `U.S.C.`. Catches CAR3-9, CAR3-13, CAR3-2, CAR3R-5.
   Not needed: checks.py `cite-suspect` already flags these (it found all 184).
   F-20261112-05 is fixed: CAR cites now come from FR issues
   (`tools/overrides/car_cites.tsv`).
5. **Text fragment from another amendment:** text opening with `* * *` or
   containing `By amending §` (CAR3R-5).
6. **CAR OCR junk tokens:** `\bV;`, `Vs,[’”]`, `V:z`, `\(ce\)`, `\(bo\)`, `\$§`,
   `shal\]`, `Janding`, `fiaps`, `Gi\)`.
7. **Merged sections:** a raw `§3.NN[a-z]? Title` heading inside a CAR text
   (CAR3R-85 swallowed 85a). A section file that is TEXT MISSING while its
   neighbour's text contains the missing section's heading.
8. **Run-together labels:** a paragraph label such as `(c) An airplane` or
   `(e) Exceptions.` mid-line after a sentence-ending period; ` Sec. F36.` or
   ` Sec. <letter><digits>.` inside a line (appendix headings run in).
9. **Spaced-out words (EASA):** three or more `\b[a-z]{1,2} [a-z]{2,}` splits
   from a known-word list (`m ust`, `t he`, `sam e`, `cert ification`) in one
   version. Catches CS29-1337, 1363, 1401. Related to the existing
   `split-word` (738).
10. **Unclosed leading note:** EASA text beginning `(See AMC ` with an unclosed
    parenthesis (CS23-729).
11. **Image placeholder in DRS HTML:** any `<img` inside a SectionRule is a lead
    for a dropped formula or symbol (check at the extractor, then per file).
12. **Table flattening:** a long line with `Reference sections` or other
    column headers run into the text (CAR3-0 44).

For `scripts/scan_data.py` or `checks.py` (TCDS aircraft files):
14. **Page furniture as a line:** a basis line matching `^EASA Form NR \d+ CS-\d+`,
    a bare model name (`^A-1A$`, `^Z 43$`), or `^See Note \d+$`.
15. **Item numbers or sections as basis lines:** a line starting
    `^\d+\.? (Special Conditions|Equivalent Safety Findings|Exemptions)`, or
    matching `^\d+ to \d+$` (an Eligible S/N range), or Environmental
    Standards (`CS-36`, `ICAO Annex 16`) typed special_condition.
16. **Split basis line:** a line starting with a bare `23\.\d+` provision list,
    in lowercase, or with no regulation prefix; a line ending in a comma, a
    `dated \d+\.` (day number), or an unclosed `(`; consecutive lines under one
    applicability heading with differing `entry_type`.
17. **ELOS/SC citations short of the text:** a line with more `§ NN.NNN`
    mentions than `citations` entries, allowing `23. 807(e)` (space after the
    dot). Citation groups run together with no separator: `\)\(` joined
    patterns like `(a)(2)(a)(3)`.
18. **Categories short of the source:** a multi-category EASA line
    (`Normal / Utility`) with fewer categories than category words.
19. **S/N applicability dropped:** `raw_reference` with `S/N … and On` but
    `applicability` null.
20. **Basis footnote digit or glyph:** a line ending in a footnote digit as in
    `(CS-25 Amdt 1)2 Hydraulic Systems`; a private-use glyph in
    `applicability_notes`.

## 2026-11-13 promote-staged (GA8 and GA10 TCDS)

- **Delta:** 3 aircraft files: 2 `basis-lines` (ga8, ga8-tc-320; ga8-tc-320 also `references`), 1 `new-file` (ga10). No document changes.
- **Reading:** 5 TCDS items (all must-read) read by 1 Sonnet subagent; 0 blocker, 0 major, 5 minor.
- **Automated:** candidate built, 0 unresolved (base 330 models → 331, entries 4616 → 4638). New hits: 1 `regulation-no-refs` (ga10 Part 34, expected: Part 34 isn't a document in data/).
- **Promoted:** airvan10-pty-ltd/ga10.json, ga8-airvan-pty-ltd/ga8.json, ga8-airvan-pty-ltd/ga8-tc-320.json
- **Held back:** none
- **Orphans left for the user:** airbus-defence-and-space-s-a/c-212-ee.json, gulfstream-aerospace-corporation/gvii-g500.json, gvii-g600.json, gulfstream-aerospace-lp-galp/gulfstream-g280.json, textron-aviation-inc/680a.json
- **Tooling note:** `.claude/skills/promote-staged/scripts/batches.py` crashes on a `new-file` aircraft delta row (its `tcb` is a list: unhashable in `aircraft_items`). Worked around with a scratch copy.

## 2026-11-13 promote-staged (schema v13 holder/manufacturer_group on all aircraft; FAA Part 26)

- **Delta:** 348 files. Aircraft 327 (`metadata` + `tcds-revision` all; 4 also `basis-lines`: bolkow-bo-209-monsun, c-295, bn2t-4s, ha-420). Documents 21: 17 `new-file` (FAA Part 26, 16 provisions + `_document.json`), 4 changed (faa/23/179 `[Removed.]` provision now `deleted`; faa/23/F23 titles lose a literal `\n` plus a provenance note; faa/25/F25 stray `\n` removed from 25-32; faa/25/_document 25-125 effective date 2008-09-19 → 2008-12-26, backed by an override row citing FR E9-15311).
- **Reading:** 184 items (must-read 364, capped at 160, plus 24 sampled) read by 23 Sonnet subagents. Aircraft items were read for the added `holder`, not the whole basis; `manufacturer_group` was not checked against any source (it isn't printed on a TCDS). 3 of 23 batches were FAA documents (Part 26 + F23/F25), the other 20 aircraft; the 160 cap means about 160 of the 327 aircraft were read.
- **Result:** 184 items read. 8 blocker, 140 major, 143 minor findings (reader counts, before grouping), all but F-20261113-01..05 pre-existing in data/ (basis lines are byte-identical to data/ apart from `holder`/`manufacturer_group`). No staged file is worse than data/.
- **Automated:** candidate built with no new errors; data/ itself fails to build (694 errors) because every aircraft file now needs `manufacturer_group` and `holder`. After promotion the build fails with 4 errors, all from the 2 orphans below. New hits: 12 `duplicate-paragraph` in Part 26 (false positive: repeated (i)-(iii) date lists under different (c)(n)), `figure-caption`, `stray-symbols` (``quote'' from eCFR, faithful), `regulation-no-refs`/`runaway-line` on c-295 and bn2t-4s (both in data/ already).
- **Promoted:** all 348 files (327 aircraft, 21 documents).
- **Held back:** none.
- **Orphans left for the user (build blocked until resolved):** airbus-s-a-s/a330-743l.json, airbus-s-a-s/a330-841.json. The guard in `tools/s00_common/tcds_guard.py` no longer stages them (ETCDS-16); they lack `manufacturer_group`/`holder`, so `build.py` fails on them. Delete them or fix ETCDS-16 and restage.
- **Tooling note:** the 20-subagent concurrency limit meant three batches launched late; no effect on results.
- **Check candidates:** `Amendments N – M` en-dash range with `to` = lower number; basis line that is a bare model footer (`^AS202/\S+$`), `3 Special Conditions: None`, or a table header ("Topic"); line over 1500 chars; `\S Table \d+--` run onto a prose line; `[ (]-inch` / `nominal inch` (lost fraction glyph); several `(N) ` labels on one line; holder string that is a prefix of the next cover-page line.

### F-20261113-05 · major · missing-source · documents/faa/26/35.json, 26/5.json

Text refers to Tables 1 and 2 (26.35) and Table 1 (26.5, 26-2) that are absent; the DRS source has only the intro sentence. 26.5 also carries stray `]` bracket marks from DRS amendment marking.
- Suggested area: issues/faa-regs
- Promotion: promoted (new files)

### F-20261113-06 · blocker · formula-glyphs · documents/faa/23/F23.json 23-49, 23-34, faa/25/F25.json 25-32 (pre-existing)

Fraction images in the DRS HTML were lost: "no more than inch thickness", "nominal inch I.D.", "nearest -inch". Needs an eCFR check or an override.
- Suggested area: issues/text-layout.md (TEXT-)
- Promotion: promoted (pre-existing)

### F-20261113-08 · blocker · tcds-lines · pre-existing

Junk basis lines from page footers / headings: "A-1C-180", "3 Special Conditions: None", eligible S/N "3000+" as entries (a-1c-180, a-1b, a-1, as202-18a2/a3/a4). pzl-m28-05 line 1 is a runaway swallowing S/N lead-ins; 525 "Additions" table flattened with titles on wrong reg numbers (~17 reg numbers lost).
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (pre-existing)

### F-20261113-10 · major · tcds-lines · pre-existing

Runaway or merged basis lines and wrong splits: c-295 (EASA.A.186, up to 12.5k chars, same in data/; staged fixes one 25.562 wrap), bn2t-4s BCAR lines (staged fixes one wrap, line 2 still runs), l-410-ng, pa-46r-350t, 525b, md-90-30, pzl-m18/m18a Normal+Restricted merged, c-212-cb/cd "Spain" typed regulation and environmental items merged, saab 340B/SF340A B-6/D-9 and CRI merges.
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (pre-existing)

### F-20261113-11 · major · tcds-entry-type · pre-existing

ELOS/ESF/SC mis-typed or merged: 390 ELOS as `other`, pa-44-180t "ICAO Annex 16" as `elos`, ae-270 SC+ELOS merged, pc-12-47e SC/ESF headings as `regulation`, emb-550 Dev/ESF dropped, 700/c-295 SC and ESF codes (D-01, F-20) lost, 717-200 header rows as regulation, 510 CRI lines scrambled, z-726 six ESFs in one line, da-62 exemption in ELOS line, 172q ESF lines missing.
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (pre-existing)

### F-20261113-12 · major · tcds-categories / applicability · pre-existing

Categories missing a source category (z-242-l, g-115ta, z-143-l, z-50-ls, g-120tp-a); option-specific basis attached to the wrong model (pa-44-180t Avidyne/G1000 NXi from PA-44-180, pc-12-47e PT6E-67XP lines with null applicability); pa-32-301ft/pa-32r-301t basis is prose with levels only in note 5.
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (pre-existing)

## 2026-11-13 promote-staged (deviations + aircraft)

- **Delta:** 6,825 files: 6,799 new deviation records (6,370 FAA, 429 EASA), 26 aircraft changes (4 basis-lines, 22 references). Documents: nothing to promote.
- **Checked by script:** fields.py 77,893 field checks, all `ok` (EASA `stage` passes with "not decidable: sampled"). Candidate build clean: 0 new unresolved; deviations 0 -> 6,799, deviation_citations 6,233, citation_gaps 2,676. checks.py/scan_data.py: 9 aircraft hits, all pre-existing patterns (Part 26 lines without refs, one DA-62 CS 23.0049).
- **Read:** 115 items in 8 Sonnet batches (80 field-sample, 16 deviation-new, 16 references, 3 basis-lines). Estimated ~318k tokens; actual ~557k (about 75% over; raise READER_OVERHEAD/BASE in batches.py).
- **Promoted:** 6,370 FAA deviation records, 26 aircraft files. data/ and promotion.json are uncommitted.
- **Held back:** all 429 EASA deviation records (F-20261113-15, stage unreliable). Orphans: 0.
- **Check candidates:** EASA `stage=proposed` where the detail page lists a "Final ..." pdf, an unlabelled Issue pdf or a CRD next to the proposal; EASA title starting "Final " with stage `proposed`; `number` null while title has SC-/MOC identifier or listing has a "Reference" line; `number` prefix of a comma-separated Reference; control chars `[\x00-\x1f]` in deviation title/source_url; literal `\n` in title (156 FAA files); CS-ACNS/CS-VLA in raw_reference with no reference; basis line ending in `,` or `:` before a line starting with a bare provision number.

### F-20261113-17 · minor · deviation-title · control char / literal \n

EASA 19608 title and source_url carry U+0003 (`%03`); FAA EX18074 `model` has a GUID run into it (source has it).
- FAA literal `\n` titles: the DRS Subject stores line breaks as the two characters `\n` (checked in input/cache/drs/deviations/). Fixed in the FAA emitter 2026-11-13 (tools, `listing_title`): 156 files change title only. data/ keeps the old titles until the user restages (`tools.s02_emit.faa.deviations.emit`) and promotes.
- Promotion: FAA promoted; EASA held back

### F-20261113-18 · major · tcds-references · pre-existing

EASA basis lines naming CS-ACNS / CS-VLA provisions have no references (04.06, 04.08, 04.09); basis lines broken at a trailing comma (page break; Textron A00003SE before `FAR 23.1325`). Staged is no worse than data/ (range fixes and PA-46/DA-62/Part 26 references all correct).
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (pre-existing)

## 2026-11-14 promote-staged (EASA deviation records only)

- **Delta:** 890 files in the staged tree. This run took only the 429 new EASA deviation records. The 461 document and aircraft changes were deferred: the must-read set was ~1.03M tokens, over the 800k hard stop, mostly 546 CAR-3 / CAR-3 Reissue `publication_cite` FR-cite flags. `fields.py` has no verifier for derived FR cites ("not found in the source text"). The split was the user's decision.
- **Checked by script:** fields.py, deviation fields: 2,740 checks, all `ok` (EASA `stage` passes with "not decidable: sampled"). Candidate build (data/ plus the 429 records): clean, counts unchanged, 0 unresolved.
- **Read:** 76 items in 5 Sonnet batches (60 field-sample, 16 deviation-new). Plus one second reader on the stage and number findings (9 records). Checked by readers, not verified.
- **Cost:** estimated ~179k tokens; actual ~348k for the five batches (56k+57k+61k+79k+93k), +63k for the second reader (about 95% over the estimate; the estimate looks low for deviation field batches, raise BASE/READER_OVERHEAD).
- **Promoted:** all 429 EASA deviation records (data/deviations/easa/). Post-promote build passes; deviation dry run shows 6,799 identical, 0 new. data/ and promotion.json are uncommitted.
- **Held back:** none of these. The 461 document and aircraft files remain staged (not read). Orphans: 0.
- **Check candidates:** EASA `number` null while the title or a download label carries an identifier: spaced titles (`SC E23-979`), `ref. CPTS-000364`, labels without an SC/ESF prefix (`Deviation D-9107`, `SC B-15`, `SC D-43`, `CRI F-01`); a label suffix dropped (`ESF F-37-9` → `ESF F-37`); a title naming a second provision without a part (`and CS1309 (c)`); a citation paragraph that is several adjacent letters (`(a)(c)(d)`) alongside a duplicate citation of the same section.

### F-20261114-01 · major · deviation-number · EASA number null though the listing prints an identifier

`number` is null on records where the title or a download label prints an identifier. Confirmed by the second reader on 43885 (`SC E23-979`, title), 5881 (`SC B-15`, label), 20196 (`SC D-43`, label), 5939 (`D-9107`, label), 139399 (`CPTS-000364`, title). Also read once: 108102 (`SC E-18`), 5821 (`CRI F-01`), and 140151 (`M-TS-0000417`, title). 6056 is undecidable (identifier only in the CRD label, `H-01`). Likely in the number extractor (`number_of`): it misses spaced titles, `ref. X` and labels without an SC/ESF prefix. Probably more records than the sample shows.
- Data: `number: null`
- Source: input/cache/easa_deviations/detail/{43885,5881,20196,5939,139399}.html
- Suggested area: issues/ deviations file (EASA number extraction)
- Promotion: promoted (null is absent, not misleading; a later promote fills it in)

### F-20261114-02 · major · deviation-citations · EASA citations: second provision missed, adjacent letters read as a path

5792 title "CS29.1305(a)(25) and CS1309 (c)": only 1305(a)(25) cited, 1309(c) missed. 43904: citation 1305 appears twice, the second with paragraph `(a)(c)(d)`, which is the list (a), (c), (d) in the source.
- Data: `cs-29 1305 (a)(25)` only (5792); `cs-23 1305` + `1305 (a)(c)(d)` (43904)
- Source: input/cache/easa_deviations/detail/{5792,43904}.html
- Suggested area: issues/ deviations file (citation parsing)
- Promotion: promoted

### F-20261114-03 · minor · deviation-number · label suffix dropped

46936 `number` is `ESF F-37`; the label prints `ESF F-37-9` (probably a 777-9 model suffix, not certain).
- Promotion: promoted

### F-20261114-04 · minor · deviation-stage · EASA stage rule is a judgement call (no defect found)

First readers rated `stage: final` wrong on 21839, 43885, 5881, 6056, 20196, 17411 (title "Proposed ...", no pdf labelled Final, only the proposal and a CRD). The second reader checked the rule that a CRD counts as final and found all staged stages right (also 5794, 139399; 5939 proposed is right). Logged so the rule and the many readers' disagreement are visible when the stage check candidates from the 2026-11-13 run are triaged (F-20261113-15).
- Promotion: promoted

## 2026-11-14 promote-staged (second run today; documents + aircraft, CAR 3 split off)

- **Delta:** 461 files: 420 fields-only, 15 markup-only, 1 layout-only, 24 words, 1 versions-removed, 1 aircraft. 434 of them are CAR 3 (`caa/car-3`, `cab/car-3-reissue`) and carry the F-20261112-05 `publication_cite` change. Deviations: 0 changes.
- **Split:** the full plan was ~1.03M tokens of must-read, over the 800k hard stop. 546 of the 570 field checks were `publication_cite` flags in CAR 3: `fields.py` checks them as verbatim text in the extracted source, but the new values (`17 FR 1083`) come from the Federal Register copies, so every one flags "not found in the source text" and no script can judge them. On the user's choice, this run promoted everything except those two documents.
- **Checked by script:** fields.py on the 27 non-CAR files: 8 checks, `tcds.holder 1 ok`, `canonical_title 1 unverifiable`, `provenance 6 unverifiable`. The candidate build (all staged overlaid on data/) passed: schema v15, 0 unresolved. new_checks.tsv 3 hits and new_scan.tsv 21 (the CAR 3 and Part 26 ones were not read; the others fell within the read files).
- **Reading:** 29 items, all read: 7 field flags, 1 field sample, 12 words, 8 of 16 markup-only (sampled), 1 layout-only. Not sampled: 7 markup-only (MIL-HDBK-516 4.3.4-516d, 9.1.1.2, 9.3.3.4, 9.3.4.3, 9.4.4.3, 9.4.4.4; STANAG 1401), promoted by script check only.
- **Cost:** estimated ~141k; actual ~251k (63k+106k+82k), 3 readers, 1 wave. About 78% over the estimate.
- **Result:** 0 blocker, 1 major, 1 minor.
- **Promoted:** 25 document files (nato/stanag-4671 ×11, dod/mil-hdbk-516 ×14) and 1 aircraft file (TECNAM P-Mentor holder). The `nato/stanag-4671/865.json` removal of EdB-V1 is a collapse: with the title spill (the title's last word was in the text) fixed, EdB-V1 has the same text as Ed1. Post-promote build passes; data/ and promotion.json are uncommitted.
- **Held back:** `documents/easa/cs-25/143.json` (F-20261114b-01). The 434 CAR 3 files (`caa/car-3`, `cab/car-3-reissue`): not read. The `publication_cite` values need reading against the FR copies as a sample (about 20 per document), plus the 14 CAR 3 words files and the length-drop hits on CAR 3 Reissue §3.109 and §3.778 and the duplicate-paragraph and unbalanced-bracket hits on §3.84a/85a. Next run: `promote-staged` limited to CAR 3.
- **Orphans left for the user:** documents 2210 (the dry run lists the whole tree, unchanged by this run), aircraft 326 (see tools/out/reports/promote_orphans*.tsv; the earlier dry run in this session reported 0 against the real tree).
- **Check candidates:** a footnote number inside a garbled table read as a paragraph label: a lone `(N)` followed by uppercase words (`(3) ASYMMETRIC WAT-LIMITED`). Subscripts flattened in table headers (S₁ → S1 in STANAG EdB-V1 AppK).
- **Verifier gap:** `publication_cite` for CAR 3 needs a `derived` kind (FR cite from the FR copy), not `verbatim`. This is a skill change for the user to decide.

### F-20261114b-01 · major · layout · documents/easa/cs-25/143.json CS25-7

The layout split turns climb-table footnote text (interleaved by pdftotext, also in data/) into fake paragraphs under 25.143(j)(2).
- Data: `(2) There is no pitch control force reversal during a pushover manoeuvre down to 0.5 ASYMMETRIC WAT-LIMITED (1) ALL ENGINES OPERATING CLIMB (3) ASYMMETRIC ...` (the staged split adds paragraphs "(3) ASYMMETRIC WAT-LIMITED" and nested "(1) SYMMETRIC FOR –3° FLIGHT PATH ANGLE g load factor.")
- Source: `(2) There is no pitch control force reversal during a pushover manoeuvre down to 0.5 g load factor.` (input/Regs/EASA/CS-25/CS25-7.pdf, CS 25.143(j))
- Suggested area: issues/text-layout.md (TEXT-)
- Promotion: held back (staged adds false structure over the data/ text)
- Fixed 2026-11-14 (staged, not promoted): the cause is wider than CS25-7. In CS25-3, -7, -13, -15, -16, -18, -21 and -26 the reader drops "ANGLE IN A" from the (h) table header and moves the table's THRUST/POWER SETTING column into (j) (the CS25-7 split is one symptom). 16 `replace_text` rows in tools/overrides/text.tsv (two per revision, evidence = page of each PDF, checked against page images of CS25-3, -7 and -26) put the column back into (h) in reading order and restore the dropped words. No table markup: that is EASA-17. Word check: each revision gains only ANGLE IN A, and nothing else is lost; CS25-0 and CS25-27 are unchanged. Candidate build passes.

### F-20261114b-02 · minor · figure-table · documents/dod/mil-hdbk-516/4.3.3-516d.json MIL-HDBK-516D

TABLE II, Fungus row: the source prints "Natural" and "Induced" on two stacked lines; staged has `Natural Induced` in one cell. Words match; the meaning is ambiguous. Low confidence.
- Source: input/Regs/US DoD/MIL-HDBK-516D.pdf p.51
- Suggested area: issues/text-layout.md (TEXT-)
- Promotion: promoted (words match the source)

## 2026-11-14 promote-staged (third run today; the 15 words files only, CAR 3 FR-cite files split off)

- **Delta:** 435 files: 420 fields-only+metadata (CAR 3 `publication_cite`, F-20261112-05), 15 words+metadata (`caa/car-3` ×1, `cab/car-3-reissue` ×13, `easa/cs-25/143` ×1). Aircraft and deviations: 0 changes.
- **Split:** the full plan was ~1.03M tokens of must-read, over the 800k hard stop, because 546 `publication_cite` flags (FR cites no verbatim verifier can match). On the user's choice, this run read only the 15 words files; the 420 FR-cite files stay in staged.
- **Checked by script:** fields.py on the 15 words files: 47 checks, `publication_cite 24 flag` (FR cites, see the verifier gap in the earlier run), `provenance 13 unverifiable`, `title_at_revision 10 ok`. Candidate build passed (schema v15, 0 unresolved; text_missing 98 → 95). new_checks 3 hits, new_scan 38 (only those on the 15 files were attached; the rest, e.g. Part 26 and the TCDS basis hits, are in unchanged files).
- **Reading:** 70 items, all read: 37 field flags, 10 field samples, 23 words diffs. Hits: length-drop on §3.109 and §3.778 read and clean (readers 03.02, 03.09); duplicate-paragraph on §3.85a and unbalanced-brackets on §3.84a are real (F-20261114c-01, -02); caps-run on CS 25.143 is the flat (h) table (already EASA-17).
- **Cost:** estimated ~232k; actual ~379k (76k+77k+80k+90k+57k), 5 readers, 1 wave. About 63% over the estimate (over a third: raise the constants).
- **Result:** 1 blocker, 2 major, 1 minor.
- **Promoted:** 10 files: `caa/car-3/655.json`, `cab/car-3-reissue/{109,118,124,222,307,388,411,778}.json`, `easa/cs-25/143.json` (the F-20261114b-01 fix; the 8 override rows now read right on all 8 revisions). Post-promote build passes; data/ and promotion.json are uncommitted.
- **Held back:** `cab/car-3-reissue/85a.json` (F-20261114c-01) and `84a.json` (F-20261114c-02). Held with them because they move text into 84a/85a and would drop words alone: `84.json`, `85.json`, `1.json` (its CAR3R-7 loses the §3.85a(b)(2) text that belongs to 85a). The 420 FR-cite files: not read.
- **Orphans left for the user:** 0 at the step-1 dry runs (documents, aircraft, deviations).
- **Pre-existing seen:** CS 25.143(h) table still flat prose and its footnotes read as paragraphs (already ISSUES EASA-17); dangling "to read as follows:" at the end of 1.json CAR3R-7 (minor).
- **Check candidates:** OCR leaves a stray letter before a paragraph label, e.g. `(ob)`, `(ce)`, `(ad)`, `Gi)`, `Gii)`: a label like `\((o|c|a)[a-z]\)` at paragraph start. A version whose text starts with a lowercase word while its title ends mid-phrase (title cut at a line wrap). A CAR amendment provision text containing `§ N.NN [Amendment]` followed by `By amending` (another section's instructions bled in). A section-range with its hyphen lost, `3.1833.189`.

### F-20261114c-01 · blocker · boundary · documents/cab/car-3-reissue/85a.json CAR3R-7

New content (replaces TEXT MISSING) is wrong in two ways. The text runs on into other sections' amendment instructions (`§ 3.86 [Amendment] 5. By amending §3.86(a)(1)... 6. By amending §3.123 to read as follows:`), while 86.json CAR3R-7 is still TEXT MISSING, so item 5 sits under the wrong provision. And `title_at_revision` is cut at the column wrap.
- Data: title `Climb requirements; airplanes.`, text opens `of 6,000 pounds or less. * * . * *` (data/ kept the full title, "airplanes of 6,000lbs or less" with a spacing slip). Minor OCR left in: `gine`, `G)`, `Gii)`, `in. the`.
- Source: `§3.85a Climb requirements; airplanes / of 6,000 pounds or less.` (input/Regs/CAR/3/CAR3R-7.txt lines 149-151; page 8 scan)
- Suggested area: issues/ CAR file (CAR-9 narrowed: bracketed sections)
- Promotion: held back (title regresses; boundary bleed is new). The field-sample script passed the title: `title_at_revision` verbatim passes a cut title.
- 85a CAR3R-0 (V_{s1}, V_{s0}, 0.02 V_{s0}^{2}) was read and is right; it is held only because it is in the same file.

### F-20261114c-02 · major · ocr · documents/cab/car-3-reissue/84a.json CAR3R-0

New text for §3.84a (TEXT MISSING in data/) carries OCR damage: `(ob)` for `(b)`, `contro]` for `control` (the unbalanced-brackets hit), V_s1 flattened to `Vs,` twice, `ibs.` for `lbs.`, and paragraphs (a)-(d) run together on one line.
- Source: CAR3R-0.pdf p.8 (checked against the page image)
- Suggested area: issues/ CAR file
- Promotion: held back (a confirmed new hit). With it: 84.json (removes the 84a text from §3.84; correct), 85.json (likewise for 85a), 1.json.

### F-20261114c-03 · major · ocr · documents/cab/car-3-reissue/222.json CAR3R-0

The restored `(a)` reads `3.1833.189` where the PDF has `3.183-3.189` (p.12-13). Already in data/.
- Also minor: 411.json restored `(a)` keeps `instgjlation` (OCR).
- Suggested area: issues/ CAR file
- Promotion: promoted (pre-existing; staged is no worse)

## 2026-11-14 promote-staged (fourth run today; all remaining CAR 3 words/metadata files)

- **Delta:** 443 files: 307 fields-only, 427 with metadata, 126 with words, 12 layout-only (CAR 3 `caa/car-3` and `cab/car-3-reissue`, all documents). Aircraft and deviations: nothing to promote (0 changes). Build: candidate and data/ both build, 0 unresolved; `text_missing` 98 → 90, `paragraphs` 73,805 → 73,896.
- **Checked by script:** fields.py 98 distinct checks over 605 field changes: `title_at_revision 63 ok`, `publication_cite 22 ok / 2 flag` (cited kind), `provenance 11 unverifiable`. Whole-tree new hits: 28 checks + 58 scan hits, all attached to items and read (length-drop/jump, truncated-end, duplicate-paragraph, toc-run, stray-symbols): dismissed except as logged below. No `VERSIONS` flags.
- **Reading:** 159 items read of the available: 13 field flags + 7 field samples (of 85), 139 words diffs (all); layout-only 0 of 12 and the 304 fields-only/metadata files not read (`not_read.tsv`: "fields: verified by script"). 13 batches, 1 wave. Downscaled to class_sample 0, field_sample 5, cite_sample 2.
- **Cost:** estimated ~691k; actual ~886k (13 readers, 1 wave): +28%, under a third, but the field batch ran 96k vs 40k est and diff batches ~66k vs ~55k each. `BASE["diff"]` 2,500 → 3,400 and `BASE["field"]` 600 → 3,000 raised in `batches.py` (user asked for recalibration).
- **Result:** 2 blocker (both pre-existing), 9 major, 7 minor findings in 25 items; every other word hunk read was a fix (trailing amendment text, FR filing lines, TOC bleed, title tails, `TEXT MISSING` filled from source).
- **Promoted:** 442 files (all `caa/car-3` and `cab/car-3-reissue` changes, with `_document.json` unchanged) via `promote --staged $S/approved/documents`. Includes 84a/85a/84/85/1 (earlier held for F-20261114c-01/02; now read in the diff batches without a new blocker).
- **Held back:** `cab/car-3-reissue/86a.json` (F-20261114d-01): its only change is adding a cite to a section CAR3R-0 doesn't print.
- **Orphans left for the user:** 0 at the step-1 dry runs. (The 326 listed by the partial approved-tree run are meaningless.)
- **Pre-existing seen:** `auciliary` title typo on 436 (01.10/06.11), `i tems` on 636, 698 body holds the next provision "3.699", 304 table flat and `{e)`, 186(a) formula OCR salad, 583 text is the Subpart E TOC, 270 CAR3-0 text is the contents page (should be `TEXT MISSING`), `USCOMM-DC` furniture on 75, 396 and 779 `TEXT MISSING` where the amendment text exists in source.
- **Check candidates:** a version text made of a run of `3.NNN Title.` TOC entries, or ending in an `AUTHORITY: §§ … SOURCE: §§ …` footer. Short lowercase margin fragments after a closing `]` or between sentences (`uance.`, `clude all those`, `Fcate.`). Text ending `tion]` after `§§ N.NNN-N,` (OCR-split "[Deletion]" tag), or `formula: ]` with no formula line. `USCOMM-DC-NNNN` tokens. A `title_at_revision` with OCR letter swaps (`auciliary`). A document key with no matching `§ N` in its source TOC (86a vs printed 3.87). A trailing section-group heading run onto the last provision (`HULLS AND FLoats`).

### F-20261114d-01 · blocker · metadata · documents/cab/car-3-reissue/86a.json CAR3R-0

The key `86a` has no section in CAR3R-0: the section printed is §3.87 "Landing requirements; airplanes of 6,000 lbs. or less" (TOC and p.8 col.3). The file is `TEXT MISSING` with title `6,0000lbs`. Staged adds `publication_cite: 21 FR 3339` (correct for the whole-Part revision, p.3339) to this non-existent section. Same defect already in data/.
- Source: input/Regs/CAR/FR/FR-1956-05-22.txt p.5; CAR3R-0 p.8
- Suggested area: issues/ CAR file (key/section mismatch; probably override or extractor)
- Promotion: held back (the only change adds a cite to a section that doesn't exist)

### F-20261114d-02 · major · boundary · documents/cab/car-3-reissue/583.json, documents/caa/car-3/270.json CAR3-0

Version text is the contents page, not the provision. 583 CAR3R-0: Subpart E TOC ("3.584 Correction factor…"); source line 14579 has the one-sentence body (100 F. at sea level, decreasing 3.6 F. per thousand feet). 270 CAR3-0: staged makes the TOC text longer, adding more TOC lines and the AUTHORITY/SOURCE footer; source has only the TOC entry (line 178), so it should be `TEXT MISSING` as 3.791 CAR3-0 correctly is. Both already in data/.
- Suggested area: issues/ CAR file
- Promotion: promoted (pre-existing, staged no worse; 583 reader marked blocker)

### F-20261114d-03 · major · furniture · documents/caa/car-3/{11,12,702}.json, cab/car-3-reissue/364.json

New content has OCR debris the source doesn't have: 11 CAR3-12 (d)(2) stray `Fcate. tion … requir onditions … uired.` (PDF p.20-21 reads clean); 12 CAR3-3 ends `uance. clude all those` after the closing `]` (lines 582-591); 702 CAR3-14 figure 3-15/3-16/3-17 table debris run into (b) and the (1)-(3) lead-in; 364 CAR3R-0 ends with the next heading `HULLS AND FLoats` run on.
- Promotion: promoted (each replaces TOC junk, `TEXT MISSING` or worse text)

### F-20261114d-04 · major · formula · documents/caa/car-3/217.json CAR3-13; documents/cab/car-3-reissue/186.json CAR3R-0

217: incremental tail load formula Δt = 0.1KUVS_t a_t(1 − 3.58a_w/R_w) and its where-list are an image in the source (CAR3-13_full.pdf p.56); staged text ends `formula: ]`. 186(a): load-factor formula is OCR salad (`2=81+ Ww 10,000 eBory…`); scan p.12 shows n = 2.1 + 24,000/(W+10,000) with a limit the reader couldn't read. Staged moves the 186 text to the right section; not fixed.
- Suggested area: issues/ CAR file (formula override)
- Promotion: promoted (217 new content; 186 pre-existing)

### F-20261114d-05 · minor · ocr/boundary · documents/cab/car-3-reissue/{436,636,698,304,359,396,184,779,75}.json, caa/car-3/383.json

Smaller leftovers, listed once. 436 title `auciliary` (field script passed it); 636 title `i tems`; 698 body still holds next provision `33.699 Landing light installation`; 304 casting-factor table flat, `(c)` read as `{e)`; 359 keeps leading `. . * * .` and trailing `§§ 3.359-1…tion]`; 396 (CAR3R-2) now `TEXT MISSING`, real text at CAR3R-2.raw.txt l.166+ ("13. By adding a new § 3.396"); 184 and 779 `TEXT MISSING` where the amendment only adds words (779's sentence is printed in source); 75 ends `USCOMM-DC~10077 a2o`; 383 ends on a comma, as the source does (no defect).
- Promotion: promoted (all staged-no-worse; 396/184/779 improve on preamble junk)


## 2026-11-14 promote-staged (fifth run today; NATO U1769 + layout, 156 FAA deviation titles, 86a cite)

- **Delta:** deviation fields-only 156 (plus 6643 `key` → `record_id` renames, ignored per the developer: trivial); document new-file 1 (nato U1769), words 1 (U1765), layout-only 16, fields-only/metadata 1 (cab 86a cite). Aircraft: nothing.
- **Scripts:** fields.py `deviation.title` 156 flag, `publication_cite` 1 flag. All 156 title flags machine-checked as one cause: old title held a literal `\n` (backslash-n) that the DRS listing also carries as text; staged drops it, and the titles are otherwise identical (whitespace-normalised, 156/156). Checked by script, not read. checks.py: 0 new hits; scan_data: 59 hits, all CAR (not in this delta). Candidate build OK (schema v16, 0 unresolved). Base data/ could not be built before promotion (still `key`; schema already wants `record_id`).
- **Reading:** 13 items read, 3 batches, 1 wave: 1 field flag (86a cite), 10 diff (2 words, 8 of 26 layout-only sampled), 2 full (U1769 × 2 editions). Deviation title flags not read (script-checked).
- **Cost:** estimated ~108,800 tokens; actual 166,700 (3 Sonnet readers, 52k/59k/55k) — about 1.5× the estimate, over the one-third tolerance. Constants raised in batches.py (READER_OVERHEAD 40k, full-doc 8k, diff 2k); the same plan now estimates ~201k.
- **Promoted:** documents 18 changed + 1 new (all of the above); deviations 6799 (156 titles + renames). Held back: none. Orphans: none. Build after promotion passes. Dry runs show nothing left.
- **Pre-existing seen:** 86a is a key with no matching section (already F-20261114d-01).
- **Check candidates:** NATO USAR version text starting `See AMC.` followed by a capitalised word on the same line (source has a paragraph break).

### F-20261114e-01 · minor · structure · documents/nato/stanag-4671/U1769.json (Ed1, EdB-V1)

"See AMC.U1769" is its own paragraph in both PDFs, followed by a blank line and "Where a UAS…". Staged text is one flat line, so the cross-reference runs into the body. Words and numbers match the source.
- Source: input/Regs/NATO/AEP-4671 EdB V1 and STANAG-4671 Ed1, USAR U1769
- Not checked: EdB-V1 `publication_cite` "NSO/0427(2019)JCGUAS/4671" not found in the pdftotext output (cover page image?); other NATO files use the same cite.
- Suggested area: issues/text-layout.md (TEXT-)
- Promotion: promoted (new file; staged no worse than the data/ state, which lacked it)

### F-20261114e-02 · minor · metadata · documents/cab/car-3-reissue/86a.json CAR3R-0

Promoted this run, contrary to the hold in F-20261114d-01. Reader confirmed "21 FR 3339" is the correct page for the Part 3 whole-revision (script flag was the known 86a vs 3.87 mismatch). The underlying defect remains: the 86a key has no section in the source. The cite sits on a file that should probably not exist.
- Suggested area: already F-20261114d-01
- Promotion: promoted


## 2026-11-14 promote-staged (sixth run today; aircraft, changed files only)

- **Scope:** the developer split the promotion. Of 127 staged aircraft files, only the 40 changed ones were reviewed and promoted. The 87 new helicopter TCDS (Airbus Helicopters 40, Leonardo 17, Bell 9, Robinson 6, Sikorsky 5, others 10) were not read: the combined must-read was ~2.65M tokens, over the 800k hard stop. They are still staged. Documents and deviations: nothing to promote.
- **Delta (40 changed):** basis-lines 19 (+2 with references), fields-only/metadata 20 (of which tcds-revision 11).
- **Scripts:** fields.py 21 field changes, 14 distinct checks, all ok (`manufacturer_group` 9, `tcds.holder` 1, `tcds.revision_date` 4). `not_read.tsv`: `fields: verified by script` 8. Candidate (staged over data/) built with zero unresolved references; the post-promotion build also passes, zero unresolved.
- **Reading:** 25 items read / 25 available, 5 batches, 1 wave: 19 basis-lines diffs, 1 references diff, 5 field samples (all ok). No document or deviation items.
- **Cost:** estimated ~287,100 tokens; actual ~321,000 (5 Sonnet readers: 52.8k/75.8k/57.1k/74.5k/60.9k), 1.12× the estimate, within tolerance. Readers judged against the pipeline's text slices in the batches, not the PDFs.
- **Promoted:** aircraft 39 changed files (all 20 field-only plus 19 basis-line files). **Held back:** `aircraft/airbus-defence-and-space-s-a/c-295.json` (F-20261114f-01). Not reviewed, still staged: 87 new files. Orphans left for the user: 288 aircraft files under data/ that are not in staged (`tools/out/reports/promote_orphans_aircraft.tsv`; the count is against the approved partial tree, so not meaningful). Orphans from the full step-1 dry run: none.
- **Pre-existing seen:** `regulation-no-refs` on the merged Aviat Part 23 line and on Hawker 4000 elect-to-comply lines (references `[]`); runaway lines on Be-200ES-E (3.1.3.2, 2037 chars) and C-295 (line 43). New check hits on the 6 other kept files are these same lines, re-flagged because line numbers moved.
- **Check candidates:** regulation lines with `references: []` whose text contains `Amdt N`, `Amendment N` or `Change N`; `raw_reference` ending in a stray footnote digit after `)`, like `(CS-25 Amdt 1)2`; an EASA basis line starting with a section number such as `\d+\.\d+ For modification` whose applicability is non-null and was inherited from the previous bullet.

### F-20261114f-01 · major · tcds-lines · aircraft/airbus-defence-and-space-s-a/c-295.json (EASA.A.186 rev 8)

New in staged: lines 33-35 carry applicability "• For HIRF / Elect to comply". Line 34 is the "For Powerplant" FAR 25.901 entry, not HIRF. Line 35 is one runaway line holding the whole 9.11-9.18 block, so every 9.11+ requirement is now labelled HIRF. data/ had applicability `None` there. The staged merge of line 43 is otherwise an improvement (stray ` .` artefacts removed, Form NR 90 furniture gone), but 43 is still a runaway with applicability "Plus for Safety" (pre-existing).
- Source: input/TCDS/EASA/EASA.A.186_Issue8.pdf p.67 (tcds_text lines 3307-3312)
- Suggested area: issues/ EASA TCDS file (applicability carry-over on bullet lists)
- Promotion: held back

### F-20261114f-02 · major · tcds-lines · aircraft/aviat-aircraft-inc/a-1c-180.json (EASA.IM.A.294 rev 4)

Merged Part 23 `raw_reference` is cut off after "Other standards conforming to TC/TCDS". Source continues "standards certified by individual EU member States prior to 28 September 2003 are also acceptable." a-1a and a-1b carry the full text. Pre-existing (staged otherwise fixes the split line at "1.").
- Source: input/TCDS/EASA/EASA.IM.A.294_Issue4.pdf p.4
- Suggested area: issues/ EASA TCDS file
- Promotion: promoted (pre-existing)

### F-20261114f-03 · minor · tcds-references · aviat a-1, a-1a, a-1b, a-1c-180; textron-aviation-inc/4000.json

Staged improves these (split lines merged, junk lines removed, 4000's elect-to-comply section numbers restored and 25.981(a)(3)/25.1435 split), but the lines still have `references: []`: "Part 23 ... dated 1. February 1965, Amendment 23-1 thru 23-31" and the 4000's 25.723, 25.791, 25.981(a)(3), 25.1435 (CS-25 Amdt 1). On the 4000, `raw_reference` now starts `- ` for the source's U+F02D bullet glyph, and 25.981(a)(3) ends in a stray footnote digit (`Amdt 1)2`). Be-200ES-E: runaway 3.1.3.2 line (2037 chars) swallows the SC list; the staged change only drops the Form NR 90C footer inside it.
- Source: input/TCDS/EASA/EASA.IM.A.294_Issue4.pdf p.4; EASA.IM.A.172_Issue4.pdf p.5; EASA.IM.A.114_Issue3.pdf p.5-6
- Suggested area: issues/ EASA TCDS file (not checked against open issues)
- Promotion: promoted (pre-existing)


## 2026-11-14 promote-staged (seventh run today; Airbus Helicopters France, new aircraft, STOPPED)

- **Scope:** the developer scoped this run to Airbus helicopters, then chose Airbus Helicopters (France) first. 25 new files under `aircraft/airbus-helicopters/` (24 read items: TCDS shared between models are one item). The 15 `airbus-helicopters-deutschland-gmbh` files (full read ~450k) were split off for a later run, and C-295 (fixed-wing) was out of scope. Documents and deviations: nothing to promote.
- **Scripts:** fields.py 0 field changes (new files only). Candidate (data/ + the 40 Airbus helicopter files) built with zero unresolved references (models 327 → 367). checks.py/scan_data.py: 120 `regulation-no-refs` hits plus 2 scan hits on the Airbus files (`basis-footer` AS 332 L2, `basis-list-header` AS 355 NP).
- **Reading:** 24 / 24 new-file items read in full, 12 batches, 1 wave. No samples.
- **Cost:** estimated ~692,800 tokens; actual ~773,000 (12 Sonnet readers, 59k-74k each), 1.12× the estimate, within tolerance. Readers judged against the pipeline's pdftotext copies, not the PDF images.
- **Result:** 2 blocker, 54 major, 24 minor findings; all 24 items had at least one issue and 21 had a major or blocker.
- **Promoted:** nothing. **Held back:** all 25 files (F-20261114g-01..06). Decision: systemic, the same extractor causes across nearly every file, so this is a pipeline bug for another session. Orphans left for the user: none in the step-1 dry runs (aircraft 0, documents 0, deviations 0).
- **Pre-existing seen:** `references: []` on `Amdt N` lines (already open, see the earlier check-candidate line); `Amd.` spelling variant of it (EC 175 B).
- **Check candidates:** `raw_reference` containing `as above (2.` with null applicability, or ending `])` / with more `)` than `(` (merged 2.1/2.2); `other` line matching `see TCDSN \S+ n/a` (merged 7.1/7.2); basis line that is only a parenthesised id like `(C-02).` or `(EC 155 B F-01)`; page header `Issue: N Date:` kept as a basis line; `raw_reference` containing `parts P/N / MPN` (left-column label leak); `special_condition` or `exemption` line starting `(` under 40 chars; EASA TCDS whose source has an ESF/DEV section but yields no `elos` entries.

### F-20261114g-01 · blocker · tcds-lines · aircraft/airbus-helicopters/as-355-n.json (EASA.R.146 rev 8)

One runaway basis line swallows 2.1 (FAR 27 Amdt 20 "as modified by CTC 27"), the Amdt 21 paragraph list, the Performance/FAR 29 note and the 2.2 EFS text, with `references: []`. Similar runaways: AS 355 NP line 2, AS 332 L2 and EC 225 LP deviations section (several `-` and `•` bullets in one line), H160-B special conditions #4/#5 (five SCs B-03, E-01, F-01, F-13, F-35 concatenated, IDs dropped).
- Source: input/TCDS/EASA/EASA.R.146_Issue8.pdf p.18 (tcds_text/EASA/EASA.R.146_Issue8.txt)
- Suggested area: issues/ EASA TCDS file (two-column layout)
- Promotion: held back

### F-20261114g-02 · major · tcds-lines · 20 of 25 files (EASA.R.008, R.125, R.146, R.508, R.516 families: AS 350 B/B1/B2/B3/BA/BB, AS 355 E/F/F1/F2/N/NP, EC 120 B, EC 130 B4/T2, EC 155 B1 …)

Source sub-items 2.1 and 2.2 (and 2.3 on EC 130 T2/EC 155 B1) are merged into one regulation line, and the applicability from the left column ("For a/c equipped with Emergency Floatation System (EFS)", "For H/C incorporating MOD 07.63C88 …", mods OP-3369/OP-4305/OP-4605/07.20034 on AS 350 B3) is lost: `applicability` is null. The EFS-only CS 27 Amdt 10 27.1587-b3 requirement then reads as applying to every aircraft. `raw_reference` is not verbatim: left-column text (`parts P/N / MPN:`) is moved in and a stray `)` ends the line.
- Source: input/TCDS/EASA/EASA.R.008_Issue19.pdf (AS 350 B/B1/B2/B3/BA/BB/D), EASA.R.146_Issue8.pdf p.18 (AS 355), EASA.R.508, EASA.R.516
- Suggested area: issues/ EASA TCDS file (two-column layout)
- Promotion: held back

### F-20261114g-03 · major · tcds-lines · aircraft/airbus-helicopters/h160-b.json (EASA.R.516)

All 15 ESFs (D-15, D-16, D-19, D-22, E-07, E-28, E-29, E-35, F-03, F-04, F-05, FCD-01, G-03, G-05, G-06) and both deviations (DEV D-21, D-23) are missing from the staged basis. EC 120's ELOS lines were captured, so this looks like a parser gap on the `ESF x -` / `DEV x -` row format. Also: qualifiers "except for the following" and "for external loads" split across lines 1-3.
- Source: input/TCDS/EASA/EASA.R.516 (tcds_text)
- Suggested area: issues/ EASA TCDS file
- Promotion: held back

### F-20261114g-04 · major · tcds-lines · as-332-l2.json, ec-225-lp.json (EASA.R.002 Issue 18), ec-155-b1.json, ec-175-b.json

Wrapped lines split into two basis lines: a bare `(C-02).` / `(E-01).` / `(B-03).` / `(EC 155 B F-01)` entry inheriting the type above; EC 155 B1 "Loss of Oil from Gearboxes … (EC 155 B1 E-06)" split across #8/#9; EC 175 B #7/#8 and #10/#11 (line ends `Amd.` or `99A05290-`). Page header `Issue: 18 Date: 07 October 2025` kept as a basis line (AS 332 L2 and EC 225 LP). On AS 332 L2, first bullet `- Flight Endurance` becomes the applicability of the following bullets and is lost as a line. EC 130 B4: `(E-01)` plus the `(*) : see Note 2` footnote is typed as an exemption.
- Source: input/TCDS/EASA/EASA.R.002_Issue18.pdf, EASA.R.155, EASA.R.175
- Suggested area: issues/ EASA TCDS file
- Promotion: held back

### F-20261114g-05 · major · tcds-references · many of the 25 files (AS 350 BB, EC 120 B, AS 355 F/F1/F2/N, EC 175 B …)

Regulation lines with `references: []` though FAR 27 Amdts 1 to 10, FAR 29 Part 29-45 to 29-79, CS 27 Amdt 10 (27.1587-b3) or `CS29.1555(d)(2) Amd. 11` are parseable. Mostly the known `Amdt N` pattern; the `Amd.` spelling is a variant the existing check would miss. EC 155 B and B1: `JAR 631` (bird strike, missing `29.` prefix) gets neither a citation nor a gap.
- Suggested area: already ISSUES TCDS-12 for the `Amdt` pattern (not checked for the `Amd.` and `JAR 631` variants)
- Promotion: held back

### F-20261114g-06 · minor · tcds-lines · 22 of 25 files (every EASA multi-model TCDS)

Source 7.1 Noise ("see TCDSN EASA.R.xxx") and 7.2 Emission ("n/a") (6.1/6.2 or 8.1/8.2 on some) are merged into one `other` basis line, `see TCDSN EASA.R.008 n/a`, labels dropped. Also AS 350 B2: the HIRF/Lightning special condition (F-01, F-02) applies only to aircraft with the VEMD major modification, but `applicability` is null (major, medium confidence); AS 350 B3 #16 `(2 370 kg weight extension)` is an orphan fragment typed `special_condition`; AS 350 B3 ELOS #20 applicability stays inside `raw_reference`.
- Suggested area: issues/ EASA TCDS file
- Promotion: held back

## 2026-11-14 promote-staged (eighth run today; Airbus Helicopters Deutschland aircraft only)

- **Scope:** `airbus-helicopters-deutschland-gmbh` only (15 new aircraft files). Airbus Helicopters France is another session's.
- **Delta:** 15 `new-file`; no field changes (fields.py: 0 checks). Candidate build passes (models 327 → 341, unresolved refs unchanged, paragraph_refs_verified 451 → 455).
- **Reading:** 13 items (15 files, one TCDS item shared by several models) in 8 full-mode batches, all read, none sampled; 0 changed files not read. Estimate ~440k tokens (over the 400k target by 10%, under the 800k hard stop; downscale could not reduce it, all items are must-read).
- **Cost:** actual 525k subagent tokens (estimate 440k, +19%, within a third); 8 readers, 1 wave. Read against the pdftotext copies (`tools/out/derived/tcds_text/EASA/`), not the PDF page images.
- **Result:** 1 blocker, 20+ major, ~14 minor (one blocker, rest the known EASA parser patterns).
- **Automated (new hits):** regulation-no-refs 74, split-basis-line 1, all in this scope (JAR 27/29 and CS-27 lines have no document in data/; the FAR 29 `Amdt N for ...` ones are the known TCDS-12 pattern).
- **Promoted (14):** bo105-a, bo105-d, bo105-ls-a-3, bo105-lsa-1, ec635-p2, ec635-t1, mbb-bk117-a-1, a-3, a-4, b-1, b-2, c-1, d-3, d-3m. Build passes after promotion.
- **Held back (1):** ec635-t2 (F-20261114h-01). It is still `NEW` in the dry run.
- **Orphans:** none relevant to this scope (orphan list from the partial approved tree is meaningless; the step-1 dry run listed 0).
- **Pre-existing seen:** empty `references` on `FAR 29 Amdt N for ...` / JAR lines about 74 (already ISSUES TCDS-12 and F-20261114g-05); runaway merged lines (already F-20261114g-01/02); merged 6.1/6.2 Noise + Emission (already F-20261114g-06); `See TCDSN ... n/a` merge (known).
- **Check candidates:** `special_condition` line holding two or more `No. SC \d`; `regulation` line whose `raw_reference` contains `For CAT A Certification:` or `For IFR Certification:` or `Applicable paragraphs, selected from`; `other` line matching `See (EASA )?TCDSN \S+ .*Fuel venting` (6.1/6.2 merge whose second half is not `n/a`); basis line starting `- Note:` that ends with a different requirement (ESF note glued to the next ELOS line); special_condition whose `applicability` is a sibling bullet text; citations paragraph `(a)(c)` where source has `(a), (c)`.

### F-20261114h-01 · blocker · tcds-lines · aircraft/airbus-helicopters-deutschland-gmbh/ec635-t2.json (EASA.R.009 rev 21, section 15)

The parent line "JAA Interim HIRF Policy (INT/POL/278.29-1, dated 1 June 1997) applies for:" is dropped. Its two `--` sub-bullets (Dual Pilot IFR with 3-axis SAS, Pitch-Damper, ...) are glued onto the CAT A line, so they read as part of the CAT A certification. In ec635-p2 and ec635-t1 the same text survives, but inside the merged line #18 (major, not held).
- Source: input/TCDS/EASA/EASA.R.009 Issue 21 (tcds_text/EASA/EASA.R.009_Issue21.txt lines 239-240 and the equivalent for section 15); checked by grep: "HIRF" absent from the staged ec635-t2.json.
- Suggested area: issues/easa-tcds.md (two-column layout / bullet boundaries)
- Promotion: held back

### F-20261114h-02 · major · tcds-lines · ec635-p2, ec635-t1, ec635-t2 (EASA.R.009), mbb-bk117-d-3, d-3m (EASA.R.010)

Special conditions are merged two per line (EC635: SC1+SC2, SC3+SC4; BK117 D-3/D-3m: four SCs in one line). SC 2's "applies only for VFR and IFR..." qualifier stays in `raw_reference` with `applicability` null. EC635 line #1 is a runaway (JAR 27 Issue 1, IFR App B, Cat A engine isolation, "Applicable paragraphs" heading and the first 29.861(a) row in one line).
- Source: EASA.R.009_Issue21.txt lines 2905-2957, EASA.R.010_Issue22.txt
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (new content, nothing in data/ to regress from)

### F-20261114h-03 · major · tcds-lines · mbb-bk117-d-3.json, mbb-bk117-d-3m.json (EASA.R.010 rev 22)

D-3: the "For significantly affected areas with respect to MBB-BK117 D-2" heading is lost from line 1, and "For the remaining areas" is merged into line 2 as a prefix instead of qualifying lines 3-6. The ESF note about Major Change E-8194 (belongs to the CVR ESF, 29.1457) is glued to the start of the 29.1555 ELOS line. D-3m additionally: the "Rechargeable Lithium Battery Installations" special condition has no line of its own. Its text sits in `applicability` of #8 and #9, and #8 now reads "Non-rechargeable".
- Source: input/TCDS/EASA/EASA.R.010 Issue 22 (tcds_text)
- Suggested area: issues/easa-tcds.md
- Promotion: promoted (judged major, not blocker by the reader; the user may prefer to hold D-3m)

### F-20261114h-04 · minor · tcds-references · bk117 D-3m #15, #16, #9; EC635 ELOS; bo105-d #1

D-3m #15 paragraph `(a)(c)` for source `(a), (c)`; #16 cites 29.1555 only as FAA (no cs-29 citation); #9 cites 29.1319 but not A29.5. EC635 JAR 27 App B Para IV(c) ELOS has neither citation nor gap entry. bo105-d line #1 (FAR 27 ... Amdts 27-1 to 27-3) has `references: []` and also merges the ARB Special Condition and JAR 27 App C note. mbb-bk117-a-1: the "LBA Special Conditions ... consisting of" intro is stored as `applicability` on each of SC 1-5. D-3 Collins hoist deviation typed `other` (low confidence).
- Suggested area: issues/easa-tcds.md
- Promotion: promoted

## 2026-11-15 promote-staged (everything but the helicopters)

- **Delta:** 89 files would change: 73 aircraft new-file (all helicopters, deliberately not promoted this run), 1 aircraft basis-lines (C-295), 13 aircraft references (Part 23 → `23-amdt64`), 2 deviation fields-only. Documents: nothing to promote.
- **Scripts:** fields.py 4 field changes, 4 distinct checks, all ok (`deviation.citations`, `deviation.citation_gaps`). Candidate build (data/ + the 16 non-helicopter files) passed; base build passed; unresolved unchanged. checks.py/scan_data.py hits for the 16 files: C-295 only (runaway-line 5, regulation-no-refs 10, already known).
- **Reading:** 16 items read / 16 available (basis-lines 1, references 13, field-sample 2); no samples downscaled. 4 Sonnet readers, 1 wave. Readers checked against derived tcds_text and the cached listing, not the PDF pages.
- **Cost:** estimated ~217k tokens, actual ~268k (readers 54.7k + 63.7k + 67.8k + 82.2k), +23%, within a third; constants unchanged.
- **Promoted:** 13 aircraft (cirrus sr20/sr22/sr22t, epic e1000, pilatus pc-12-47g/pc-24, piper pa-44-180t/pa-46-350p/pa-46-600tp, textron 172s/525/525b/t206h) and 2 deviations (`faa/67B9477A212F95E1862581280060A30C.0001`, `faa/FR-SCPROPOSED-2026-20350-0000000.0001`). Post-promote build passes.
- **Held back:** `aircraft/airbus-defence-and-space-s-a/c-295.json` (F-20261115-01). The 73 helicopter new files are untouched in staged, by the user's instruction.
- **Orphans:** none relevant (step-1 dry runs listed 0).
- **Pre-existing seen:** C-295 runaway lines of 5k-10k chars in both data/ and staged (already F-20261114g-01/02); empty `references` on other lines (already ISSUES TCDS-12).
- **Check candidates:** EASA `regulation` line whose `raw_reference` holds two or more `\b9\.\d+ For modifications? ` or `\b4\.\d Certification basis` headings; `applicability` of "• For HIRF" or "• Plus for ..." on a line whose `raw_reference` starts `^\d+\.\d+ `.

### F-20261115-01 · major · tcds-lines · aircraft/airbus-defence-and-space-s-a/c-295.json (EASA.A.186 rev 8, section 9)

The re-split removes stray page-end "." tokens (an improvement) but regresses structure against data/. The `- CS 25, Amendment 17` line lost its reference `[cs-25 to CS25-17]` and is merged into a runaway with `references: []`. Staged #42 is a 5177-char runaway holding data/'s lines 39-44, including the whole 9.13 block, which was separate in data/, under the applicability "Plus for Safety". Staged #34 is the "9.11 For modification ..." block (5418 chars) with the wrong applicability "• For HIRF".
- Source: tools/out/derived/tcds_text/EASA/EASA.A.186_Issue8.txt (around line 2896 for the furniture fix); reader excerpts in the run's `findings/batch_02_diff.jsonl`.
- Suggested area: issues/easa-tcds.md (runaway/merged lines; see F-20261114g-01/02)
- Promotion: held back

### F-20261115-02 · minor · tcds-lines · aircraft/textron-aviation-inc/525b.json (A1WI Rev 34 basis d)

The last changed line's `raw_reference` has the "Cybersecurity" row label between 23.2505 and 23.2510. The label is a table group heading, not part of 23.2510. The new references are right. Low confidence; `raw_reference` itself was unchanged.
- Source: tools/out/derived/tcds_text/A1WI_Rev34.txt lines ~380-385
- Suggested area: issues/faa-tcds.md
- Promotion: promoted (pre-existing)

## promote-staged 2026-11-15 (minimal, aircraft only)

- Delta: 121 aircraft files (73 new-file, 47 basis-lines, 6 references). No documents or deviations.
- Scope per user: helicopters not promoted (73 new-file, all helicopter makers; 13 Airbus Helicopters Deutschland basis-lines). 34 fixed-wing files considered.
- Checked by script only: candidate build passes, 0 unresolved (entries 4593 -> 4693, resolved 93864 -> 94283); `checks.py` new hits. No readers dispatched, no field verification run (low-token request). Nothing was read against the source.
- Promoted: 29 aircraft files (Amdt 64+ links and EASA table changes), final build entries=4609, 0 unresolved.
- Held back (new check hits, unread): aircraft-industries-a-s/l-410-ng (runaway-line, 8456 chars), tupolev-psc/tupolev-tu-204-120ce (runaway-line), embraer-s-a/emb-550 (split-basis-line), textron-aviation-inc/525b (short-paren-line), textron-aviation-inc/680 (41 regulation-no-refs + 24 duplicate-line).
- Promoted with hits, unread: duplicate-line (525, saab-2000, galaxy, gulfstream-200), regulation-no-refs (pa-44-180, pa-46-350p, 747-8, pc-12-47e, dornier-328).
- Orphan left for user: airbus-defence-and-space-s-a/c-295.

## 2026-12-01 promote-staged (Airbus Helicopters France, new aircraft, STOPPED)

- **Delta:** 92 aircraft files would change (73 new-file, 19 basis-lines/references); no documents or deviations. Must-read for all of it was ~2.5M tokens, over the 800k hard stop, so the developer scoped this run to the 25 new files under `aircraft/airbus-helicopters/`. The other 67 files were not reviewed (including `airbus-helicopters-deutschland-gmbh/ec635-t2`, held in F-20261114h-01).
- **Scripts:** fields.py 0 field changes. Candidate build (data/ + the whole staged tree) and base build passed. New checks.py/scan_data.py hits in scope: regulation-no-refs 35, split-basis-line 7, split-amendment 2, runaway-line 1, as-above-unscoped 1, basis-column-leak 1. Readers dismissed split-basis-line, split-amendment and runaway-line; they confirmed missed references or scope on 20 files.
- **Reading:** new-file 24 / 24 items (25 files, one item shared), all in full mode, no samples; not_read.tsv empty. Readers used the PDF page images where they reported doing so.
- **Cost:** estimated ~736k tokens, actual ~1,086k (13 Sonnet readers, 1 wave, 74k-89k each), +48% and over the 800k hard stop. Over a third off: `READER_OVERHEAD` / `BASE` in batches.py need raising.
- **Result:** reader severities 1 blocker, 39 major, 13 minor; 22 of 24 items had an issue.
- **Promoted:** nothing. **Held back:** all 25 files. Step 4: a confirmed new hit is a blocker for its file (20 files, mostly one cause, F-20261201-02 and -03), so blockers are systemic. The five files with no confirmed hit (sa-330-j and as-350-d, both read clean; as-332-l2, ec-225-lp, ec-155-b, with F-20261201-04, -05, -07) are held only by that stop.
- **Orphans:** none in the documents or deviations dry runs; the aircraft dry run lists airbus-defence-and-space-s-a/c-295.json (out of scope).
- **Pre-existing seen:** AS 355 NP one-column sub-items, 1529-char line and null applicability on 2.2 (ISSUES ETCDS-23); `JAR 631` with no citation or gap (ETCDS-23); H160-B leading `-` glyphs (ETCDS-23). Note: ISSUES TCDS-12 covers Part 36 lines only, so earlier runs' "already TCDS-12" for `Amdt N` lines doesn't hold.
- **Check candidates:** `applicability` ending `as above \(\d+\.\d+\) and:?$` (right-column lead-in leaked left; as-350-b3, 6 lines); `\d- \d` in `raw_reference` (identifier split at a wrapped hyphen). The missed-reference shapes below are already caught by regulation-no-refs.

### F-20261201-01 · blocker · tcds-lines · aircraft/airbus-helicopters/as-355-f1.json (EASA.R.146 rev 8)

Line #2 interleaves the two columns: "Floatation System (EFS) (removable parts P/N" is inside `raw_reference` and cut out of `applicability`. AS 355 F2 splits the same text correctly.
- Data: raw `additional requirement Floatation System (EFS) (removable parts P/N of CS 27 …`; applicability `For a/c equipped with Emergency / MPN: [223244-0 / 704A42690057])`
- Source: left `For a/c equipped with Emergency Floatation System (EFS) (removable parts P/N / MPN: […])`; right `as above (2.1) with the following additional requirement of CS 27, Amdt. 10 …` (input/TCDS/EASA/EASA.R.146_Issue8.pdf p.13)
- Suggested area: issues/easa-tcds.md (ETCDS-23 family; this model isn't listed there)
- Promotion: held back

### F-20261201-02 · major · tcds-references · 15 files: as-350-b, b1, b2, b3, ba, bb; as-355-e, f, f1, f2, n, np; ec-120-b; ec-130-b4, t2

`CS 27, Amdt. 10 …: 27.1587-b3` (EC 120 B: `27.1587-(b)(3)`) gets `references: []`. Expected cs-27, to CS27-10, 1587 (b)(3); the provision is in data/.
- Source: e.g. input/TCDS/EASA/EASA.R.008_Issue19.pdf p.4; EASA.R.508_Issue5.pdf p.4
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-03 · major · tcds-references · other regulation lines with a stated amendment and no references

The resolved basis misses them or shows an older level.
- H160-B #2-#4: `<section list> of CS-29 Amdt. 5 / 8 / 11` (EASA.R.516 p.4)
- EC 175 B #2-#6, #9: `CS 29.1309 … Amdt. 4`, 610, 1316, 1317, `29.1465 Amdt. 5`, `Appendix E Amdt.4`; 1316 and 1317 are then absent from the basis (EASA.R.150 p.4)
- AS 350 B3 #2-#4: CS 27 first issue section list, 27.561(c) Amdt. 3, CS-27 Amdt. 3 list; EC 130 T2 #2: CS 27 Amdt. 3 list (EASA.R.008 pp.32, 48)
- EC 155 B1 #3: CS 29 Amdt. 3 list (EASA.R.105 p.21)
- AS 355 N #1, NP #1: `FAR 27 Amdt. 20 included` plus Amdt. 21 lists; F, F1 #1: `FAR 27 Amdt. 16 included; …` (EASA.R.146)
- SA 341 G, SA 342 J #1: `FAR 27 … (Amdt. 27-1 to 27-4 included)` (EASA.R.125 pp.3, 7)
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-04 · major · tcds-references · as-332-l2.json #7-#10 (also ec-225-lp.json #15)

`reversion to FAR 29 Amdt. 12 for FAR 29.603` and similar are typed `other` with `references: []`, so those sections resolve only at the whole-basis FAR 29 level (29-24). EC 225 LP #15 (`Reversion to FAR 29, Amdt. 24 … 29.561 (b)(3)`) is the same shape (reader: minor, low confidence).
- Source: EASA.R.002_Issue18.pdf pp.16, 21 (confidence medium)
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-05 · major · tcds-lines · ec-225-lp.json #2

Two source paragraphs are merged: `… (F-09), see Note 7` and `For helicopters equipped with MOD 07-53048 MGB modification, see Note 8.` The MOD condition reads as scoping the CS 29.1465 requirement; it belongs to Note 8.
- Source: EASA.R.002_Issue18.pdf p.20
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-06 · major · tcds-lines · ec-130-b4.json #6

The footnote `(*) : see Note 2` is appended to the Fuel systems (E-01) exemption. `(*)` marks only JAR 27.562 and 27.785 in #5.
- Source: EASA.R.008_Issue19.pdf p.43
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-07 · major · tcds-lines · ec-155-b.json #7-#13

Section sub-headings `Reversions to FAR 29` and `Exemption from JAR 29 first issue` are stored as `applicability`; they aren't a serial or configuration scope (confidence medium).
- Source: EASA.R.105_Issue7.pdf p.16
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-08 · minor · tcds-lines · as-350-b3.json, ec-175-b.json, ec-225-lp.json

AS 350 B3 #10-#15: right-column `as above (3.2) and:` is appended to `applicability`. EC 175 B #4, #5, #9: `99A05290- 00` (part number split at a wrap). EC 225 LP #29: `(G- 02)`; #27 flattens the subscript in V_NE.
- Source: EASA.R.008_Issue19.pdf p.33; EASA.R.150_Issue12.pdf p.4; EASA.R.002_Issue18.pdf p.21
- Suggested area: issues/easa-tcds.md
- Promotion: held back

### F-20261201-09 · minor · tcds-references · citations

No citation or gap: EC 225 LP #20 (`JAR 29 App B §IV`), H160-B #21, #22 (`CS-29, Appendix B VIII …`). EC 130 B4 #5: the `JAR 27.785(*) (a),(b),(j)` gap drops the paragraphs. AS 350 B3 #10: DGAC `Complementary Condition CC 27.903 (a)` is cited as FAA 27.903(a) (low confidence). AS 355 F, F2: FAR 29 `29-45 through 29-79` unlinked (no amendment printed).
- Source: as in the reader excerpts above (EASA.R.002, R.516, R.008, R.146)
- Suggested area: issues/easa-tcds.md
- Promotion: held back

## 2026-12-02 promote-staged (aircraft, Airbus Helicopters only)

- **Scope:** the user limited this promotion to the `airbus-helicopters` and `airbus-helicopters-deutschland-gmbh` directories. The full delta was 104 aircraft files (77 new, 21 basis-lines, 12 references), 0 documents, 0 deviations, no figures. Must-read for the full delta was ~2.77M tokens, over the 800k hard stop. The Airbus Helicopters subset (40 files) was read in two passes: 24 new files (~736k est.) and 16 files (~268k est.). The remaining 64 files are untouched in staged.
- **Scripts:** fields.py 0 field changes, 0 checks. Candidate build (whole staged overlay) OK, 0 unresolved references (data/ also 0). Checked by script, not verified.
- **Reading:** 36 items read by 18 Sonnet subagents in 2 passes: 24 new-file items (all), 10 basis-lines diffs (all), 1 references diff, 1 new file in the Deutschland directory (all). Readers compared against the pdftotext copies, not the page images. Nothing was sampled.
- **Result:** 0 blocker, 6 major, ~24 minor, in 22 items. 14 items ok.
- **Promoted (35 files):** `airbus-helicopters/`: as-332-l2, as-350-b, b1, b2, b3, ba, bb, d, as-355-e, as-355-f, ec-120-b, ec-130-b4, ec-155-b, ec-155-b1, ec-175-b, ec-225-lp, h160-b, sa-330-j, sa-341-g, sa-342-j (20). `airbus-helicopters-deutschland-gmbh/`: all 15 changed or new files (bo105-a, d, ls-a-3, lsa-1; ec635-p2, t1, t2; mbb-bk117-a-1, a-3, a-4, b-1, b-2, c-1, d-3, d-3m). 21 new, 14 replaced. The 14 replacements are all fixes: merged lines split, wrong-model basis in bo105-lsa-1 corrected.
- **Held back (5 files), new files with a confirmed regulation-no-refs or runaway-line hit:** `airbus-helicopters/as-355-f1.json`, `as-355-f2.json`, `as-355-n.json`, `as-355-np.json`, `ec-130-t2.json`. These were already held in the 2026-12-01 run. Staged looks unchanged, so the cause is still F-20261201-01..03 / ETCDS-26. The source readings again confirmed them: FAR 29 Part 29-45..29-79 performance sentence and FAR 27 Amdt lists with `references: []` (f1, f2, n, np, ec-130-t2); as-355-f2 2.1 split at the semicolon; as-355-np line #1 a 1525-character runaway. as-355-f (same FAR 29 range missing, minor, no new hit) was promoted.
- **Orphans left for the user:** `airbus-defence-and-space-s-a/c-295.json` (the dry run lists 327 once the approved subset is staged; use this one from step 1). Also not touched: the 64 other changed aircraft files.
- **Cost:** estimated ~1.0M tokens (736k + 268k); actual ~1.23M subagent tokens over 18 readers (about 60-87k each; the estimate was low by about 20%, within a third, so no change to the constants), 2 waves.
- **Pre-existing seen:** `references: []` on JAR/CS lines (ec635-p2/t1/t2, ec-155-b/b1 JAR 631, bk117-d-3/d-3m deviations and emission lines, ec-175-b App E, h160-b ESF F-04/F-05; already ETCDS-26 / F-20261201-03, -09); reversion lines typed `other` (as-332-l2, ec-225-lp; already F-20261201-04); wrapped part number `99A05290- 00`, `(G- 02)` (already F-20261201-08); `27.1587-b3` read as (b)(3) (source doesn't state it, low confidence); as-350-b3 `CC 27.903` (ETCDS-24).
- **Check candidates:** `[A-Z]- \d{2,}` in `raw_reference` (letter-prefixed identifier split at a wrap: `E- 8194`, `G- 02`; the known `\d- \d` misses these); `raw_reference` starting `^- ` on EASA basis lines (see F-20261202-01); `entry_type: other` whose `raw_reference` matches `Amdt\.|CS[ -]\d+|FAR \d+` with empty `references` and `citations` (deviation and emission lines); a basis line ending `;` followed by a line that continues it (as-355-f2); paragraph strings with adjacent groups and no separator (`(d)(1)(d)(2)`, h160-b; may be the schema's convention).

### F-20261202-01 · minor · tcds-lines · bo105-ls-a-3.json, bo105-lsa-1.json (regulation, special_condition lines)

`raw_reference` now starts with `- ` where data/ had no bullet. The source prints the bullet, so this is arguably verbatim, but it is inconsistent with data/ and with other EASA files (confidence medium).
- Source: EASA.R.011 (LS A-3 section p.24; LS A-1 section 4 p.20)
- Suggested area: issues/easa-tcds.md (ETCDS-)
- Promotion: promoted

### F-20261202-02 · minor · tcds-lines · bo105-a.json, bo105-d.json, bk117 d-3, d-3m, ec635-p2/t1/t2

When the merged `See TCDSN … n/a` line was split, the `n/a` of 8.2 Emission Requirements and the `6.1 / 6.2` heading text were dropped. No emission entry remains. Noise lines are right and carry `applicability_notes`. Low impact (confidence low-medium).
- Source: EASA.R.011 #8; EASA.R.009 Issue 21; EASA.R.010 Issue 22
- Suggested area: issues/easa-tcds.md
- Promotion: promoted

### F-20261202-03 · minor · tcds-lines · bk117 d-3, d-3m, as-350-b3, ec-130-b4

The sub-bullet `Note: not applicable with Major Change E-8194` is its own `elos` line with no `applicability`, so it is detached from the CS 29.1457 ESF it qualifies. as-350-b3: ELOS #16 keeps `for a/c incorporating MOD OP-4305` in `raw_reference` with `applicability` null, where the other lines move the MOD condition into `applicability`. ec-130-b4: the `Administrative requirements (e.g. ANR) may apply.` note is its own `regulation` line with no references.
- Source: EASA.R.010 Issue 22; EASA.R.008 Issue 19
- Suggested area: issues/easa-tcds.md
- Promotion: promoted

## 2026-12-05 promote-staged (non-EASA figures only: DoD, FAA, NATO)

- **Scope:** the user asked for all figures except EASA. Staged tree cut to the 189 DoD/FAA/NATO figures and the 45 changed documents that place them (39 figure-lines, 3 layout-only, 3 markup-only, 2 metadata, 5 words; a document can have several). EASA, aircraft, deviations and other documents were not reviewed.
- **Scripts:** figcheck.py on 189 figures: 0 errors, 7 flagged (all NATO). fields.py: 2 checks (`source_url`), both unverifiable and read. Candidate build OK. New hits: figure-caption (expected, captions are printed), short-text 25 A25/B25 (figure-only appendices) and duplicate-paragraph 25-92 (text unchanged), dismissed. An ad-hoc script comparing FAA figure positions with the extracted image marks flagged exactly 25-142, 36-14, 36-24, 36-29. Checked by script, not verified.
- **Reading:** 93 items in 12 Sonnet batches (7 figure flags, 70 of 182 passing figures with the web cap raised from 4 to 16, 6 words, 5 layout-only, 3 markup-only, 2 fields), plus a duplicate reader and a reader for stacked placements against the DRS HTML (54 figure lines).
- **Call made:** blocker items were about 12% of items read, at the skill's "about 10%" stop line. Decided per file, because the FAA cause is confined to three files found by script, and the NATO one is a single file.
- **Promoted:** 41 documents, 142 figures. Build OK.
- **Held back:** faa/25/F25.json, faa/36/H36.json, faa/36/K36.json (F-20261205-01); nato/stanag-4671/333.json (F-20261205-02). 47 figures stay in staged with them.
- **Orphans left for the user:** none.
- **Cost:** estimated ~675k; actual ~1.17M subagent tokens over 14 readers (about 58-106k each; low by well over a third even allowing for the two extra readers, so recalibrate the figure-mode constants).
- **Check candidates:** a figure position in staged far from its image mark in extracted (catches `figure-moved-to-end`); a printed "FIGURE n." caption line with the next paragraph's text run onto it.

### F-20261205-01 · blocker · figure-table · 25-142 App F, 36-14/36-24 App H, 36-29 App K

Figures are collected after the end of the version's text instead of where the source prints them (25-142: a run of 32; H: 3; K: 4, about 7-11k characters late). The bodies are long unsplit lines. Likely the `figure-moved-to-end` fallback in tools/s00_common/structure.py (not confirmed from the structure report).
- Source: cached DRS HTML for each appendix; e.g. K36 `992d76f3c378abcc` belongs after "...centerline flight path reference point A." in K3.
- Suggested area: issues/ (FAA text layout)
- Promotion: held back
- Fixed 2026-12-06 for H36 only (tools 8952e74, staged, not promoted): confirmed `figure-moved-to-end`. A `Sec.` heading right after a table now counts as a heading, and reviewed `no_break` rows keep the source's second (e) in H36.3 at 36-14 and 36-24. H36's 3 figures sit where DRS prints them. 25-142 F25 and 36-29 K36 stay held (developer decision 2026-12-06): they restart labels under `Part II -` / `Section K4` headings the format can't express, now TEXT-18 (with CS-25 F25/O25). New check tools/s99_tests/figure_positions.py reports figures far from their extract mark.
- Fixed 2026-12-06 for F25 and K36 (uncommitted; FAA 25/36 restaged, not promoted): rule 7 gains `Part II - …` and lettered `Section K4` / `K6.1` headings (schema v19, docs/DATA_FORMAT.md), so the restarted `(a)…` runs have sections and the figures sit where DRS prints them (figure_positions: no `far` in FAA). Seven reviewed `break_before` rows split K36's section titles from their text, and K6.3(d)(3). Also fixes FAA C25@25-140 (Part II was nested as `(c)(a)…`) and CS-25 C25, O25 and 8 of 11 F25 versions once EASA is restaged. CS25-6/-8/-12 F25 stay flat on extraction defects (EASA-14). TEXT-18 deleted.

### F-20261205-02 · blocker (judgement) · figure-table · stanag-4671 333 (Ed1, EdB-V1)

Both PDFs print the flight-envelope figure after USAR.331(c), above the USAR.333 heading; staged places it in 333 between (b)(3) and (c). 333(d) says "see figure above", so keeping it in 333 may be intended (one reader accepted it). If so, add a reviewed override and promote. The EdB-V1 crop also has a stray "s." from 331(c); the Ed1 crop has descender slivers.
- Source: AEP-4671 EdB V1 p.56; STANAG-4671 Ed1 p.41
- Suggested area: issues/ (NATO)
- Promotion: held back
- Fixed 2026-12-06 (tools 2203829, staged, not promoted): developer decision 2026-12-05 to keep the figure in 333, since 333(d) refers to it; the figures.tsv rows' evidence records the placement as reviewed. The stray "s." and descender slivers are removed by the F-20261205-04 crop fix.

### F-20261205-03 · major · structure · mil-hdbk-516 9.3.4.1

The FIGURE 4 caption now runs onto the same line as "Standard:", which data/ started on its own line.
- Source: MIL-HDBK-516D p.549 (printed 540): "...vertical plane. / 9.3.4.1 Position lights - general. / Standard: Position lights meet the following:"
- Suggested area: issues/ (DoD)
- Promotion: promoted
- Fixed 2026-12-06 (tools 91a8782, staged, not promoted): reviewed `break_before` rows put "Standard:" (9.3.4.1) and "Method of Compliance:" (9.1.2-516d, the same fault, already promoted) back on their own lines. New scan check `caption-runon` (scripts/scan_checks.py). The general fix stays open as TEXT-17.

### F-20261205-04 · minor · figure-table · stanag-4671 U1733, 349

Slivers of the preceding text line's descenders at the top of crops; `a4501fff6d178779` also takes in a table-cell border. Figures are whole.
- Source: AEP-4671 EdB V1 p.177 and flagged pages
- Suggested area: issues/ (NATO)
- Promotion: promoted
- Fixed 2026-12-06 (tools e422419, staged, not promoted): new s00_common/figure_pixels.py whitens ink touching the crop border within the padding. 10 figures change (8 NATO: 333 x2, 349 x2, U1733 x4; 2 EASA: CS-23 I23, CS-25 O25); a Sonnet reader compared each before/after crop with its page and found only foreign marks removed.

### F-20261205-05 · minor · formula-glyphs · 23-48 App A, 36 App H (pre-existing)

Inline formula/symbol images in the DRS source have no figure line or text (23 A23: K formula, P(x) equation; H36: symbol images such as the approach angle). Reader observations, not fully checked. Also noted: the MIL-HDBK-516D 9.3.4 group intro text was not found in data or staged.
- Source: cached DRS HTML
- Suggested area: issues/
- Promotion: promoted
- Measured 2026-12-06 (parent 2a8e18e0), not fixed: 1,692 images under the 60 px figure threshold in 406 FAA versions of 141 sections, none with a figure line or text. Added to FAA-30, which needs a decision (`replace_text` rows or inline figures, a contract change). The 516D 9.3.4 intro is missing on purpose (grouping_text, DOD-3).

### F-20261205-06 · minor · figure-table · duplicate figures

11 near-duplicate clusters (0 exact, 0 across documents). Reader: most are the same figure; D.01 member 3, D.07 and D.08 differ (tiltrotor vs helicopter; NATO Ed1 has an extra bubble), so don't consolidate those.
- Regenerate: `figsimilar.py --staged tools/out/staged`
- Promotion: promoted (report only)
- Logged 2026-12-06 as PROC-20 (parent ec3c277b), not fixed: data/ plus staged now give 54 near clusters. PROC-20 lists the three that must stay separate; consolidation, if wanted, only from a reviewed list.

## 2026-12-05 TCDS review: unpublish unsuitable aircraft (promote-staged method)

- **Scope:** all 362 published aircraft files. Unsuitable = resolves to no
  provisions, or a blocker a reader found against the local TCDS (developer's
  choice, 2026-12-05).
- **Scripts:** a build of data/ gave 91 models resolving to nothing (not read).
  checks.py and scan_data.py hits were passed to the readers.
- **Reading:** the other 271 files on 102 TCDS, in 29 manufacturer-grouped
  batches, one Sonnet reader each; 9 files whose blockers were all medium
  confidence went to a second reader, who kept 7 and dropped 2 (AS 332 L2,
  Gulfstream G150: kept published). Readers mostly used pdftotext text, with
  PDF pages where needed.
- **Cost:** estimated about 1.2M subagent tokens, actual about 3.4M (30 readers).
- **Judgement calls to revisit:** a verbatim line with no `references` was not a
  blocker, even a reversion or override line, so kept models can show a later
  amendment than the TCDS requires. A category the TCDS gives but we don't
  publish was a blocker; 12 files are out for that alone (readers had rated
  it major). Basis content deferred to section notes counted as missing.
- **Result:** 150 files unpublished, 212 kept. 48 have a confirmed blocker, 91
  resolve to nothing, 15 miss a category (sets overlap).
- **How unpublished:** one row each in tools/overrides/aircraft_holds.tsv
  (reason names this run), then `promote --aircraft --delete-orphans` from a
  copy of data/aircraft without them. C-295 has no row: no current fragment
  produces it (it was already an orphan). To republish a model, fix the cause,
  delete its row, re-assemble and promote.
- **Not done:** tools test `test_da40_golden_is_the_promoted_file` now fails,
  because the DA 40 is unpublished. Kept files' major/minor findings were not
  triaged: 200 major and 48 minor reader findings (counted per model,
  all files read), full text in tools/out/tcds_review_2026-12-05/ (gitignored).


### F-20261205b-01 · blocker · tcds-references · 3A12

Unpublished: textron-aviation-inc/172r.json, textron-aviation-inc/172s.json

- 23.562(a), (b)(2), (c)(1)-(3), (c)(4) at Amdt 23-44 parsed as paragraph (c)(4) only (172r, 172s; input/TCDS/FAA/3A12_Rev89.pdf certification basis; medium)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-02 · blocker · tcds-lines · A00003SE

Unpublished: textron-aviation-inc/t240.json

- T240 basis stops after the S/N T24002049 line: Special Condition 23-160-SC, ELOS ACE-99-02 (23.807) and Exemption No. 10605 are missing (t240; input/TCDS/FAA/A00003SE_Rev27.pdf p.12; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-03 · blocker · tcds-lines · A00012NY

Unpublished: diamond-aircraft-industries-inc/da-62.json

- The last ELOS item (Policy Memorandum for Unintended Errors in 14 CFR Part 23) is merged with the separate 'Exemption:' section: Exemption No. 17927 is typed as part of an ELOS, reads as errors in a Part 23 exemption, and no exemption line exists (da-62; input/TCDS/FAA/A00012NY_Rev2.pdf p.3; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-04 · blocker · tcds-lines · A00018AT

Unpublished: honda-aircraft-company-llc/ha-420.json

- Six ELOS findings missing: ACE-15-09, -10, -11, -15, AT15774AT-A-F-1, AT16447AT-A-A-1 (only ACE-15-08 published) (ha-420; input/TCDS/FAA/A00018AT_Rev11.pdf p.6-7; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-05 · blocker · tcds-lines · A00059SE

Unpublished: epic-aircraft-llc/e1000.json

- ELOS line truncated: memo number TC11773SE-A-F-1 lost; typed as regulation (e1000; input/TCDS/FAA/A00059SE_Rev7.pdf, Equivalent Level of Safety Finding; high)
- Second ELOS (Amendment 23-62 errors, memo TC11773SE-A-F-2) is missing (e1000; input/TCDS/FAA/A00059SE_Rev7.pdf, Equivalent Level of Safety Finding; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-06 · blocker · tcds-lines · A00072CE

Unpublished: pilatus-aircraft-ltd/pc-24.json

- Item 8 (ditching) truncated after the first printed line; the demonstrated provisions 23.807 and 23.1415(a)(b) are lost (pc-24; input/TCDS/FAA/A00072CE_Rev12.pdf p.7-8; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-07 · blocker · tcds-model · A19SO

Unpublished: piper-aircraft-inc/pa-44-180t.json

- PA-44-180 optional-installation lines attributed to the PA-44-180T: tail of the Avidyne Entegra basis (23.1305 at 23-52, HIRF SC, S/N 4496174) and the G1000 NXi basis (Part 23 Amdt 64/65, S/N 4496616) (pa-44-180t; input/TCDS/FAA/A19SO_Rev23.pdf p.8-11; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-08 · blocker · tcds-references · A1WI

Unpublished: textron-aviation-inc/525b.json

- Exceptions line (23.773, 23.775, 23.807(e), 23.1309, 23.1311, 23.1419 etc. at 23-40; 23.1451/23.562 at 23-49/23-50) has no references, while the next line references all of Part 23 at 23-54: excepted sections resolve at the wrong amendment (525b; input/TCDS/FAA/A1WI_Rev34.pdf p.18; high)
- Basis stops after ELOS: the statement that 23.1311 is not complied with (addressed in SC 23-ACE-55 para 4) and the ice protection compliance line (23.1416, 23.1419) are missing (525b; input/TCDS/FAA/A1WI_Rev34.pdf p.20; medium)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-09 · blocker · tcds-model · A25SO

Unpublished: piper-aircraft-inc/pa-46-350p.json, piper-aircraft-inc/pa-46-500tp.json, piper-aircraft-inc/pa-46-600tp.json, piper-aircraft-inc/pa-46-701tp.json

- Applicability nested under the SB1195B antenna serials: Enviro Cabin, G1000 Phase III (L15-L19) are shown as limited to S/N 4636375-4636459/61/62; the NXi/LG lines also carry earlier option scopes (pa-46-350p; input/TCDS/FAA/A25SO_Rev42.pdf pp.13-14; high)
- Second half of the Avidyne Entegra list (23.561 ... 23.1305, HIRF SC) lost its applicability and is shown as basic PA-46-310P/350P basis (pa-46-350p; input/TCDS/FAA/A25SO_Rev42.pdf pp.11-12; high)
- Non-Halon fire extinguisher lines scoped as 'G1000NXi; fire extinguisher'; the source does not limit it to NXi aircraft (pa-46-350p; input/TCDS/FAA/A25SO_Rev42.pdf p.14; high)
- 23.1545/23.1563 at 23-50 and HIRF SC (end of the Avidyne/S-Tec list) have no applicability, so show as general basis (pa-46-500tp; input/TCDS/FAA/A25SO_Rev42.pdf p.15; high)
- G1000 Phase III list scoped under Enviro Cabin Pressure ('Enviro; Phase III' on first half, Enviro only on second half) (pa-46-500tp; input/TCDS/FAA/A25SO_Rev42.pdf pp.15-16; high)
- Non-Halon fire extinguisher line scoped as 'G1000NXi; fire extinguisher'; source does not limit it to NXi (pa-46-500tp; input/TCDS/FAA/A25SO_Rev42.pdf p.16; high)
- Whole Part 23 to 23-62 reference ignores the stated exclusion of 23.562 and 23.573 (and, for the derivative, unaffected rules stay at original levels) (pa-46-600tp, pa-46-701tp; input/TCDS/FAA/A25SO_Rev42.pdf pp.18, 20-21; medium)
- System Software Release 7/GDL 60 list is scoped under Autothrottle too; its Amdt 23-64 tail (L78) is attributed to Autothrottle only (pa-46-600tp; input/TCDS/FAA/A25SO_Rev42.pdf p.20; high)
- ELOS memo numbers misplaced: A-P-1 and A-F-1 headers partly lost/shifted, so a finding is shown with the next finding's number (e.g. Control Forces ends 'ELOS #AT13893AT-A-A-1') (pa-46-600tp, pa-46-701tp; input/TCDS/FAA/A25SO_Rev42.pdf pp.18-21; medium)
- Model-wide items (Part 34.11, Part 36, 23.562/573 exclusion, all ELOS) are merged into or scoped under the landing-gear warning inhibit option (pa-46-701tp; input/TCDS/FAA/A25SO_Rev42.pdf pp.21; high)
- LG warning inhibit, Autothrottle, Part 34/36, exclusion and FIKI run into one line with no references (pa-46-701tp; input/TCDS/FAA/A25SO_Rev42.pdf p.21; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-10 · blocker · tcds-lines · A37CE

Unpublished: textron-aviation-inc/208.json

- Runaway line: 23.1459/23.1457 addition, the whole PT6A-140 basis (Part 36, Part 23, Part 34, SC), the G1000 S/N list and amendment N/C to 23-17 paragraphs are one special_condition line under the PT6A-114 applicability, with no references (208; input/TCDS/FAA/A37CE_Rev25.pdf p.10; high)
- SC 23-ACE-3 header and engine list prefixed onto the Part 36, Part 23, SFAR 27 and ELOS items, typed special_condition; the applicability shown is the PT6A-114/Hartzell one, not the McCauley / PT6A-114A configurations (208; input/TCDS/FAA/A37CE_Rev25.pdf p.10; high)
- G1000 additions (23-20 to 23-57) lose their G1000 S/N applicability: #11 carries the PT6A-114/Hartzell applicability, #12-25 none (208; input/TCDS/FAA/A37CE_Rev25.pdf p.10-11; high)
- "Additions for Model 208B equipped with G1000 and PT6A-140" (23.955(a)(4)(b), 23.1203(a)(1), 23.1337(a)(3) at 23-51; 23.1305(a)(4) at 23-52) are missing (208; input/TCDS/FAA/A37CE_Rev25.pdf p.11; high)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-11 · blocker · tcds-model · A60EU

Unpublished: daher-aircraft-sas/tbm-700.json

- #19-22: applicability joins the preceding heading (MOD70-0646-21/0753/0680 ENVIRO group, own basis #16-18) with the MOD70-0621-76/0665-61 heading, so Amdt 23-64/23-62, Part 34-6 and Part 36-31 lines are attributed to the ENVIRO group too (tbm-700; input/TCDS/FAA/A60EU_Rev40.pdf p.8; medium)
- Suggested area: issues/faa-tcds.md
- Promotion: unpublished

### F-20261205b-12 · blocker · tcds-lines · EASA.A.026

Unpublished: aircraft-industries-a-s/l-420.json

- Environmental Protection line lost its first requirement: 'L16/I, Part II, Chapter 10' dropped, only 'FAR Part 36' published (l-420; input/TCDS/EASA/EASA.A.026_Issue35.pdf p.44 (F.II.7); high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-13 · blocker · tcds-lines · EASA.A.027

Unpublished: zlin-aero-a-s/z-242-l.json

- Section F Note 5 certification basis amendments (FAR 23-41/23-42/23-45/23-57 and CS-23 Amdt 4 paragraphs for EASA major changes) are missing; basis line only says 'See Note 5)' (z-242-l; EASA.A.027_Issue10.pdf p.49 Note 5; medium)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-14 · blocker · tcds-lines · EASA.A.028

Unpublished: zlin-aircraft-a-s/z-143-lsi.json

- environmental basis 'FAR PART 36, App. G (Amdt. 36-20)' missing (printed beside the item 10 label, so dropped); no Part 36 reference (z-143-lsi; EASA.A.028_Issue8.pdf p.21; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-15 · blocker · tcds-lines · EASA.A.058

Unpublished: polskie-zaklady-lotnicze-sp-z-o-o/pzl-m28-05.json

- First S/N block's applicability 'for airplanes S/N AJE001-19 up to AJE002-10' is lost; its list runs into the AJE00301-and-up block in one line, whose qualifier is cut at 'AJE00301 and' (pzl-m28-05; input/TCDS/EASA/EASA.A.058_Issue12.pdf C.II p.21-22; high)
- 'for airplanes S/N AJE00301 and up for service life extension' dropped; the Amdt 48 line reads as general (pzl-m28-05; input/TCDS/EASA/EASA.A.058_Issue12.pdf C.II p.21-22; high)
- FIKI qualifier truncated to 'for airplanes with ice protection'; 'system installed, certified for FIKI, S/N AJE00301 and up' lost (pzl-m28-05; input/TCDS/EASA/EASA.A.058_Issue12.pdf C.II p.21-22; high)
- Block qualifiers 'with upgraded FDR and CVR' lost, and Air Ambulance / upgraded avionics qualifiers interleaved with section lists ('see NOTE 23.1365', '7)' lost) (pzl-m28-05; input/TCDS/EASA/EASA.A.058_Issue12.pdf C.II p.21-22; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-16 · blocker · tcds-lines · EASA.A.059

Unpublished: baykar-piaggio-aerospace-s-p-a/avanti-ii.json

- #1 merges three requirement items and drops the headings limiting them to Mod 80-1270/SB 80-0459 (ADS-B) and Mod 80-0642/SB 80-0215 (CS-23); ADS-B reads as applying to all (avanti-ii; input/TCDS/EASA/EASA.A.059_Issue19.pdf p.14; high)
- Basis is only 'As per para A.II.4 / A.II.5 / A.II.9'; the referenced Avanti requirements (RAI 223 / FAR 23 through 23-33, JAR AWO, elect-to-comply, noise) are not in this file (avanti-ii; input/TCDS/EASA/EASA.A.059_Issue19.pdf p.14; medium)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-17 · blocker · tcds-model · EASA.A.089

Unpublished: pilatus-aircraft-ltd/pc-12-47e.json

- 3.B.1/3.B.2 amendments and SCs (MSN 1720, 2001 and up) carry applicability '3.A.1 as amended by', losing the MSN restriction (#L89-L93: 23.613, 23.907(c), CS-23 Amdt 4 list, E-01, F-23) (pc-12-47e; input/TCDS/EASA/EASA.A.089_Issue11.pdf p.24; high)
- 3.B.3-3.B.6 (including ESF E-03 and 3.B.6 noise) are labelled 'not applicable for MSN1720 and subsequent', the opposite of the source: that heading covers only F-01, F-02, F-09 (pc-12-47e; input/TCDS/EASA/EASA.A.089_Issue11.pdf p.24-25; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-18 · blocker · tcds-lines · EASA.A.186

Unpublished: airbus-defence-and-space-s-a/c-295.json

- Runaway lines (#7 6k, #9 10k, #32 12.5k, #45 3.8k chars) swallow subsections, headings, reversions and many modifications' elect-to-comply lists (c-295; input/TCDS/EASA/EASA.A.186_Issue8.pdf, Section 5 4.2, 4.3, 9; high)
- #42 parsed as the whole of CS-25 Amdt 17 with no provision list; source elects only 25.1317 HIRF (in the following line) (c-295; input/TCDS/EASA/EASA.A.186_Issue8.pdf, Section 5 9.12; high)
- C-295FW-only special conditions (CRI F-05, F-06, F-25) carry applicability '5.1 Original Special Conditions part of Certification Basis' (c-295; input/TCDS/EASA/EASA.A.186_Issue8.pdf, Section 5 5 p.62; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-19 · blocker · tcds-lines · EASA.A.353

Unpublished: zlin-aircraft-a-s/z-526-afs-v.json, zlin-aircraft-a-s/z-526-afs.json

- §23.991(b) and §23.1183(a) ELOS garbled: '§ 23.1183(a) – Requirement' and 'to these reasons:' lost; the hoses sentence is merged into the 991(b) text, no 23.1183 citation (z-526-afs-v; EASA.A.353_Issue5.pdf p.89-90; high)
- §23.177 ELOS split into three lines; first is typed 'exemption' (TCDS: Exemptions None), the rest carry no citation and include the stray label 'Findings:' (z-526-afs; EASA.A.353_Issue5.pdf p.82-83; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-20 · blocker · tcds-model · EASA.A.364

Unpublished: grob-aircraft-se/g-115.json, grob-aircraft-se/g-115a.json, grob-aircraft-se/g-115b.json, grob-aircraft-se/g-115c.json, grob-aircraft-se/g-115d.json, grob-aircraft-se/g-115d2.json, grob-aircraft-se/g-115e.json

- category list incomplete: source gives Normal / Utility, data has normal only (g-115; input/TCDS/EASA/EASA.A.364_Issue4.pdf A.I item 6; high)
- category list incomplete: source gives Normal / Utility, data has utility only (g-115a, g-115b; input/TCDS/EASA/EASA.A.364_Issue4.pdf B.I item 6; high)
- category list incomplete: source gives Utility / Acrobatic (Note 8), data has utility only (g-115c; input/TCDS/EASA/EASA.A.364_Issue4.pdf D.I item 6, D.V note 8; high)
- category list incomplete: source gives Utility / Acrobatic, data has utility only (g-115d, g-115d2; input/TCDS/EASA/EASA.A.364_Issue4.pdf F.I item 6; high)
- fatigue/damage-tolerance special condition (LBA circular) is not its own entry: it became the applicability of the HIRF SC, together with 'For change no. OÄM1078-068', so the unconditional SC reads as a condition of the change-only HIRF SC (g-115e; input/TCDS/EASA/EASA.A.364_Issue4.pdf H.II item 4; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-21 · blocker · tcds-model · EASA.A.565

Unpublished: grob-aircraft-se/g-120tp-a.json

- category list incomplete: Aerobatic missing (g-120tp-a; input/TCDS/EASA/EASA.A.565_Issue4.pdf A.I item 3; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-22 · blocker · tcds-lines · EASA.A.580

Unpublished: dassault-aviation/falcon-6x.json

- #7-8: all special conditions run together into one unseparated string (17 titles in #7), identifiers B-02..MCSD-01 and B-01 lost (falcon-6x; input/TCDS/EASA/EASA.A.580_Issue4.pdf pp.6-7; high)
- #9-11: deviations and equivalent safety findings merged into run-on lines with identifiers lost; deviations typed 'other' with nothing saying they are deviations; M-OPT0131 condition reads as applying to the merged F-60/F-61 text (falcon-6x; input/TCDS/EASA/EASA.A.580_Issue4.pdf p.7; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-23 · blocker · tcds-model · EASA.A.586

Unpublished: leonardo-s-p-a-divisione-velivoli/f260f.json

- Categories are ['utility'] only; TCDS gives Utility and Acrobatic (f260f; input/TCDS/EASA/EASA.A.586_Issue3.pdf p.18; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-24 · blocker · tcds-lines · EASA.A.639

Unpublished: diamond-aircraft-industries-gmbh/da-50-c.json

- All eight special condition numbers and issue levels lost, and the eight SCs merged into one run-on line of titles (da-50-c; input/TCDS/EASA/EASA.A.639_Issue6.pdf p.5; high)
- CS-23 Amdt 4, CS-ACNS and the anti-icing-only Amdt 5 list merged into one line; 23.2005/2010 are linked as unconditional although they apply only with the factory anti-icing system (da-50-c; input/TCDS/EASA/EASA.A.639_Issue6.pdf p.4; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-25 · blocker · tcds-lines · EASA.IM.A.007

Unpublished: cirrus-design-corporation/sr20.json, cirrus-design-corporation/sr22.json, cirrus-design-corporation/sr22t.json

- A.V Note 4 basis for optional Garmin G1000/G1000NXi is missing: CS 23 Original Issue plus SCs CRI B-52, F-51 to F-54, F-5, F-6, F-7 (sr20; input/TCDS/EASA/EASA.IM.A.007_Issue19.pdf p.9-10 (A.V Note 4); high)
- A.V Note 9 amendment to the basis (CS-23 Amdt 6 23.2325, Halotron extinguisher) is missing (sr20; input/TCDS/EASA/EASA.IM.A.007_Issue19.pdf p.10 (A.V Note 9); medium)
- B.V Note 3 basis for optional Garmin G1000 is missing: CS 23 Original Issue plus SCs CRI B-52, F-51 to F-54, F-5, F-6, F-7 (sr22; input/TCDS/EASA/EASA.IM.A.007_Issue19.pdf p.16 (B.V Note 3); high)
- B.V Note 6 amendment to the basis (CS-23 Amdt 6 23.2325, Halotron extinguisher) is missing (sr22; input/TCDS/EASA/EASA.IM.A.007_Issue19.pdf p.17 (B.V Note 6); medium)
- C.V Note 6 amendment to the basis (CS-23 Amdt 6 23.2325, Halotron extinguisher) is missing (sr22t; input/TCDS/EASA/EASA.IM.A.007_Issue19.pdf p.23 (C.V Note 6); medium)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-26 · blocker · tcds-model · EASA.IM.A.022

Unpublished: diamond-aircraft-industries-inc/da-40-f.json, diamond-aircraft-industries-inc/da-40.json

- EASA entry gives category normal only; the TCDS gives Normal and Utility (da-40-f, da-40; input/TCDS/EASA/EASA.IM.A.022_Issue24.pdf, section C.I; medium)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-27 · blocker · tcds-lines · EASA.IM.A.035

Unpublished: the-boeing-company/767-300f.json

- Special condition table split off by one row: H-01's rule line 'Part 21A..., CS 25.1529 & Appendix H' is joined to INT/POL 25/7; 25/7's 'JAR 25.365' to INT/POL 25/9 (fuel tank); 25/9's 'JAR 25.963' to NPA 25B 242. Rules and citations show under the wrong items (767-300f; input/TCDS/EASA/EASA.IM.A.035_Issue11.pdf p.35; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-28 · blocker · tcds-lines · EASA.IM.A.077

Unpublished: piper-aircraft-inc/pa-46-350p.json, piper-aircraft-inc/pa-46-500tp.json, piper-aircraft-inc/pa-46-600tp.json, piper-aircraft-inc/pa-46-701tp.json, piper-aircraft-inc/pa-46r-350t.json

- Applicable CS-23 paragraph lists for the options (B.V notes 7, 9-12, 14, 15), which the basis defers to, are not in the published basis (pa-46-350p; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf pp.18-20; medium)
- Special conditions a) and b) merged: line reads 'PA-46-350P aeroplane, CRI-F01, HIRF', attaching CRI-F01 (Avidyne option) to the basic aeroplane's clause (pa-46-350p; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf p.11; medium)
- Basic-aeroplane certification basis (C.V note 6: FAR 23 amendment per paragraph) and option paragraph lists (notes 7, 11-14) are missing; lines only say 'see C.V., note 6' (pa-46-500tp; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf pp.29-31; medium)
- G1000 NXI line references the whole of CS-23 Amdt 3, but it applies installation-specific items only, with an explicit paragraph list (note 13) (pa-46-500tp; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf pp.21,31; medium)
- E.V notes 6 (amendment exceptions: 23-25, 23-45, 23-49 paragraphs), 9-11, which define the basis, are missing (pa-46-600tp; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf pp.44-45; high)
- CS23-4 whole-Part reference ignores note 6: only affected regulations are at Amdt 4, others stay at original/FAR 23 levels (pa-46-600tp; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf p.44; medium)
- F.V note 6 (CS-23 Amdt 4, 14 CFR 23 paragraphs at 23-25/43/45/49, Amdt 5/6 option items) is missing; published lines only point to it (pa-46-701tp; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf p.51; high)
- CS-23 paragraph lists for changed areas and options (D.V notes 6, 7, 9, 10) are missing (pa-46r-350t; input/TCDS/EASA/EASA.IM.A.077_Issue22.pdf pp.36-38; medium)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-29 · blocker · tcds-lines · EASA.IM.A.078

Unpublished: textron-aviation-inc/525.json, textron-aviation-inc/525a.json, textron-aviation-inc/525b.json

- Addition table garbled: section numbers lost (23.441, .443, .445, .621, .953, .959, .971, .977, .991, .997, .999, .1001, .1306, .1553, .1555, .1563, .1567 etc.), rows merged (525; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.5; high)
- Table line 6 parsed as the whole of CS-23 Amdt 2, though only listed paragraphs apply (winglets only) (525; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.5; high)
- Serial range '(525-0600 through 525-0684 and 525-0686 through 525-0701)' run onto the end of the 525-0001..0599 basis; it heads the next basis, which is left without it (525; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.3-4; high)
- Runaway line: base Part 23, all amendment-level additions, PED, EASA standard note, 525A0300-and-On engine/FADEC additions and ice protection merged into one 2342-char line with no references (525a; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.19-21; high)
- Special conditions table garbled: CRI numbers (A-06, B-01..B-03, E-01, F-01..F-06, B-52, F-93) lost and separate SCs merged into run-on lines (525b; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.32; high)
- ELOS table collapsed into one line with all CRI numbers (E-02, D-01..D-05, F-08) lost (525b; input/TCDS/EASA/EASA.IM.A.078_Issue19.pdf p.33; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-30 · blocker · tcds-lines · EASA.IM.A.114

Unpublished: beriev-aircraft-company/beriev-be-200es-e.json

- #2 Russian Aviation Regulations Part 25 (primary certification basis) parsed as FAA Part 25 to Amdt 25-4 (beriev-be-200es-e; input/TCDS/EASA/EASA.IM.A.114_Issue3.pdf p.4; high)
- #29 runaway line swallows all of 3.1.3.2 General Experience (about 30 SCs), typed regulation, under the 3.1.3.1 applicability; E-02/E-03/E-04 titles detached from their numbers (beriev-be-200es-e; input/TCDS/EASA/EASA.IM.A.114_Issue3.pdf pp.5-6; high)
- #20/#21 garbled: F-11 has no title and F-12 reads as 'Marine Equipment'; E-05's CRI moved onto F-12 (beriev-be-200es-e; input/TCDS/EASA/EASA.IM.A.114_Issue3.pdf p.5; high)
- #34-#41 ECR C-02/C-05/C-08 numbers detached from titles and titles shifted onto the wrong lines (beriev-be-200es-e; input/TCDS/EASA/EASA.IM.A.114_Issue3.pdf p.7; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-31 · blocker · tcds-lines · EASA.IM.A.196

Unpublished: the-boeing-company/boeing-747-8.json, the-boeing-company/boeing-747-8f.json

- Basis truncated after 'Airframe - Fuselage: 25.365(e)(2) Pressurized cabin ... CFR 25-54', the first page or so of reversion table 4.1. Missing: all remaining reversions (doors, landing gear, loads, systems, flight deck, APU, etc.), 4.2 Special Conditions, 4.3 ESFs, 4.4 Exemptions, 4.5 Elect to Comply, 4.6 AWO, 4.7 Environmental (boeing-747-8, boeing-747-8f; input/TCDS/EASA/EASA.IM.A.196_Issue19.pdf pp.47 onward (Section 7); high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-32 · blocker · tcds-lines · EASA.IM.A.352

Unpublished: honda-aircraft-company-llc/ha-420.json

- Whole 'EASA Airworthiness Requirements' section missing: CS 23 Amdt 4, CS-ACNS, CS-FCD, CS-MMEL, CS 25 Appendix Q Amdt 21 (ha-420; input/TCDS/EASA/EASA.IM.A.352_Issue10.pdf p.4; high)
- EASA special conditions merged into three run-on lines with all identifiers (B-01 ... O-01) lost (ha-420; input/TCDS/EASA/EASA.IM.A.352_Issue10.pdf p.4; high)
- Equivalent Safety Findings merged into one line; identifiers B-56...G-101 and AT16447AT-A-A-1 lost, 'FAA:' split dropped so the FAA finding is indistinct (ha-420; input/TCDS/EASA/EASA.IM.A.352_Issue10.pdf p.5; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-33 · blocker · tcds-lines · EASA.IM.A.526

Unpublished: embraer-s-a/emb-550.json

- Basis truncated after SC F-15: Deviations Dev D-11 and D-20 are missing (emb-550; input/TCDS/EASA/EASA.IM.A.526_Issue12.pdf Section 1 II.7; high)
- All EMB-550 Equivalent Safety Findings missing (D-18, D-32, D-33, E-02, E-10, E-11, E-12, E-13, F-30, F-49) (emb-550; input/TCDS/EASA/EASA.IM.A.526_Issue12.pdf Section 1 II.8; high)
- Environmental standards missing (CS 34 initial and Amdt 2, CS 36 Amdt 2 and Amdt 4) (emb-550; input/TCDS/EASA/EASA.IM.A.526_Issue12.pdf Section 1 II.9; high)
- Suggested area: issues/easa-tcds.md
- Promotion: unpublished

### F-20261205b-34 · blocker · tcds-model · category list incomplete

Only part of the TCDS's categories published. Besides those in the findings above (Grob G 115, F260F, DA 40, G 120TP-A):

- polskie-zaklady-lotnicze-sp-z-o-o/pzl-m18.json
- polskie-zaklady-lotnicze-sp-z-o-o/pzl-m18a.json
- polskie-zaklady-lotnicze-sp-z-o-o/pzl-m18b.json
- zlin-aero-a-s/z-142-c.json
- zlin-aero-a-s/z-142.json
- zlin-aero-a-s/z-242-l.json
- zlin-aero-a-s/z-42-m.json
- zlin-aero-a-s/z-42-mu.json
- zlin-aero-a-s/z-42.json
- zlin-aircraft-a-s/z-143-l.json
- zlin-aircraft-a-s/z-143-lsi.json
- zlin-aircraft-a-s/z-43.json
- zlin-aircraft-a-s/z-526-afs.json
- zlin-aircraft-a-s/z-726-k.json
- zlin-aircraft-a-s/z-726.json
- Suggested area: issues/easa-tcds.md (ETCDS-17 is related)
- Promotion: unpublished

### F-20261205b-35 · major · tcds-references · 91 models resolve to no provisions

No basis line yields a provision (see ISSUES TCDS-13, ETCDS-26). Unpublished:

- air-tractor-inc: at-504
- airbus-defence-and-space-gmbh: bolkow-bo-209-monsun, bolkow-bo-209-s, siat-223-a1, siat-223-k1, siat-223-v
- airbus-defence-and-space-s-a: c-212-cf, c-212-de, c-212-df, cn-235-100, cn-235-200, cn-235-300, cn-235
- airbus-helicopters-deutschland-gmbh: bo105-d, ec635-t1
- aircraft-industries-a-s: l-410-ng, l-410-uvp-e9
- aviat-aircraft-inc: a-1, a-1a, a-1b, a-1c-180
- bae-systems-operations-ltd: atp
- baykar-piaggio-aerospace-s-p-a: avanti-ii
- beriev-aircraft-company: be-103
- britten-norman-aerospace-ltd: bn2t-4r, bn2t-4s
- c-e-a-p-r: atl-l, atl-s, atl, r-3000-100, r-3000-120-d, r-3000-160-s, r-3000-160, r-3000-180, r3000-120, r3000-140
- deutsche-aircraft-gmbh: dornier-328-100, dornier-328-300
- diamond-aircraft-industries-gmbh: da-42-m
- diamond-aircraft-industries-inc: da-40-d
- embraer-s-a: emb-500, emb-505
- extra-aerobatic-aircraft-gmbh: extra-ng
- general-atomics-aerotec-systems-gmbh: dornier-228-100, dornier-228-101, dornier-228-200, dornier-228-201, dornier-228-202
- grob-aircraft-se: g-115ta
- gulfstream-aerospace-corporation: gviii-g700, gviii-g800
- irkut-corporation-jsc: rrj-95b
- leonardo-s-p-a-divisione-velivoli: c-27j, f260c, f260d, f260e, s205-22-r, s208, s208a, sf260tp
- oma-sud-spa: skycar
- piper-aircraft-inc: pa-28-181-archer-iii, pa-32-301ft-piper-6x, pa-32-301xtc-piper-6xt, pa-32r-301-saratoga-ii-hp, pa-32r-301t-saratoga-ii-tc, pa-34-220t, pa-44-180-seminole, pa-44-180t-turbo-seminole, pa-46-310p
- saab-ab: saab-2000, saab-340b, saab-sf340a
- textron-aviation-inc: 510, 680, 700, 750-citation-x, g36-bonanza, g58-baron
- the-boeing-company: 300, 717-200, 767-400er, md-90-30
- tupolev-psc: tupolev-tu-204-120ce
- zlin-aircraft-a-s: z-50-l, z-50-la, z-50-ls, z-50-lx, z-50-m, z-526-f, z-526-l
- Promotion: unpublished

## 2026-12-06 promote-staged (EASA figures only: CS-23, CS-25, CS-29)

- **Scope:** the user limited the run to EASA figures: the 20 staged EASA document files whose figure lines differ from data/, plus `figures/easa/`. Everything else staged (aircraft, other documents, DoD/FAA/NATO figures) was not reviewed.
- **Delta (scoped):** figure-lines 12, words 12, markup-lost 3, versions-added 2, versions-removed 2, metadata 1, layout-only 1 (a file can have several).
- **Result:** 17 files and 95 figures promoted. Held back: cs-25/F25 (F-20261206-01, -02), cs-25/O25 (F-20261206-03), cs-23/1443 (F-20261206-04).
- **Versions removed:** 331 and 333 CS25-21 differed from CS25-18 only by figure labels read as text; with the figure cut out they are identical (checked by script).
- **Scripts:** fields.py `title_at_revision 1 ok`. figcheck: 287 figures, 273 ok, 14 flag, 0 error. build.py passes, zero unresolved.
- **Reading:** field-sample 1/1, figure-flag 14/14, figure-sample 36/273, layout-only 4/4, versions-added 4/4, words 27/27; 8 near-duplicate clusters. 237 passing figures were not read.
- **Cost:** estimated 925k, actual about 1,567k (+69%); 17 Sonnet readers, 2 waves. Diff and full batches ran about 1.5-2x their estimates; figure batches 75k-94k against 59k (BASE["figure"] raised to 3.7k; diff/full not changed).
- **Orphans:** none listed for the approved files; the scoped tree can't list orphans.
- **Check candidates:** figure bbox reaching the page footer band (CS25 App F p.43 of the appendix; CS23-0 p.165); fewer figure lines than "FIGURE n" captions (CS25-27 App C).

### F-20261206-01 · blocker · figure-table · documents/easa/cs-25/F25.json (all figure-bearing versions)

All 31 figure lines are stacked after Part VII at the end of the appendix, while their captions stay mid-text (CS25-6, -8, -11, -12, -17, -18, -19 read).
- Source: figures printed inside Parts II-VII, e.g. input/Regs/EASA/CS-25/CS25-8.pdf
- Suggested area: issues/text-layout.md (TEXT-18)
- Resolution (2026-12-06, re-staged, not promoted): fixed by the column, Part-head and figure rules in tools (figures stay near their marks). Readers: figures in place at CS25-0/-2/-4/-8/-11/-12/-17/-18/-19/-27. CS25-6 stays flat (no Part III heading in its source) with two figures off: EASA-14.
- Promotion: held back

### F-20261206-02 · blocker · boundary · documents/easa/cs-25/F25.json CS25-18, CS25-19

New content: two-column Part VI (f)(5)-(h) interleaved; Part IV (f)(1)-(2) formulas scrambled. Also major: Part IV running head taken as text, captions run into text, appendix flat, page footer inside the Part VII Figure 6 crop (CS25-8 to -19), and CS25-8's Table 1 makes the rest read as paragraph (4).
- Source: input/Regs/EASA/CS-25/CS25-18.pdf, CS25-19.pdf
- Suggested area: issues/text-layout.md
- Resolution (2026-12-06, re-staged, not promoted): Part VI order, the single Part IV heading, footers out of text and crops, and Table 1 depth are fixed (reader on CS25-18/-19). Left: Part IV formulas (TEXT-11); Part VI/VII headings keep their intro on the line and the TABLE 1 caption ends (e)(3) (TEXT-16).
- Promotion: held back

### F-20261206-03 · blocker · structure · documents/easa/cs-25/O25.json CS25-16, -17, -18

Staged CS25-16 has 7 line breaks (figure lines only) against 60 in data/. New CS25-17/-18 are flat, figures at the end, captions run into text. Part II (c) heading is word-scrambled (pre-existing in data/ CS25-16).
- Data: `certified CS 25.1420(a)(3). in accordance with CS 25.1420(a)(2) or`
- Source: `certified in accordance with CS 25.1420(a)(2) or CS 25.1420(a)(3).` (CS25-17.pdf p.299)
- Suggested area: issues/text-layout.md (TEXT-18)
- Resolution (2026-12-06, re-staged, not promoted): CS25-16 has its 64 paragraph starts again; Part II (c) reads as the PDF; 7 figures in place. Left: `(iii) … (3) Approach ice` on one line at CS25-17/-18 and glued headings (TEXT-16).
- Promotion: held back

### F-20261206-04 · major · figure-table · documents/easa/cs-23/1443.json CS23-0

Figure e9281415c02fcc66 crop cuts off the axis label "Thousands of Feet", left as a stray text line.
- Source: input/Regs/EASA/CS-23/CS23-0.pdf p.130
- Resolution (2026-12-06, re-staged, not promoted): the crop now holds "Thousands of Feet" at CS23-0 to -3, and the letter-spaced "T housands of F eet" at CS23-4 (reader checked CS23-0).
- Promotion: held back

### F-20261206-05 · major · structure · documents/easa/cs-25/K25.json CS25-0

The new table is a net fix (columns no longer interleaved) but loses the (1)-(3) list line breaks data/ had, and stacks source sub-rows into single cells.
- Resolution (2026-12-06, re-staged, not promoted): K25's sub-rows are now separate rows (`_stacked_rows`), read against CS25-0; also fixes L25, 1391, 1395, 1435, 1453, 397(c) aileron rows. Remaining one-cell tables: EASA-17.
- Promotion: promoted

### F-20261206-06 · major · figure-table · documents/easa/cs-25/C25.json CS25-27

Figures 1, 2 and 4 are still absent; only their captions are there.
- Source: CS25-27.pdf p.1157, 1158, 1160
- Resolution (2026-12-06, re-staged, not promoted): Figures 1, 2 and 4 are kept (logos are now told apart by PDF image object). With them, CS25-27's words equal CS25-16's (reader), so no CS25-27 version is staged; promote removes data/'s. Whether redrawn artwork alone should make a version: EASA-30.
- Promotion: promoted (pre-existing)

### F-20261206-07 · minor · furniture · documents/easa/cs-23/I23.json CS23-0

Figure 837a759ae679000d includes the page footer "1–App I–1". Promoted because it replaces TEXT MISSING.
- Resolution (2026-12-06, re-staged, not promoted): the crop stops at the picture; the footer is page furniture (reader).
- Promotion: promoted

### F-20261206-08 · minor · ocr · documents/easa/cs-29/C29.json CS29-0

Broken words ("cont inuous", "m aximum i cing"); same count in the previous data/.
- Resolution (2026-12-06): not fixable from geometry; recorded as EASA-28 (CS29-0/-1 split words throughout).
- Promotion: promoted (pre-existing)

### F-20261206-09 · minor · figure-table · near-duplicate figures

429 figures compared: 49 near clusters, 0 exact, 6 spanning documents. Reader on 8 clusters: 7 same figure; D.05 mixed (easa/cs-23/dd79e970843c694e and nato/stanag-4671/64355014ce83ee94 are redraws). D.02 images carry issuer-specific captions.
- Regenerate: `figsimilar.py --staged tools/out/staged --items <file>`
- Resolution (2026-12-06): not consolidated, per the brief; recorded under PROC-20 with the clusters to keep apart.
- Promotion: n/a
