# MIL-HDBK-516 (DOD-)

Pipeline `dod/hdbk`: [tools/s00_docs/DOD_HDBK.md](../tools/s00_docs/DOD_HDBK.md).
Reports: `tools/out/reports/dod_hdbk_extract_report.tsv` and
`emit_dod_hdbk_report.tsv`. Continuity decisions:
`tools/overrides/dod_hdbk.tsv`. [Index](../ISSUES.md)

### DOD-2. The 516/516A appendix cross-reference table is not ingested

**Importance:** low · **Scope:** one table (516/516A appendix) · **Effort:** M

It maps each criterion to JSSG paragraphs and 14 CFR sections (after NOTES).

**To close:** ingest it as input for cross-document links (ROADMAP-4).

### DOD-3. Section and subsection intros are not provisions

**Importance:** medium · **Scope:** 37-139 intros per edition, all editions · **Effort:** L

The section text, the "TYPICAL CERTIFICATION SOURCE DATA" lists, and 516D's
subsection intros (`4.1 Operational usage.` + several paragraphs) sit under
headings with children. They are reported `grouping_text` (37–139 per
edition) and dropped. 516D TABLE IV and XVI are in this text; they can be
read with the 516 table list (tools/s00_docs/DOD_HDBK.md §Tables) once it
is kept, and so are 516D FIGURE 5 (human coordinate system, the 9.5 intro,
p. 570) and FIGURE 6 (CS&S reference architecture, the section 15 intro,
p. 699): a `tools/overrides/figures.tsv` row can place each once its text
is kept. FIGURES 1-4 are placed (9.1.2, 9.3.4.1). The 9.3.4 intro (p. 548: the dihedral angles
L, R and A that FIGURES 3-4 show) is one of these intros; it is missing from
data on purpose, not lost (checked for F-20261205-05).

**To close:** a grouping-level text field (contract change).

### DOD-4. 516D MoC items whose numbering restarts stay flat

**Importance:** medium · **Scope:** 18 flat 516D versions; 2,144 method names in 892 versions · **Effort:** L

Under each method (Examination, Analysis, Test) the `(1)` list restarts and
continues in the next phase: 18 versions are `flat-failed` (sequence break at
(2)/(3)); 933 of 993 516D versions are structured. Two of the 18,
4.3.3-516d and 4.3.4-516d, hold tables: those go on their own lines at the
top level. Same format limit as TEXT-13.

The structured ones show it too: the method name (`Analysis.`, `Test.`,
`Inspection.`, …) ends the line before it instead of heading its list, and
a restarted `(1)` nests under the previous method's last item (6.1.11.2.1.7
@516D: `… Test.` / `  (1) Lab test`, path (1)(1)). 2,144 method names end a
line in 892 dod versions (2026-11-13). Audit F-20261112-12.

The PDF geometry confirms it: `python -m tools.s99_tests.layout_vs_source
--source dod` reports about 2,380 `depth-disagree` rows in 516D (2026-11-14),
labelled lines whose depth differs from their printed indent level. The PDF
prints every restarted list at level 1. In 17.4.1@516D, "Lab test: Verify
that at least two separate crewmember actions …" is stored at (2)(2)(1) and
printed at (1). These were left out of the TEXT-1/2 rows on purpose: no row
can produce a right layout until the format can repeat a label under one
parent.

**To close:** follows TEXT-13. Then use the `depth-disagree` rows as the check.

### DOD-5. Titles of 516-516B are first sentences

**Importance:** low · **Scope:** all titles of 516 to 516B · **Effort:** S

Those editions print no paragraph titles; `title_at_revision` is the
criterion's first sentence. A provision that lives into 516C takes its 516C
title as `canonical_title`; one deleted earlier keeps the sentence.

**To close:** accept as the documented behaviour, or decide on a different
title source.

### DOD-6. Superscripts are lost

**Importance:** low · **Scope:** 23 places in 516C/516D · **Effort:** S

The text layer gives `10-7 per flight hour` for 10⁻⁷ (23 places in
516C/516D).

**To close:** `text.tsv` rows writing `10^{-7}` (inline markup exists since
schema v10, docs/DATA_FORMAT.md §Inline markup).

### DOD-7. Limits of the continuity review

**Importance:** medium · **Scope:** 816 continuity rows; 516D new keys · **Effort:** M

816 decision rows.

- Candidates come from text similarity (cosine >= 0.6) or near-identical
  printed titles (516C/D). A move that was both reworded and retitled (common
  in 516D) is found only if a reviewer spotted it: 516D still starts more new
  keys than any other edition.
- Several splits gave the key by judgement (rule in DOD_HDBK.md): 516D
  11.1.1.1, 516D 8.4.4, 516C 14.1.1.4.1 and 11.3.3.1, 516B w/CHANGE 1 5.1.3.
- Merges are recorded only as one continuing key (ROADMAP-4).
- Deleted provisions keep the section title they were last printed under, so
  the document page has two groups for sections 10, 15 and 20. The app merges
  only titles that extend one another.

**To close:** a second review pass on 516D new keys; the merge and grouping
points follow ROADMAP-4.

### DOD-8. Stacked cell lines join into one cell

**Importance:** low · **Scope:** one cell (516D Table II); other tables unchecked · **Effort:** S

516D TABLE II (4.3.3-516d), Fungus row: the source prints "Natural" and
"Induced" on two stacked lines; the data has `Natural Induced` in one cell.
The words match, the meaning is ambiguous (F-20261114b-02; low confidence;
MIL-HDBK-516D p. 51). Other tables in 516D may do the same.

**To close:** check the table against the page and, if two rows, write it with
a `text.tsv` row; scan the other 516D tables for stacked labels.
