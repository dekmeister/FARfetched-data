# Text layout (TEXT-)

Paragraph structure of label-line text (docs/DATA_FORMAT.md §Text format),
across all issuers. The words are intact by assertion; these items affect
which paragraph a sentence appears to belong to, plus the format's limits
for tables and formulas. Rules: [tools/s00_docs/STRUCTURE.md](../tools/s00_docs/STRUCTURE.md).

Counts are report rows in `tools/out/reports/structure_report_*.tsv`
(excluding `_migration`), an upper bound on affected versions. List a kind
with e.g.
`awk -F'\t' '$3 ~ /KIND/ || $6 ~ /KIND/' tools/out/reports/structure_report_faa.tsv`.
The layout is checked against the source with
`python -m tools.s99_tests.layout_vs_source --source faa|car|easa|dod|nato`
(paragraph starts from DRS/eCFR blocks, CAR OCR lines and PDF geometry).
[Index](../ISSUES.md)

## Heuristic layout to review

### TEXT-6. Flat-failed texts show as one block

86 versions on 2026-11-14 (150 before the TEXT-5/6 override rows). Paragraph
refs to them are unverifiable. By cause:

- **Appendix parts or sections that restart `(a)` with no `Sec.` heading
  (39).** Rule 7 now covers them: `Part II` headings (v19) and, in v20
  (2026-12-06, restaged for FAA/CAR/DoD/NATO, not promoted), `Section X.N`,
  lettered Parts, numbered outlines (`A36.2.2.1`, `N25.1`, `K.1`), lists of
  contents and a per-section flat fallback (`section-flat`, TEXT-19). FAA
  B36, H36@36-25/30 and EASA H25, N25, J23, E25 now lay out; recount after
  the EASA re-stage and promotion. Still flat: CS-23 A23 (one heading only,
  sequence break at (c)); Q25 (`(SAL) 25.1` headings, no rule).
- **Owned elsewhere:** DOD-4 (18); TEXT-13, the source repeats a label (9:
  27.143 x2, 27.175, 36.1, 36.6, H36@36-25/30, 25.773@CS25-27, NATO AppG);
  EASA-21 (B29@CS29-11); CAR-1 (1@CAR3R-0); CAR-4 (233@CAR3R-0); EASA-26
  (3 extraction errors).
- **Faithful to the source, left flat (13):** CS25-0 Subpart J prints only
  the sub-paragraphs that differ from Subpart E, so lists open at (2)-(5)
  (A1093, A1181, B951, B955, B961, B977, B1091, B1093). The page itself
  misprints a label, confirmed on the page image (23.777@CS23-0,
  25.335@CS25-27, 29.75@CS29-0, 29.1555@CS29-0/-5: `(l)` for 1, `(ci)` for
  d).
- **25.1305@25-35:** the DRS text has no "(a) For all airplanes."; restoring
  it would add words from another source.

**To close:** the appendix part/section rule; decide 25.1305@25-35. The rest
closes with its owner.

### TEXT-16. Source paragraph breaks still missing from the layout

TEXT-1/2/3/4/5/8 were closed on 2026-11-14 with reviewed `text.tsv` rows
(tools a6cc5a0..7a99810). Every judgement-call note was checked against the
source by `layout_vs_source`; readers decided the rest. What was left:

- **Same-item merges (out of scope by decision).** The source starts a new
  paragraph but our layout runs it into the item it belongs to anyway, so no
  path changes: EASA about 600, DOD about 750, NATO 140, plus FAA prose and
  CAR. Display only.
- **Formula legends** ("where --", "X = ...", about 960 FAA breaks) run on in
  their item: TEXT-11.
- **No evidence.** FAA texts with tables (the checker skips them, 66
  possible-trailing notes), DRS docs with no breaks (409 versions), CAR
  sections of one or two OCR lines (fit-split 144, inline-skip 8 unknown).
- **Reader `unsure`.** 11 placements whose opening words aren't unique in
  the version (`(See AMC 25.1193(e))` and the like); 5 where our layout
  merged items so the right parent isn't offered (CS 25.177(c)@CS25-11/-18,
  O25@CS25-16 `(c) Horizontal extent` and Part II `(a) General.`, CS
  25.149@CS25-0 (e)(4) with its label lost); 14 CFR 23.1545 `For skiplanes`
  ((b) or (b)(6)).
- **Labels glued to the next word** in the extracted text, so they aren't
  labels: `(iii)Freedom` (K25@CS25-1), CS 25.621/629/1453@CS25-1/-4/-18/-24,
  CS 25.105 `(c)The`@CS25-0/-3, 516C 5.1.6 `(1).Wind`. Needs an extractor
  rule or replace_text rows.
- **CS 29.1457(b)** "The microphone specified in this paragraph": readers put
  it in (b)(2); the committed FAA rows for 14 CFR 29.1457 put it under (b).
  CS29-7 p. 95 suggests (b). Read once more and align.
- **Held rows:** CS 29.853@CS29-0/-11 `(a)(3) may not have` is a
  cross-reference, but a no_break there needs the OCR `(a)(l)` repaired first.
- **Notes that overstate the risk:** 19 FAA `tie` notes aren't real choices
  (the other reading fails later; a one-label lookahead in `_read` would drop
  them); CAR `dropped-break` counts a break a forced row now keeps (11
  versions).
- **EASA appendices restructured on 2026-12-06** (F-20261206-01..03; read
  against the PDFs, staged, not promoted):
  - F25@CS25-0/-2/-4/-27: Part III `(7) Repeat (f)(1) …`, `(g) Test Procedure`
    and `(h) Test Report` on one line (CS25-0 p.187), so (h)(1)-(4) sit under
    (f)(7). Part IV (e)(3) breaks before `(1) An orifice meter`, a list
    inside one sentence (`monitored by either: (1) … or by (2) …`, p.193):
    a `no_break` row.
  - F25@CS25-18/-19, -8 to -17: the Part VI and Part VII headings keep their
    intro paragraph on the line (`… Insulation Materials Use this test
    method …`, as TEXT-12). `TABLE 1.—CALIBRATION TABLE` ends the (e)(3)
    line, not a line of its own.
  - O25@CS25-17/-18: `(iii) … 45 minutes (3) Approach ice …` is one line
    (CS25-17 p.298), so (3)'s items sit a level deep. `Part I—Meteorology`
    and `(c) Horizontal extent` keep their paragraph on the heading line.
  - C25@CS25-3/-7/-16: Part I `(c) Takeoff maximum icing`, printed `c)`
    without its opening bracket, ends line (b).
- **Stacked paths** in K25 (`(c)(c)(e)(e)(i)`) point at a structure problem
  in that appendix. A36's are gone with the v20 outline headings.

**To close:** fix or accept each bullet; give one its own item when work
starts.

## Format limits and app rules

### TEXT-7. FAA change brackets span paragraphs

`bracket-spans`, 1,232 rows. Rendered per paragraph they look unbalanced.

**To close:** the app needs a rendering rule.

### TEXT-10. Paragraph-ref verification checks existence only

`(a)(1)(2)` descends first, and `(c3)` is read as `(c)(3)`, so a ref can
"verify" under a reading the TCDS didn't intend.

**To close:** the app uses the same reading as `build.paragraph_ref_paths`,
or shows the qualifier verbatim.

### TEXT-11. Display formulas are still flattened into running text

Schema v10 has inline markup (docs/DATA_FORMAT.md §Inline markup): FAA (DRS
`<sub>`/`<sup>`, eCFR `<E T>`) and EASA (PDF geometry) extractors write
`_{…}`/`^{…}`, and a `$$ … $$` formula line comes from an override row. Only
CS-25/14 CFR 25.331 (c)(2)(i) has formula rows so far (GitHub #4). Left:

- F25 Part IV (f)(1)-(2) (heat release rate, CS25-8 to -19) and CS 25.109's
  Figure 2 curve equations (CS25-0: the 300 psi tail `V 3 V 2 V + 0⋅614`
  still ends paragraph (i)) are stacked-glyph scrambles (F-20261206-02).
- Display formulas in about 150 provision files are still running text,
  often scrambled (a stacked fraction read in row order, `πV ω = 2V A`), e.g.
  the rest of 25.331 ((c)(2)(iii): δ(t), t_{1}, t_{2}), 25.341, 25.343,
  Part 23/25/36 appendices. Each needs `replace_text` rows checked against the
  source; they are not rebuilt automatically.
- Scripts the extractors can't see: one EASA PDF word that fuses a base and
  its script (`δ1` in CS-25 Amdt 27), and eCFR's single `E T="53"`
  (`1.4 Vs1`, 14 CFR 25), left flat rather than guessed.
- Flattened tables: EASA-17, CAR-4 and FAA-25.

**To close:** formula rows for the listed provisions; then this item goes.

### TEXT-19. Sections left flat inside a structured appendix

A section whose labels break the sequence goes flat on its own
(`section-flat <section>: <reason>` in the structure report); the rest of the
appendix is structured. On 2026-12-06 (trial over the staged tree):

- 14 CFR 36 H36.113 at 36-25/30: sequence break at (2).
- 14 CFR 36 J36.109 at 36-31: the source prints `(v) A windscreen …` after
  `(d)(2) [Reserved]` (DRS blocks 99-100), so `(e)` can't follow. The
  section's longest line is now 8036 characters (1066 before, when its labels
  were placed with a gap). A `break_before` row with a parent for `(v)`, or a
  replace_text row if the source misprints `(v)` for `(3)`, after reading the
  page.
- CS-25 S25.1 (sequence break at (b)), CS-29 B29 Part III, STANAG 4671
  Ed. 1 AppG G.3 (sequence break at (II)).

**To close:** read each section against its source; a reviewed row, or
accept.

### TEXT-12. Section opening words stay on the heading line

In assembled appendices, a section whose title has no end mark keeps its
opening words on the `Sec. X.N` heading line (`Sec. F23.2 Part II--…
Insulation Materials Use this test method …`). The segmenter (a pure function
of the words) can't see the title boundary.

**To close:** pass the title boundary to the segmenter, or accept it.

### TEXT-13. A list that restarts inside one paragraph nests under its predecessor

F23.1(b)@23-62 has `(1)…(3)`, a sentence, then a second `(1)…(4)`, laid out
as `(b)(3)(1)…(4)`. The format can't repeat a label under the same parent.
Also DOD-4.

**To close:** a format decision (contract change).

### TEXT-17. Figure captions a row restores run on into the text

A `tools/overrides/figures.tsv` row with a `caption` puts back a caption the
text layer lost (516D FIGURES 3-4). Layout gives the figure mark a line of
its own, but the caption is ordinary text after it, so it shares a line with
the words that follow (`FIGURE 4. Position light … plane. Standard: …`).

The two known cases (516D 9.3.4.1 FIGURE 4, 9.1.2 FIGURE 2) have
`break_before` rows in `tools/overrides/text.tsv` (F-20261205-03). The scan
check `caption-runon` (scripts/scan_checks.py) finds new ones.

**To close:** carry captions on the figure line (`[[figure <id>]] Caption`,
which the format allows) through layout: structure.py would need to know
where a caption ends in flat text, e.g. a caption mark in tools only.
