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

### F-20261207-01 · blocker · formula · faa/36/A36.json 36-24, 36-26 (staged, held)

Symbol-font Greek letters come through as Latin letters (63 font runs in A36.4, .6, .7, .9). Still so after the 21:27 re-stage; 36-31 is right.
- Data: `where h(d) is listed in Table A36-4`, `a(i) is the attenuation coefficient`
- Source: `η(δ)`, `α(i)` (`<font face="Symbol">`; input/cache/drs/far_doc/1E94F3336796A53B86256C5B006E2E3A.json)
- Suggested area: issues/faa-regs.md (FAA-)
- Promotion: held back

### F-20261207-02 · blocker · formula · faa/36/A36.json 36-24, 36-26 (staged, held)

Underlined `>` and `<` (≥ and ≤) lose the underline, so 4 noy-equation ranges in A36.4.7.3 and `for k > 4` in A36.3 state strict inequalities. Also dropped there with no figure line: the Step 2 slope-change condition and Step 6 average-slope equation (those two: TEXT-11).
- Data: `SPL > SPL (a)`, `for k > 4`
- Source: `SPL <u>&gt;</u> SPL(a)`, `k <u>&gt;</u> 4` (input/cache/drs/far_doc/AE1A3E0CC6AA263886256C5B006BFE26.json, A52D0B4651F5E70D86256C5B0067F6B2.json)
- Suggested area: issues/faa-regs.md (FAA-)
- Promotion: held back

### F-20261207-03 · major · wrong-revision · easa/cs-25/F25.json CS25-19 (staged, held)

Version identical to CS25-18. The Amendment 19 preamble lists Appendix H and S, not F; the manifest row "amended / change_info" appears to come from cross-references to Appendix F in new text.
- Source: input/Regs/EASA/CS-25/CS25-19.pdf p.P-1; CS25-19_change-information.pdf p.14, p.80, p.96
- Suggested area: issues/easa-cs.md (EASA-)
- Promotion: held back

### F-20261207-04 · blocker · formula · faa/27/B27.json 27-19, 27-44 (staged, held)

Both V_{YI} symbols in (c) Performance are still missing after the symbol-table re-stage.
- Data: `If differs from V_{Y} , climb performance at and with maximum continuous power`
- Source: images 0.4FC.gif and 0.1196.gif; 27-46 reads `If V_{YI} differs from V_{Y}, climb performance at V_{YI}` (input/cache/drs/far_doc/D50611059A2A0E3D852565F6007075B1.json)
- Suggested area: issues/faa-regs.md (FAA-30)
- Promotion: held back

### F-20261207-05 · minor · other · easa/cs-25/F25.json (staged, held)

Line-wrap hyphens left inside words: `thermo-couples`, `igni-tion`, `Chromel- Alumel`, `¼- inch`.
- Source: input/Regs/EASA/CS-25/CS25-18.pdf, Appendix F
- Suggested area: issues/easa-cs.md (EASA-)
- Promotion: held back

