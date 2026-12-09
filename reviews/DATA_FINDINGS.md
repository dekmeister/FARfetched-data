# Data findings log

Inbox of data problems found by the `promote-staged` and `audit-data` skills,
waiting for triage. Triage moves each entry into `issues/<area>.md` (or a
GitHub issue), fixes it, or dismisses it, then deletes the entry here. Each
finding is a lead read by a subagent against the local source copy; confirm it
against the source before acting. Delete this file when it is empty.

## 2026-12-07 promote-staged (regulations only, CAR left out)

- **Scope:** the user limited the run to regulations (no aircraft), then to everything but CAR. 13 files: EASA CS-25/27, FAA 23/27/36, NATO STANAG 4671, plus their figures. Aircraft and deviations not run (deviations: no changes).
- **Not run:** CAA CAR 3 and CAB CAR 3 reissue (145 files, about 1.6M tokens of must-read). Next: plan them in a new run.
- **Promoted:** `nato/stanag-4671/349.json`, `AppG.json`, `figures/nato/stanag-4671/_figures.json`.
- **Held back:**
  - `easa/cs-25/143.json`: loses V2/VFTO/VREF subscripts that data/ has (already ISSUES EASA-17: fixed in tools, not re-extracted).
  - `easa/cs-25/1093.json`: drops CS25-27 and its title (already ISSUES EASA-32).
  - `easa/cs-25/F25.json`: figures misplaced at CS25-6 (already ISSUES EASA-14); new version CS25-19 (F-20261207-03).
  - `easa/cs-25/O25.json`: confirmed label gap at CS25-17/-18 (already ISSUES TEXT, "EASA appendices restructured").
  - `easa/cs-27/C27.json`: wrapped cell read as a paragraph (already ISSUES EASA-17).
  - All `faa/` files and figures: the staged FAA tree was re-written at 21:27, during the run (FAA-30 symbol work, uncommitted), so what was read is no longer what is staged.
- **SAFE figure orphans deleted:** `data/figures/nato/stanag-4671/a8107154bbc5bb07.png`, `e754f3dac4e03015.png`. `build.py --check` then passed.
- **Orphans left for the user:** `data/documents/cab/car-3-reissue/86a.json` (a TEXT MISSING stub that staged replaces with `87.json`; delete it when CAR is promoted).
- **Scripts:** fields.py (all regulations, CAR included): `provenance 89 unverifiable, effective_date 14 unverifiable, canonical_title 1 unverifiable, title_at_revision 11 flag, 5 ok`. figcheck.py: 494 figures, 8 `placement` and 3 `text-crosses-edge` flags, 0 errors. Not read: `faa/36/H36.json` (layout-only, not sampled).
- **CAR-16 (resolution drop), traced by script:** 71782 → 71526 comes from sections the staged tree now records as rescinded (CAR 3 §§ 3.265-3.282 less some, 3.319, 3.320, 3.365, 3.366, 3.705; reissue § 3.684), partly offset by new §§ 3.80, 3.84a, 3.85a, 3.87. The rescissions were not read against the source.
- **Reading:** field-flag 11/11, figure-flag 8/8, figure-sample 6/203, layout-only 6/13, versions-added 4/4, words 18/18; plus 8 duplicate-figure clusters.
- **Cost:** estimated 465k (over the 400k budget, under the hard stop); actual about 857k, 6 readers, 1 wave. More than a third over (PROC-22).
- **Pre-existing seen:** F25 Part III (g)/(h) run-in, Part VI/VII headings, TABLE 1 caption, O25 captions (already ISSUES TEXT); F25 Kh/HRR formulas, J36 formulas (TEXT-11, FAA-30); CS25-6 figure placement and running header (EASA-14); clipped caption edges (EASA-33); NATO G.3 heading run-in (NATO-8); A36@36-24/26 run-together layout (FAA-23); duplicate figures: 39 near clusters, 0 exact, 17 spanning documents, the 8 sampled all the same drawing (PROC-20; regenerate with `figsimilar.py --staged tools/out/staged`).
- **Check candidates:** inline `(g) Heading (1) ` mid-line; stray `Appendix X (continued`; `Figure N –`/`TABLE N.—` caption at a prose line end; manifest "amended" row whose text equals the previous version; V-speed without subscript in a table cell `\bV(2|FTO|REF)\b`; footnote mark before its value `\| \(\d\) V_\{`; `Part <roman> –` heading holding a sentence; DRS Symbol-font letters read as Latin; DRS `<u>&gt;</u>` read as `>`.

### F-20261207-05 · minor · other · easa/cs-25/F25.json (staged, held)

Line-wrap hyphens left inside words: `thermo-couples`, `igni-tion`, `Chromel- Alumel`, `¼- inch`.
- Source: input/Regs/EASA/CS-25/CS25-18.pdf, Appendix F
- Suggested area: issues/easa-cs.md (EASA-)
- Promotion: held back

## 2026-12-09 promote-staged (stopped at step 2b, nothing promoted)

- **Scope:** whole staged tree, 479 files that would change (205 new aircraft, 1 aircraft basis-lines, 5 new documents, 64 versions-added, 4 versions-removed, 206 words, 72 metadata, 4 layout-only, 1 markup-lost, 1 fields-only, 1 figure-lines).
- **Result:** the candidate (data/ with staged overlaid) fails to build, so nothing was promoted and no readers were dispatched (0 tokens). `build.py` on data/ alone builds.
- **Scripts run:** delta.py, dry runs, fields.py (`title_at_revision 11 flag / 5 ok`, `provenance 88` / `effective_date 14` / `canonical_title 1` unverifiable), figcheck.py (494 figures, 8 `placement` and 3 `text-crosses-edge` flags, 0 errors; these are the same counts as on 2026-12-07), checks.py (732 hits) and scan_data.py (346 hits). Checked by script only; none of it was read.
- **Orphans left for the user:** not classified (run stopped before step 5).
- **Next:** fix the blocker in the pipeline or overrides, re-stage, re-run.

### F-20261209-01 · blocker · references · aircraft/leonardo-s-p-a/a109e.json (staged, new)

The candidate build fails with one error: `a109e.json EASA.R.005 line 4: ref 604 resolves 401 to a revision that deleted it`. The staged A109E TCB (EASA.R.005 rev 26) cites a provision (ref 604, in the FAR 27 / JAR 29 basis lines around display_order 5) whose resolved revision (401) is a deletion. The paragraph the TCDS cites is probably resolved to the wrong revision, or the deletion record is wrong (possibly from the CAR-16 rescission handling or the EASA stated-amendment work).
- Source: not yet read against input/; `a109e.json` line 5 `raw_reference` ("27.1555 Amdt. 21; 27.1557 Amdt. 11; ...").
- Suggested area: issues/easa-tcds.md (ETCDS-)
- Promotion: held back (whole run, since the build fails)

## 2026-12-09 promote-staged follow-up: F-20261209-01 resolved

- **Cause:** the A109E TCDS (EASA.R.005 Issue 26 p.26) literally lists `27.401 Amdt. 27`. FAR 27.401 was removed at Amendment 27-27 (data/ `faa/27/401.json`, `Removed.`, 55 FR 38966), so the reference points at a deleted version and the build rejects it. Only A109E has it (checked by script across all EASA.R.005 fragments).
- **Fix:** two rows in `tools/overrides/tcds_entries.tsv` for that line (`references` without the 401 entry, and a `notes` row stating why). `raw_reference` is unchanged. Re-ran the EASA.R.005 parse and `assemble`.
- **Result:** the candidate (data/ with staged overlaid) now builds (resolved 78400, base 71782). `test_tcds_entries.py` passes. Checked by script; the rows were not re-read by a reader.
- **Next:** the staged aircraft tree was regenerated, so re-run `/promote-staged` from step 1. The override change in `tools/` is uncommitted.

- **Read against the Federal Register (later 2026-12-09):** 55 FR 38964-38966 (21 Sept 1990) removes §§27.401, 27.403, 27.413, effective 22 Oct 1990, so the TCDS entry names a section that did not exist at that amendment. The override's evidence now cites it. Open questions are tracked in ETCDS-30 (the p.38 occurrence, a corpus count, saving the FR issue under `input/`). This finding is closed.
