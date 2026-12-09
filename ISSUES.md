# ISSUES.md

> **Outstanding items only.** When an issue is done, delete it from its area
> file in the same change that closes it; git history keeps the record. When
> an area file has no issues left, delete the file and its row below. No
> "Closed" sections, no change logs, no "fixed on" notes for finished work.

Outstanding data, pipeline and build issues for FARfetched-data and its
`tools/` sub-repo, plus the data-repo roadmap. The app's issues and roadmap
are in the FARFETCHed repo.

This page is the index. The items live in one file per area under
[issues/](issues/). Nothing listed is a known build failure unless the item
says so.

## Areas

| File | IDs | Covers |
|---|---|---|
| [issues/faa-regs.md](issues/faa-regs.md) | `FAA-` | 14 CFR Parts 23, 25, 26, 27, 29, 36: revisions, dates, missing text, extraction |
| [issues/car.md](issues/car.md) | `CAR-` | CAR 3 (CAA and CAB reissue): OCR damage |
| [issues/easa-cs.md](issues/easa-cs.md) | `EASA-` | EASA CS-23/25/27/29: extraction, titles, tables |
| [issues/dod-hdbk.md](issues/dod-hdbk.md) | `DOD-` | MIL-HDBK-516 |
| [issues/nato-usar.md](issues/nato-usar.md) | `NATO-` | STANAG 4671 / AEP-4671 (USAR) |
| [issues/faa-tcds.md](issues/faa-tcds.md) | `TCDS-` | FAA TCDS parsing and aircraft files |
| [issues/easa-tcds.md](issues/easa-tcds.md) | `ETCDS-` | EASA TCDS download, parsing and FAA links |
| [issues/text-layout.md](issues/text-layout.md) | `TEXT-` | Label-line paragraph structure, tables, formulas (all issuers) |
| [issues/build.md](issues/build.md) | `BUILD-` | The build (`build.py`, `certbuild/`) and the SQLite contract |
| [issues/tooling.md](issues/tooling.md) | `PROC-` | Pipeline tooling, caches, process |
| [issues/roadmap.md](issues/roadmap.md) | `ROADMAP-` | Planned work, not defects |

## High importance

Items marked high, with their effort (S small, M medium, L large). Everything
else is medium or low; each item carries its own rating.

| Item | Why it ranks high | Effort |
|---|---|---|
| [ROADMAP-13](issues/roadmap.md) | held EASA files, 188 figures, 205 aircraft not yet promoted | M |
| [ROADMAP-12](issues/roadmap.md) | the app can't read the current database until it is released | M |
| [TCDS-21](issues/faa-tcds.md), [ETCDS-27](issues/easa-tcds.md) | about 70 aircraft unpublished for confirmed basis errors | L |
| [ETCDS-28](issues/easa-tcds.md) | models publish one of their categories; contract decision | M |
| [ETCDS-16](issues/easa-tcds.md) | A330 and 8 more models refused: whole-CS-25 references | M |
| [TCDS-13](issues/faa-tcds.md) | 60% of aircraft regulation lines have no references | L |
| [FAA-30](issues/faa-regs.md), [TEXT-11](issues/text-layout.md) | formulas missing or scrambled in 150+ provisions (FAA symbols staged, 297 images left) | L |
| [EASA-17](issues/easa-cs.md), [EASA-28](issues/easa-cs.md) | flat tables; split words in 285 CS-29 provisions | L |
| [CAR-6](issues/car.md), [CAR-16](issues/car.md), [CAR-17](issues/car.md) | CAR 3: four CAR3-0 gaps; promote the compiled CAB versions after the resolution check | M |
| [PROC-10](issues/tooling.md), [ETCDS-1](issues/easa-tcds.md) | `input/` (irreplaceable EASA files) has no backup | S |
| [PROC-15](issues/tooling.md) | NATO and EASA reuse terms unresolved in a public repo | L |

Cross-cutting groups:

- **Flattened tables:** EASA-17, CAR-4, FAA-25 (and the format
  limits in TEXT-11).
- **Recoverable `TEXT MISSING`:** FAA-3, FAA-15, FAA-18, FAA-23, EASA-8.
- **Backups of `input/`:** PROC-10, ETCDS-1 (and the local-only
  `tools/out/tcds_review_2026-12-05/` of TCDS-22).
- **Unpublished aircraft (`aircraft_holds.tsv`):** TCDS-21, TCDS-22,
  ETCDS-27, ETCDS-28, ETCDS-29; waiting to promote: ROADMAP-13.
- **Check candidates and cost:** PROC-18, PROC-21, PROC-22.
- **Part 36 references on aircraft:** TCDS-12 (FAA), ETCDS-15 (EASA).
- **Certification-basis coverage:** BUILD-12, TCDS-13, TCDS-23, ETCDS-26, ETCDS-29,
  FAA-29.
- **Paragraph breaks and flat text:** TEXT-6, TEXT-12, TEXT-13, TEXT-16,
  TEXT-20, DOD-4, NATO-7, NATO-8.
- **Formulas and missing symbols:** TEXT-11, FAA-30, CAR-5, NATO-4.
- **Reported by site readers:** FAA-32 (GitHub #19), CAR-3 (GitHub #20),
  CAR-5 (GitHub #23), FAA-30
  (GitHub #24).
- **Found by the damage scan** (`scripts/scan_data.py`): CAR-9, CAR-14,
  FAA-30, PROC-18.

## Conventions

- **IDs are stable.** Each area numbers its own items. Use the next free
  number; never reuse or renumber an ID, so gaps are expected.
- **One item, one shape:**

  ```markdown
  ### FAA-1. Short statement of the problem

  **Importance:** high | medium | low · **Scope:** what is affected, with a
  count · **Effort:** S | M | L

  What is wrong and the evidence (file, report, PDF page, FR cite). Bullets
  where there are several cases.

  **To close:** what would resolve it, or the decision needed.
  ```

  Importance: high = wrong or missing content a reader of the app can hit,
  or a blocker for a release; medium = a real defect with a workaround or a
  narrow reach; low = cosmetic, a decision, or a watch item. Effort: S = one
  override row or a short change; M = a parser or extractor fix with a
  whole-tree check, or a day's reading; L = several of those, a contract
  change, or a source we don't have. Revise both when a count changes.

  Date an item (`2026-11-07`) only when the date matters, e.g. a count or a
  web check that can go stale.
- **Background** for an area (pipeline docs, report paths) goes in the short
  paragraph at the top of its file, not in the items.
- When an item is closed, also remove it from the cross-cutting groups above.
- `F-2026…` IDs in an item cite entries of `reviews/DATA_FINDINGS.md` that
  were triaged into it (or into the item's source of truth). The entry text
  is in git history; the file itself holds only entries not yet triaged.
- Refer to items as `ISSUES FAA-1` from other docs; link to the area file
  when a link helps.
