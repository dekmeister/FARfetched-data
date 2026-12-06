# Roadmap (ROADMAP-)

Planned data-repo work, not defects. The app's roadmap is in the FARFETCHed
repo's `ROADMAP.md`. [Index](../ISSUES.md)

### ROADMAP-2. Deviation records: FAA, TCDS links, text

**Importance:** medium · **Scope:** 6,799 deviation records; links, text, search · **Effort:** L

Schema v14 holds special conditions, ELOS/ESF, exemptions and deviations as
link-only records (`data/deviations/`, docs/DATA_FORMAT.md §Deviation file).
Emitted 2026-11-13: EASA's consulted publications (429; promoted 2026-11-14
after the stage was read, see the EASA bullets below) and, with v15, FAA DRS
records (6,370: ELOS, SC final + proposed, certification-relevant exemptions;
279 proposals linked to their final), promoted 2026-11-13. Decisions taken: a separate entity, not provisions (records are
one-off, and most are letters or scans that can't meet the text-always rule);
all FAA ELOS/SC plus exemptions that cite a certification part; EASA's
published proposals and finals only (no CRI records: no public copy and
per-project numbering); link to the regulator only (`source_url`), never serve
our downloaded copies (EASA replaces files in place, rights unclear: docs/RIGHTS.md);
CMs and ETSO deviations left out. Schema: SCHEMA_HISTORY v14, v15. Outstanding:

- **FAA leftovers.** 381 records have regulation items that aren't one section
  (`121`, `Part 23 Subpart F`, `Sec. F25.1` appendix sections, the DRS typo
  `Sec. 23.23.1061`), listed in `faa_deviations_emit_report.tsv`; appendix
  sections could be cited once the build reads appendix numbers. 113 proposals
  have no final link (no final on the docket, several, or titles that differ:
  DRS dockets are sometimes wrong). FAA Part 23 Amdt 23-64 sections (23.2xxx)
  are not in the dataset, so their citations are gaps.
- **TCDS line → record links** (`cert_basis_entry_deviations`, computed by
  identifier, verbatim line always shown). EASA: only 3 of 40 TCDS lines with a
  public-style identifier match a record (2026-11-13): the generic CS-23 SCs
  they cite (`SC-F23.1309-02`, `SC-F23.1353-02`) are not in EASA's consultation
  listing. FAA: about 240 of 461 lines name a DRS number.
- **EASA CRI lines → published proposals.** ~90 EASA publications name a
  product ("… Applicable to Boeing 787"). No publication carries the CRI label,
  so a link needs product + subject + cited section and is a reviewed override
  row with evidence, never a match.
- **Text (Phase 3)** for FAA SC finals (Federal Register HTML). Sample ~20 first.
- **Search.** Records are not in the FTS tables yet.
- **EASA numbers.** 301 of 429 records print no identifier on the listing; the
  downloaded PDFs (input/Deviations/EASA/) may. Reading them is OCR/extraction
  work, judged from a sample. Part is a number-extractor miss (readers,
  2026-11-14, promoted with `number: null`): spaced titles (`SC E23-979`,
  43885), `ref. CPTS-000364` (139399), `M-TS-0000417` (140151), labels with no
  SC/ESF prefix (`SC B-15` 5881, `SC D-43` 20196, `Deviation D-9107` 5939,
  `SC E-18` 108102, `CRI F-01` 5821); 46936 `ESF F-37` is printed `ESF F-37-9`.
- **EASA citations.** 5792 "CS29.1305(a)(25) and CS1309 (c)" cites only the
  first provision; 43904 reads the list `(a), (c), (d)` as the paragraph
  `(a)(c)(d)` beside a duplicate of the same section. EASA 19608 carries
  U+0003 (`%03`) in title and `source_url`.
- **Stage rule.** The stage of EASA records is a judgement call (a CRD counts
  as final); a second reader found every staged stage right, though first
  readers disagreed on six records (F-20261114-04). Re-run the check
  candidates before widening.
- **EASA stage leftovers.** 63 of 429 records are `proposed` by default
  (`stage_from=none` in `easa_deviations_emit_report.tsv`). A Sonnet reading
  of 24 such pages (2026-11-13) found no final and no sign a script can read
  beyond the draft-issue header, now read (`stage_from=draft`). Reviewed rows
  in `tools/overrides/easa_deviations.tsv` made 47459 and 48667 final and
  confirmed 5 proposals (tools/s00_docs/EASA_DEVIATIONS.md §Records). Still
  open: 5941 (`SC D-100 (Issue 1)` is revised but still headed "Proposed";
  left proposed) and the 46 unread `none` pages (two, 5955 and 43366, have no
  downloaded file), which stay proposed unless a reading finds a final.
  Low priority: the sample suggests the default holds.

### ROADMAP-3. More regulation sources

**Importance:** low · **Scope:** new issuers and JAR · **Effort:** L

Non-FAA issuers beyond EASA (TCCA, …), SFARs, and JAR (low priority).

### ROADMAP-4. Related provisions

**Importance:** medium · **Scope:** cross-document relations, all issuers · **Effort:** L

- Published relations: schema v17 holds tables an issuer printed
  (`data/relations/`, docs/DATA_FORMAT.md §Relation file). Loaded: the FAA's
  Part 23 Amdt 23-64 former-to-new table (tools/s00_docs/FAA_XREF.md). Still
  to load: the CS-23 Amdt 5 equivalent, FAA/EASA SSD lists (a new `kind`), the
  1965 CAR 3 to Part 23 recodification, MIL-HDBK-516 merges and splits, 516B's
  14 CFR lines, DOD-2 and NATO-3. Per source, locate it and confirm its form
  before designing around it. The relation kinds differ: renumbered, merged,
  split and removed ("became", for the 23-64 table, CS-23 Amdt 5 and the 1965
  recodification), against SSD "differs significantly" lists, which are nearly
  the opposite of equivalence and need their own `kind`, never `succession`.
  A source names one revision per side (an SSD list holds for one pair of
  amendment levels); rows keep the printed cells; dangling targets are
  `to_gaps`, not rows. Each source needs a docs/RIGHTS.md entry (the Federal
  Register is a US Government work; the SSD lists and EASA's table need
  checking), and a source file in `input/` extracted by the pipeline, never a
  hand-typed table (tools/s00_docs/FAA_XREF.md is the model). The 1965 source
  is a derivation/distribution table with its recodification rule. The full
  lineage view (D in the design handoff, `design/farfetched-frontend-handoff/
  docs/views/D-lineage.md` in the app repo) is a later task. The computed half
  is `provision_similarity` (v5).
- Reviewed "related references" on TCDS entries. Schema v11 holds what ELOS,
  special condition and exemption lines cite, as computed citations. A reviewed
  statement that a deviation applies to a section remains open.
- Identifier pages (one page per FAA special condition or ELOS memo number).
  Not built: on 2026-11-10 none of about 131 FAA identifiers appeared on two FAA
  TCDS, so a page would only repeat one TCDS. Revisit as FAA coverage grows. EASA
  CRI and ESF labels are numbered per project and must never be joined across
  TCDS.
- Citation reading leaves some real citations unlinked or partial, always with
  the verbatim line shown: shorthand lists (`CS 23.1301, .1309`, EASA.IM.A.502),
  paragraph lists split by a table column (`(c)(2), and 2017: (c)(5)`, A00072CE),
  JAR citations until JAR is ingested (ROADMAP-3), and EASA's section-bearing
  identifiers (`SC-F23.1309-02`).
- Merges and splits between editions. Schema v7 records each key's history
  but not that two keys became one. MIL-HDBK-516 cases: 516C §14 → 516D §4.4,
  §10 → §11, §18 → §9, 8.7 → new §10. Evidence: the 516B Appendix A.3 table,
  the 516D foreword ¶3, the `renumber_candidate` report (DOD-7); NATO-5.
- Cross-document links from 516B's `FAA Doc: 14CFR references` lines, the
  516/516A appendix table (DOD-2) and STANAG 4671 Annex C (NATO-3).

### ROADMAP-5. Structured serial applicability

**Importance:** medium · **Scope:** applicability on all TCDS lines · **Effort:** L

Today `applicability` is verbatim (schema review Q-04). Bears on TCDS-1.

### ROADMAP-6. Deferred schema items

**Importance:** low · **Scope:** 4 deferred schema items · **Effort:** M

From the 2026-10-31 schema review:

- `document_revisions.cancelled_on`.
- `provisions.parent_id` (until a hierarchical document arrives).
- Per-TCDS files (F-24/Q-06). "Decide before a second model on an existing
  TCDS" has now happened: 3A12 models share a TCDS, kept consistent by the
  build's metadata check.
- `drs_guid` as a field (only in `_diag` today).

### ROADMAP-7. Find the official DRS API Technical Documentation PDF

**Importance:** low · **Scope:** 1 document · **Effort:** S

The alfId is in `tools/s00_docs/FAA_DRS.md` §3.5. If found, it supersedes the
reverse-engineered notes.

### ROADMAP-8. CI and releases

**Importance:** medium · **Scope:** CI and releases, never run · **Effort:** S

The workflows exist (`.github/workflows/`, README §Publishing) but have never run
on GitHub.

**To close:** push `main`, push a `data-*-test` tag, fetch the pre-release with the
app's `scripts/fetch_db.py --url` (also from NFSN), then publish a first full
release when the maintainer judges the data ready.

### ROADMAP-9. Widen EASA TCDS coverage

**Importance:** medium · **Scope:** noise TCDS · **Effort:** L

The parser, coverage and cross-regulator assemble cover CS-23/25 aeroplanes
and, since 2026-11-14, CS-27/29 rotorcraft (open gaps: ETCDS-). Next:
downloading the noise TCDS (TCDSN), recorded today only in the catalogue's
`noise_*` columns.

### ROADMAP-10. Rotorcraft on the aircraft side

**Importance:** medium · **Scope:** FAA rotorcraft TCDS (none selected) · **Effort:** L

14 CFR 27 and 29 are ingested (1,267 versions). EASA rotorcraft TCDS are
staged since 2026-11-14 (ROADMAP-9), but no FAA rotorcraft TCDS is in
`faa_tcds_selection.tsv`, so no aircraft cites 14 CFR 27 / 29 through an FAA
TCDS. Staging FAA rotorcraft TCDS would put that data to use.

### ROADMAP-11. Decide whether FAA policy documents belong with the deviations

**Importance:** low · **Scope:** about 400 FAA policy documents · **Effort:** M

DRS doc type `AIR_POLICY` ("AIR Policy Statements, Memos and Deviations", 337
Current rows on 2026-11-10) and its siblings `POLICY` (23), `AVP_POLICY` (1) and
`FS_POLICY` (42) are not catalogued by the FAA deviations pipeline
(tools/s00_docs/FAA_DEVIATIONS.md). The one row sampled, a `Deviation Memo`, was
a deviation from FAA Order 8000.95 rather than from an airworthiness rule, but
the rest haven't been surveyed and `Policy Type` has other values.

**To close:** survey `Policy Type` and the cited rules, then decide whether any
of these documents bear on a certification basis.

### ROADMAP-12. App release for contract v13–v21 and the grouping style

**Importance:** high · **Scope:** app release gate for contract v13 to v21 · **Effort:** M

The data repo is ahead of the live app. Until the FARFETCHed app is released it
must stay on a v12 database.

- `SUPPORTED_SCHEMA` → 21 (v13 manufacturer groups, v14/v15 deviations, v17
  relations, v18 figures, v19-v21 outline headings and appendix layout). The
  app's nav menu, `?manufacturer=` filter, model page and export need the group
  name and per-TCB `holder`; a legal name that is no longer a group 404s today.
  `MANUFACTURER_ALIASES = {"cessna": "textron"}` in `services/search.py` is
  curation that belongs in TCDS-20.
- Grouping style (`Subpart B — Flight`, promoted 2026-11-12): old
  `?open=<name>#g-<slug>` links stop matching (accepted). Answer GitHub #19 once
  released (FAA-32 holds the data side).
- Deviation records: pages for `deviations` and "deviations against this section".
- When AIRBUS S.A.S. (EASA.A.004, A330) is staged it joins the Airbus lookalike
  group and needs a `manufacturer_groups.tsv` row; assemble stops until it has
  one (ETCDS-16).

**To close:** release the app against the DB, then reply to the reader.

### ROADMAP-13. Staged work waiting for promotion

**Importance:** high · **Scope:** 5 EASA documents + 188 figures, 2 NATO, 2 FAA files, 205 aircraft · **Effort:** M

`tools/out/staged` differs from `data/` as of 2026-12-06 in the places below.
Each needs a `promote-staged` run (read budget, then promote), after the
user commits the tools changes.

- **EASA CS-25/27 files held on 2026-12-06 (the rest of EASA, 169 files, was
  promoted that day):** `cs-25/F25.json` (figures between a run-in heading and
  its body in CS25-6, caption numbers removed in CS25-11, Part III (g)/(h) run
  onto (f)(7) in CS25-19: F-20261206e-01; TEXT-16, EASA-14), `cs-25/143.json`
  (the new (h) table lost its `V_{2}`, `V_{FTO}`, `V_{REF}` subscripts:
  EASA-17), `cs-25/O25.json` (TEXT-16, EASA-33), `cs-25/1093.json` (the
  collapse dropped a title change: EASA-32), `cs-27/C27.json` (a wrapped table
  cell read as a label: EASA-17), and the 188 CS-25 figures that go with F25
  and O25. Also restaged since: `nato/stanag-4671/349.json` and `AppG.json`
  (v21). Seven image files in `data/figures` have no staged counterpart (5
  EASA: `837a759a…`, `afe666bc…`, `0267c4bf…`, `0d7bfae6…`, `d5790a11…`; 2
  NATO: `a8107154…`, `e754f3da…`); delete the ones the new manifests drop,
  since the build fails on a file the manifest doesn't list.
- **Aircraft, 205 new files:** 149 are the unpublished models (TCDS-21,
  ETCDS-27 to -29), kept in staged only; about 56 are helicopters nobody has
  read (Sikorsky S-64/76/92, Bell, Leonardo, Robinson and others; the
  2026-11-14 estimate for reading them was above the 800k token stop), plus
  the five Airbus Helicopters files of ETCDS-23.
- **FAA documents held:** `faa/27/B27.json` and `faa/23/221.json` (TEXT-20).

**To close:** promote each group, or record the decision to leave it.
