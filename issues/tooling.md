# Tooling and process (PROC-)

Pipeline machinery in `tools/` and the local `input/` copies.
[Index](../ISSUES.md)

### PROC-1. The DRS amendment lookup cache never expires

**Importance:** low · **Scope:** DRS lookup cache · **Effort:** S

`input/cache/drs/far_amendment/` caches hits and misses for good. A gap that
later gets a DRS document stays "none" until `--force`.

**To close:** a time limit on cached misses.

### PROC-2. The authority-only verdict trusts DRS listing fields

**Importance:** low · **Scope:** authority-only verdict · **Effort:** S

It uses `Section == "Sec. 0.0"` plus the title, not the document text. A
`Sec. 0.0` document with an unexpected title is `unrecognised`, not
declared.

**To close:** check the document text, or accept and review `unrecognised`
rows by hand.

### PROC-3. The FR cite lookup for authority-only revisions is a window heuristic

**Importance:** low · **Scope:** 2 revisions (27-39, 29-46) · **Effort:** S

−30/+7 days around the DRS date; the docket must name the designator. Zero or
several matches give no cite and an `authority_only_no_fr_cite` row. 27-39
and 29-46 have no FR `effective_on`, and DRS misprints their docket
(`FAA-19998-4390`). See also FAA-16.

**To close:** override rows for the misses, or a better lookup.

### PROC-4. FAA emit assumes designator prefix = part

**Importance:** low · **Scope:** one function · **Effort:** S

`s02_emit/faa/regs/emit.py`, `startswith(f"{part}-")`. Fine for FAA, wrong if
reused for CAR or EASA.

**To close:** generalise it if the code is ever shared.

### PROC-5. Nothing stops a test from calling the real DRS

**Importance:** low · **Scope:** test guard · **Effort:** S

Tests that call `manifest.main` must pass `--skip-drs` or patch
`far_amendment_documents`.

**To close:** a guard in `tools/s99_tests/conftest.py` that fails on a real
request.

### PROC-6. The `network calls: N` counter undercounts DRS lookups

**Importance:** low · **Scope:** a counter · **Effort:** S

One per lookup, however many pages it took.

**To close:** count requests, not lookups.

### PROC-7. `promote --dry-run` misreports and can block

**Importance:** medium · **Scope:** promote --dry-run (blocks background jobs) · **Effort:** S

It prints `WROTE` for a conflict it would accept, although nothing is written
(`s03_promote/promote.py`, conflict loop). It also asks `overwrite …? [y/N]`
per conflict and auto-skips only when stdin is closed, so with an open non-tty
stdin (a background job) it blocks forever. Workaround: `< /dev/null`.

**To close:** a dry run should neither print `WROTE` nor prompt.

### PROC-8. FAA extract is serial

**Importance:** low · **Scope:** FAA extract speed · **Effort:** M

A `ThreadPoolExecutor` with about 10 workers would give roughly 5–10× on
1,000+ row batches. The DRS JWT cookie needs a lock around refresh, or
per-worker sessions.

**To close:** implement it if batch time matters.

### PROC-9. Stale inputs in `input/`

**Importance:** low · **Scope:** 2 stale inputs · **Effort:** S

`input/parsed/` (old TCDS output, 2026-10-31) and `input/regs.csv.work`
(identical to `regs.csv`). Both untracked.

**To close:** the maintainer decides whether to remove them.

### PROC-10. `input/` is not in git and has no backup

**Importance:** high · **Scope:** all of input/ (no backup) · **Effort:** S

It holds the DRS raw copies (`input/cache/drs/far_doc/`), the govinfo FR
scans used as override evidence (`input/cache/fr/`), OCR sidecars and the EASA
TCDS (ETCDS-1). `rm -rf tools/out` is safe; losing `input/` is not (DRS pages
can change or go).

**To close:** a backup of `input/`.

### PROC-12. Complex functions still in tools

**Importance:** low · **Scope:** 27 functions, ongoing · **Effort:** L

The big files are split and the worst functions untangled (the build's
method: `compare_stages`, move-only commits, then differential tests of old
vs new on real inputs). These are still over the ratchet in `tools/ruff.toml`,
fixed when next touched:

- `s00_common/continuity.py`: walk
- `s00_common/http.py`: get
- `s01_extract/dod/hdbk/extract.py`: headings
- `s01_extract/easa/cs/discover.py`: catalogue_row, reconcile_dates
- `s01_extract/easa/cs/manifest.py`: build, parse_preamble
- `s01_extract/faa/regs/extract.py`: extract_row, run_manifest
- `s01_extract/faa/regs/manifest_ecfr.py`: flag_suspect_designators
- `s01_extract/faa/regs/overrides.py`: parse_rows
- `s01_extract/faa/regs/worklist.py`: attention_rows
- `s01_extract/nato/usar/extract.py`: parse
- `s02_emit/aircraft/assemble.py`: assemble
- `s02_emit/car/emit.py`: emit
- `s02_emit/easa/cs/emit.py`: walk, emit
- `s02_emit/easa/tcds/fields.py`: split_fields
- `s02_emit/easa/tcds/header.py`: parse_header
- `s02_emit/easa/tcds/items.py`: split_items
- `s02_emit/easa/tcds/parse.py`: parse_tcds_text, main
- `s02_emit/faa/tcds/coverage.py`: summarise
- `s02_emit/faa/tcds/classify.py`: classify
- `s02_emit/faa/tcds/header.py`: parse_header
- `s02_emit/faa/tcds/outline.py`: tokenize_paren
- `s02_emit/faa/tcds/parse.py`: model_lines, parse_tcds_text, main
- `s02_emit/faa/tcds/prose.py`: tokenize_prose
- `s02_emit/faa/tcds/sections.py`: segment_sections
- `s02_emit/faa/tcds/segments.py`: split_segments
- `s03_promote/promote.py`: main

**To close:** split each with the same method, and delete its `ruff.toml`
entry; the list only shrinks.

Left alone on purpose, not part of the above: `tools/s00_common/structure.py`
(903 lines, functions untangled, file kept whole), typing the ref and version
dicts (JSON payloads the schema already validates; a TypedDict migration touches
every emitter), lifting the duplicate TCDS catalogue helpers, merging the
DoD/NATO emitters (too small, or already diverged).

### PROC-15. Rights to NATO and EASA source text are unresolved

**Importance:** high · **Scope:** NATO and EASA source text in a public repo · **Effort:** L

The repo is public and the site is live. Terms found so far are in
[docs/RIGHTS.md](../docs/RIGHTS.md), and `data/NOTICE` separates the text from the
MIT-licensed code. NATO and EASA are unresolved: the 2019 NATO PDFs are marked
`© NATO/OTAN` with no reuse terms found, and EASA's general permission sits beside
"All rights reserved" on its Decision forms. This is a gap in what was checked, not
a finding of infringement.

**To close:** establish NATO's and EASA's terms (read them, or ask), and decide
whether the NATO text stays in `data/`. Get advice if the terms stay unclear.

### PROC-16. Versions without a `source_url`

**Importance:** medium · **Scope:** 936 CAR and 73 FAA versions without source_url · **Effort:** M

All 936 CAR versions have no `source_url` (`s02_emit/car/emit.py` sets `None`),
and 73 FAA versions have none (2026-11-13; Part 36 21, 23 17, 25 15, 27 10,
29 10), against CLAUDE.md's "include `source_url` on every version". The FAA
ones by cause:

- 45 appendices assembled from DRS subsection documents
  (`s01_extract/faa/regs/appendix.py`, `source_url=None`): there is no one
  document, though each subsection's DRS URL is known (B27@27-19 and @27-44,
  F25@25-32, H25, F36). Audit F-20261112-12.
- 28 `TEXT MISSING` rows (12 appendices, 16 sections): nothing was
  transcribed, so nothing to link.

**To close:** a stable reference for each CAR scan; for an assembled
appendix, a format decision (the first subsection's URL, a list, or the
regulator's whole-appendix page). Then decide whether the build should
enforce it.

### PROC-17. Text accuracy is only partly measured

**Importance:** medium · **Scope:** sample-based accuracy measure · **Effort:** M

The sampler and a first pilot exist (`tools/s99_tests/text_accuracy.py`, results
in [TEXT_ACCURACY.md](../tools/s00_docs/TEXT_ACCURACY.md)). The pilot read 62
versions. The CAR strata show real errors: 10 of 20 versions (CAR-7). The other
42 were compared mechanically, which cannot detect lost source words.

**To close:** read the non-OCR strata by eye or add an omission check, use a
sample large enough to give per-issuer rates, and re-measure after each major
extraction change.

### PROC-18. Known damage patterns are baselined, not fixed

**Importance:** medium · **Scope:** 3,166 baselined hits · **Effort:** L

`scripts/scan_data.py` checks every text, title and basis line for damage seen
before (README, Common commands), and `scripts/scan_data_baseline.tsv` holds the
3,166 hits in `data/` at 2099520 so that a run reports only new ones. Classes in
the baseline with no item of their own yet:

- EASA formulas with stacked-bracket glyphs (`⎛ ⎜ ⎝`) or row-order scrambles
  in 43 CS versions (`formula-glyphs`, `scrambled-equation`; see TEXT-11), and
  Word math italics (`𝑋𝑋 = 30 − 𝐴𝐴`) in 5 MIL-HDBK-516D versions.
- Private-use Symbol-font glyphs in 7 STANAG and 3 CS versions (`private-use`).
- Hyphenated line ends kept as "compart- ment" in EASA titles and texts, and
  `ex~ ceptional` in CAB, besides the CS-29 letter-spacing of EASA-11
  (`split-word`).
- CAB texts that open mid-sentence, 37 versions (`lowercase-start`), likely
  wrapped titles (as STANAG USAR.865 was, GitHub #18).
- EASA TCDS section headings read as basis lines, "3 Special Conditions: None"
  on 11 models (`basis-heading`; ETCDS-16 covers the A330 footers and list
  headers).
- `truncated-end` in 32 MIL-HDBK-516B versions whose reference lists end in a
  comma: unchecked against the PDF.

**To close:** read each class against its source; fix it (override rows or an
extractor rule) or record it as faithful, and rewrite the baseline in the same
commit. Give a class its own item when work on it starts.

### PROC-19. layout_vs_source and rebuild gaps found during TEXT-1..6

**Importance:** low · **Scope:** 2 checker and rebuild gaps · **Effort:** S

- `tools/s99_tests/layout_pdf.py` `row_starts`: when a row's leading label
  didn't align, the start falls back to the row's 2nd token, so the checker
  reports a false unlabelled break just after a label (22 items: 12 EASA,
  10 NATO, set aside as `checker-label-shift` in the TEXT-1 work).
- `s03_promote.rebuild` (via `compare_stages`) runs `faa.regs.emit` once per
  part and each run rewrites `structure_report_faa.tsv`, so only Part 36's
  report survives. Part 26 and the `23-amdt64` series aren't in its
  `FAA_PARTS`, so a rebuild doesn't cover them.

**To close:** fix both; the checker fix needs a fixture with an unaligned
leading label.

### PROC-20. Near-duplicate figures are stored once per amendment

**Importance:** low · **Scope:** 54 near-duplicate figure clusters · **Effort:** S

`.claude/skills/promote-staged/scripts/figsimilar.py` finds near-duplicate
clusters: the same chart rendered again from a later edition (a few pixels
apart, a different bbox), so it is stored as a new file. The 2026-12-05
non-EASA run found 11 clusters, all within one document (F-20261205-06). On
2026-12-06, data/ plus the staged tree give 54 near clusters, most of them
EASA CS-25 Appendix F charts repeated across amendments.

Not all of them are one figure. These must stay separate:

- 14 CFR 36 Appendix K tiltrotor figures vs Appendix H helicopter figures:
  K36 `cf2977f5d26d299f` (er08ja13.008) clustered with H36 `afe25fe3acb07099`
  and `63304197d387b5c8`; K36 `12bbe7a48934b93b` (er08ja13.009) with H36
  `a613dfb6778f8d70`.
- NATO USAR.333 flight envelope: Ed1 `a613477923af9bf2` has an extra
  `§ 333.b.3` bubble that EdB-V1 `625e6805dd7eaa38` lacks.

These are the 2026-12-05 reader's D.01 member 3, D.07 and D.08. The
mapping from those labels to ids was rebuilt from the reader's description
(tiltrotor vs helicopter, the extra bubble), because that run's cluster file
is gone.

The 2026-12-06 EASA run (F-20261206-09) compared 429 figures: 49 near
clusters, 0 exact, 6 spanning documents. A reader on 8 clusters found 7 to
be one figure each. Also keep apart: easa/cs-23 `dd79e970843c694e` and
nato/stanag-4671 `64355014ce83ee94` (cluster D.05), which are redraws, not
the same image. Cluster D.02's images carry issuer-specific captions.
The 2026-12-06 run over the staged EASA tree (430 figures, 34 near clusters, 0
exact) found one cluster spanning documents: the internal chimney, FAA F2 and
four CS-25 copies; a reader judged all 8 clusters it was sent to be the same
drawing (F-20261206e-09).
Regenerate with `figsimilar.py --staged tools/out/staged --items <file>`.

The 2026-12-06 scoped run (NATO, MIL-HDBK-516, FAA 26, 23-amdt64;
F-20261206b-05) found 4 near clusters and a reader judged each to be one
figure. Ids are rebuilt from the run's description, because its cluster file
is gone:

- D.01, flap and landing gear knob shapes: CS-23 `dd79e970843c694e`
  (CS23-0 p.73), NATO Ed1 `a362599d11abc7df`, EdB-V1 `6574c98f74b2f387`.
- D.02, powerplant knob shapes: CS-23 `ae02d03ea15352c9`, NATO Ed1
  `1f3769c475405608`, EdB-V1 `2c772662ff1078c2`.
- D.03, the 349 ΔCm formula (`a8107154bbc5bb07`, `e754f3dac4e03015`): gone
  once re-staged, because the formula is now text (NATO-4).
- D.04, the USAR.333 flight envelope, re-keyed in that run: Ed1
  `17dca450b921c7b3` (extra `§ 333.b.3` callout) and EdB-V1
  `ca2d24331cf12741` (a redraw). These replace `a613477923af9bf2` and
  `625e6805dd7eaa38` above. Keep them apart.

The earlier "redraw" call on CS-23 `dd79e970843c694e` vs NATO
`64355014ce83ee94` (D.05 above; that NATO id is now an orphan) disagrees
with D.01's "same figure". Read the pair again before any merge.

**To close:** decide whether consolidation is wanted (the build stores one
file per distinct image already; near-duplicates differ in bytes). If yes,
a reviewed list of clusters to merge, never by distance alone.

### PROC-21. Check candidates the audits logged that no script finds yet

**Importance:** medium · **Scope:** about 30 candidate checks · **Effort:** M

`scripts/scan_checks.py` and the audit-data `checks.py` cover the classes in
PROC-18. Candidates from the 2026-11-12 to 2026-12-06 runs that neither has
(each a pattern over the whole tree; confirm it isn't one already in the two
lists before writing it):

- Provision text: a version text starting `(See AMC ` with an unclosed
  parenthesis (CS23-729); a raw `§3.NN[a-z]? Title` heading inside a CAR text
  (a merged section); a version text that is a run of `3.NNN Title.` entries
  or ends in an `AUTHORITY: §§ … SOURCE:` footer; text ending `tion]` after
  `§§ N.NNN-N,` or `formula: ]` with no formula line; `USCOMM-DC-NNNN`
  tokens and the printing notice "Advise the Civil Aeronautics Board Part …";
  a lone `(N)` followed by uppercase words (a footnote read as a label);
  labels glued to the next word (`(iii)Freedom`, `(c)The`); NATO text starting
  `See AMC.` + capitalised word; an unlabelled capitalised line after a
  labelled line that ends in a full stop (TEXT-20); a figure bbox reaching
  the page footer band and a figure crop that holds only formula or
  definition text (under about 130 px, words absent from the provision text).
- TCDS lines: S/N applicability dropped (`raw_reference` with `S/N … and On`,
  `applicability` null); `[A-Z]- \d{2,}` and `\d- \d` inside `raw_reference`
  (identifier split at a wrap); `raw_reference` starting `- `; `special_condition`
  lines holding two or more `No. SC \d` or whole title runs; `other` lines
  naming `Amdt.`, `CS \d+` or `FAR \d+` with no reference or citation;
  `regulation` lines whose `raw_reference` holds two or more `\b9\.\d+ For
  modifications? ` or `4.\d Certification basis` headings; `applicability`
  ending `as above \(\d+\.\d+\) and:?$`; a `Note:` line typed `elos` with no
  applicability; an EASA TCDS whose source has an ESF/DEV section but yields
  no `elos` entries; citation paragraphs of adjacent letters `(a)(c)(d)`.
- Deviation records: EASA `number` null while the title or a download label
  prints an identifier (`SC E23-979`, `ref. CPTS-000364`, `Deviation D-9107`);
  a label suffix dropped (`ESF F-37-9` kept as `ESF F-37`); EASA `stage:
  proposed` where the detail page lists a "Final …" PDF; control characters
  in a title or `source_url`; a title naming a second provision without a part.

**To close:** write the ones that would have found a real defect, add them to
the baseline workflow of PROC-18, delete the rest from this list.

### PROC-22. promote-staged reads cost 20% to 70% more than estimated, and cannot verify provenance

**Importance:** low · **Scope:** promote-staged cost constants and provenance · **Effort:** S

Every recorded run (2026-11-13 to 2026-12-06) came in over its estimate: +63%
to +95% in the early runs, then +12% to +69% after the constants were raised
(2026-12-06 EASA figures +69%, FAA documents +21%). The skill stops at 800k
tokens, so a high estimate either blocks a run or an under-estimate lets one
overrun. `fields.py` has no verifier for `provenance` notes, so every
override row's note ("unverifiable") is a must-read; a 47-file CAR run read
37 of them. Readers mostly compare against pdftotext copies, not page images.

The 2026-12-07 change (110k batches packed by source family across modes, one
item for the same change in several versions) has not had a real run: its
constants are still the old ones.

**To close:** after the first run with scopes, recalibrate `BASE`,
`READER_OVERHEAD` and `MAX_ITEMS` in
`.claude/skills/promote-staged/scripts/packing.py` against it and the last
three runs (figure and diff/full batches separately); decide whether a provenance note
that quotes its evidence page can be checked by script.
