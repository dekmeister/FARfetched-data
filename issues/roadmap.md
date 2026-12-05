# Roadmap (ROADMAP-)

Planned data-repo work, not defects. The app's roadmap is in the FARFETCHed
repo's `ROADMAP.md`. [Index](../ISSUES.md)

### ROADMAP-2. Deviation records: FAA, TCDS links, text

Schema v14 holds special conditions, ELOS/ESF, exemptions and deviations as
link-only records (`data/deviations/`, docs/DATA_FORMAT.md §Deviation file).
Emitted 2026-11-13: EASA's consulted publications (429, **held back from
promotion**, stage unreliable: see the EASA bullets below) and, with v15, FAA
DRS records (6,370: ELOS, SC final + proposed, certification-relevant
exemptions; 279 proposals linked to their final), which were promoted but not
yet committed. Decisions taken: a separate entity, not provisions (records are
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
  work, judged from a sample.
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

Non-FAA issuers beyond EASA (TCCA, …), SFARs, and JAR (low priority).

### ROADMAP-4. Related provisions

- Published relations: schema v17 holds tables an issuer printed
  (`data/relations/`, docs/DATA_FORMAT.md §Relation file). Loaded: the FAA's
  Part 23 Amdt 23-64 former-to-new table (tools/s00_docs/FAA_XREF.md). Still
  to load: the CS-23 Amdt 5 equivalent, FAA/EASA SSD lists (a new `kind`), the
  1965 CAR 3 to Part 23 recodification, MIL-HDBK-516 merges and splits, 516B's
  14 CFR lines, DOD-2 and NATO-3; notes on each in
  [reviews/PROMPT_confirmed_relations.md](../reviews/PROMPT_confirmed_relations.md).
  The computed half is `provision_similarity` (v5).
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

Today `applicability` is verbatim (schema review Q-04). Bears on TCDS-1.

### ROADMAP-6. Deferred schema items

From the 2026-10-31 schema review:

- `document_revisions.cancelled_on`.
- `provisions.parent_id` (until a hierarchical document arrives).
- Per-TCDS files (F-24/Q-06). "Decide before a second model on an existing
  TCDS" has now happened: 3A12 models share a TCDS, kept consistent by the
  build's metadata check.
- `drs_guid` as a field (only in `_diag` today).

### ROADMAP-7. Find the official DRS API Technical Documentation PDF

The alfId is in `tools/s00_docs/FAA_DRS.md` §3.5. If found, it supersedes the
reverse-engineered notes.

### ROADMAP-8. CI and releases

The workflows exist (`.github/workflows/`, README §Publishing) but have never run
on GitHub.

**To close:** push `main`, push a `data-*-test` tag, fetch the pre-release with the
app's `scripts/fetch_db.py --url` (also from NFSN), then publish a first full
release when the maintainer judges the data ready.

### ROADMAP-9. Widen EASA TCDS coverage

The parser, coverage and cross-regulator assemble cover CS-23/25 aeroplanes
and, since 2026-11-14, CS-27/29 rotorcraft (open gaps: ETCDS-). Next:
downloading the noise TCDS (TCDSN), recorded today only in the catalogue's
`noise_*` columns.

### ROADMAP-10. Rotorcraft on the aircraft side

14 CFR 27 and 29 are ingested (1,267 versions). EASA rotorcraft TCDS are
staged since 2026-11-14 (ROADMAP-9), but no FAA rotorcraft TCDS is in
`faa_tcds_selection.tsv`, so no aircraft cites 14 CFR 27 / 29 through an FAA
TCDS. Staging FAA rotorcraft TCDS would put that data to use.

### ROADMAP-11. Decide whether FAA policy documents belong with the deviations

DRS doc type `AIR_POLICY` ("AIR Policy Statements, Memos and Deviations", 337
Current rows on 2026-11-10) and its siblings `POLICY` (23), `AVP_POLICY` (1) and
`FS_POLICY` (42) are not catalogued by the FAA deviations pipeline
(tools/s00_docs/FAA_DEVIATIONS.md). The one row sampled, a `Deviation Memo`, was
a deviation from FAA Order 8000.95 rather than from an airworthiness rule, but
the rest haven't been surveyed and `Policy Type` has other values.

**To close:** survey `Policy Type` and the cited rules, then decide whether any
of these documents bear on a certification basis.

### ROADMAP-12. App release for contract v13–v15 and the grouping style

The data repo is ahead of the live app. Until the FARFETCHed app is released it
must stay on a v12 database.

- `SUPPORTED_SCHEMA` → 15 (v13 manufacturer groups, v14/v15 deviations). The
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
