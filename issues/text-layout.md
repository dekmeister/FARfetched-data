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

**Importance:** medium · **Scope:** about 86 flat versions, all issuers · **Effort:** M

86 versions on 2026-11-14 (150 before the TEXT-5/6 override rows). Paragraph
refs to them are unverifiable. By cause:

- **Appendix parts or sections that restart `(a)` with no `Sec.` heading
  (39).** Rule 7 now covers them: `Part II` headings (v19) and, in v20
  (2026-12-06, restaged for FAA/CAR/DoD/NATO, not promoted), `Section X.N`,
  lettered Parts, numbered outlines (`A36.2.2.1`, `N25.1`, `K.1`), lists of
  contents and a per-section flat fallback (`section-flat`). FAA
  B36, H36@36-25/30 and EASA H25, N25, J23, E25 now lay out; v21 adds
  outlines that count in odd numbers or tens (CS-23 A23, CS-25 S25), and
  reviewed rows fixed the sections left flat (H36.113, J36.109, S25.40,
  A23.1, STANAG Ed. 1 G.3). Recount after the re-stage and promotion. Still
  flat: Q25 (`(SAL) 25.1` headings, no rule); B29@CS29-11 Parts III-IX
  (EASA-21).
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

**Importance:** low · **Scope:** display only: about 1,500 same-item merges plus about 30 named cases · **Effort:** L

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
    (CS25-17 p.298), so (3)'s items sit a level deep (F-20261206e-04: the
    `(b)(3)` label is lost and (i)/(ii) nest under the wrong parent; the seven
    new figure lines have their captions left in running text; `g/m3` and
    `g/m^{3}` are mixed). `Part I—Meteorology`
    and `(c) Horizontal extent` keep their paragraph on the heading line.
  - C25@CS25-3/-7/-16: Part I `(c) Takeoff maximum icing`, printed `c)`
    without its opening bracket, ends line (b).
- **Stacked paths** in K25 (`(c)(c)(e)(e)(i)`) point at a structure problem
  in that appendix. A36's are gone with the v20 outline headings.

**To close:** fix or accept each bullet; give one its own item when work
starts.

## Format limits and app rules

### TEXT-7. FAA change brackets span paragraphs

**Importance:** low · **Scope:** 1,232 FAA bracket rows (rendering) · **Effort:** M

`bracket-spans`, 1,232 rows. Rendered per paragraph they look unbalanced.

**To close:** the app needs a rendering rule.

### TEXT-10. Paragraph-ref verification checks existence only

**Importance:** low · **Scope:** every paragraph-reference check · **Effort:** S

`(a)(1)(2)` descends first, and `(c3)` is read as `(c)(3)`, so a ref can
"verify" under a reading the TCDS didn't intend.

**To close:** the app uses the same reading as `build.paragraph_ref_paths`,
or shows the qualifier verbatim.

### TEXT-11. Display formulas are still flattened into running text

**Importance:** high · **Scope:** about 150 provision files, all issuers · **Effort:** L

Schema v10 has inline markup (docs/DATA_FORMAT.md §Inline markup): FAA (DRS
`<sub>`/`<sup>`, eCFR `<E T>`) and EASA (PDF geometry) extractors write
`_{…}`/`^{…}`, and a `$$ … $$` formula line comes from an override row.
Formula rows so far: CS-25/14 CFR 25.331 (c)(2)(i) (GitHub #4), and the FAA
DRS formula images read on 2026-12-07 (below). Left:

- F25 Part IV (f)(1)-(2) (heat release rate, CS25-8 to -19) and CS 25.109's
  Figure 2 curve equations (CS25-0: the 300 psi tail `V 3 V 2 V + 0⋅614`
  still ends paragraph (i)) are stacked-glyph scrambles (F-20261206-02).
- Display formulas in about 150 provision files are still running text,
  often scrambled (a stacked fraction read in row order, `πV ω = 2V A`), e.g.
  the rest of 25.331 ((c)(2)(iii): δ(t), t_{1}, t_{2}), 25.341, 25.343,
  Part 23/25/36 appendices. Each needs `replace_text` rows checked against the
  source; they are not rebuilt automatically.
- 25.405 `(25.4+R)/76.2 x 222 N` and `(1+R/3) x 222 N` are bracket glyphs or
  `( )` fragments (same in data/); CS 29.1401 lost the `I_{e}` subscript
  data/ had and fuses the "Angle above or below the horizontal plane" label
  into the formula cell (F-20261206e-07).
- Named by the audits, all still in `data/` on 2026-12-06: scrambled in row
  order, CS 29.1401 (effective intensity, CS29-0), CS 25.562 (HIC, CS25-0 to
  -21: stacked-bracket glyphs `⎡ ⎢ ⎣`) and CS 25.335 (K_g and μ fractions,
  CS25-0/-27); lost as DRS images, 14 CFR 36 F36@36-16 ("following formula:
  Where: D_{50}…" with no equation), 23.443@23-34 (gust load, K_gt, μ, c̄),
  27-44 (V_Y, V_NE, V_MIN IFR: "utilized instead of for compliance"); CAR 3
  §3.217@CAR3-13 (the incremental tail load formula and its where-list are an
  image, so the text ends `formula: ]`) and §3.186(a)@CAR3R-0 (the load-factor
  formula is OCR salad; the scan shows n = 2.1 + 24,000/(W+10,000)).
- Scripts the extractors can't see: one EASA PDF word that fuses a base and
  its script (`δ1` in CS-25 Amdt 27), and eCFR's single `E T="53"`
  (`1.4 Vs1`, 14 CFR 25), left flat rather than guessed.
- Flattened tables: EASA-17, CAR-4 and FAA-25.
- Formulas stored as figures (checked 2026-12-06, F-20261206b-01): of the 27
  figures under 140 px high, 24 are display formulas with fractions, roots,
  integrals or stacked scripts (FAA 23, 25, 27, 36 DRS/eCFR GIFs, NATO Ed. 1
  App. D `F_{H max}`, CS-25 `aec36ffb5be7921a`), kept as images. The other
  two are FAA 26 Table 2 (FAA-25). The one crop holding prose, NATO 349's
  ΔCm legend, is now text. An image-only formula that inline markup can
  write should become a formula row in the same way.

FAA formula images (FAA-30's 222 held, 2026-12-07, committed in tools, not
re-staged: another session was re-staging FAA): each image located in its
DRS line by script, read enlarged by Sonnet readers against the eCFR graphic
where cached (tools/s00_docs/FAA_REGS.md §Symbols). 82 `replace_text` rows
put a `$$ … $$` line where a display formula was (23.341 (b) n at 23-7/-42/-48,
23.443, 23.725, 23.735, 25.331 pitching accelerations, 25.335, 25.341,
25.533, 25.725, 25.735, J36.205 ΔJ, …) and 53 `faa_symbols.tsv` rows write
formulas set in a sentence (23.157, 23.337, 25.351 K_gt, …). Checked by
scratch extract + emit of Parts 23/25/27/29/36 against a same-code baseline:
88 versions change, only by the formulas (words outside them unchanged,
figures identical, no layout falls back to flat); `data/` with that overlay
builds; `dropped-symbol` 16 hits gone (4 `where-- =` gaps the old
`as follows … where` match hid now show). Held, no row (readings and
reasons in `tools/out/reports/faa_formula_readings.tsv`):
- 61 images read `unsure` (blurry subscripts, `ρ` drawn as `p`, decimal
  points lost: 23.341@23-34 n and the K_g/μ_g definitions of 23.341, 23.443
  μ_gt, 23.533/23.535, 23.735 `0.0444`, 25.493, D23.1, F36.201 …): a second
  reading at higher zoom, or FR text of the amendment.
- 32 `too_complex`: integrals with limits (HIC in 23/25/27/29.562, I_e in
  23/25/29.1401, J36.109 SEL), braced two-row entries (25.415 (c)/(d),
  C23.1 V_r/D_r): markup can't write them faithfully; they stay gaps.
- Formula images not located in the staged text by script, so no row:
  25.341@25-72 (K_g line) and @25-86 (R_1 line), 29.725@29-0/-3 (W_e
  fraction), A36.4@36-24 (two), J36.109@36-20/-25 (the SEL integral, also
  too complex), G25.1@25-54 (not staged). 25.331@25-141's ω already has the
  GitHub #4 row.
- Re-stage FAA (extract + emit) once no other session is, then promote.

**To close:** formula rows for the listed provisions; then this item goes.

### TEXT-12. Section opening words stay on the heading line

**Importance:** low · **Scope:** assembled appendices, dozens of sections · **Effort:** M

In assembled appendices, a section whose title has no end mark keeps its
opening words on the `Sec. X.N` heading line (`Sec. F23.2 Part II--…
Insulation Materials Use this test method …`). The segmenter (a pure function
of the words) can't see the title boundary.

Bare outline headings have the same limit (`A23.3 Content The contents of
the manual …`): the six-word title split needs an end mark, so a title
without one stays on the line with the section's opening sentence.
14 CFR 23 App. A at 23-64 (F-20261206b-03; DRS prints `A23.3 Content` as an
`hd3-paragraph` of its own, and A23.4, whose title ends in `.`, splits).
Staged on 2026-12-06 the same holds in CS-23 G23.3, J23.1-3 (CS23-0),
CS-25 H25.3 (CS25-0/-5/-8/-18/-19/-20/-25/-26/-27), N25.4 (CS25-6/-18/-27),
CS-27 A27.3 (CS27-0/-2/-3/-7/-10) and CS-29 A29.3 (CS29-0/-2/-3/-8/-11):
27 versions with the FAA one, found by matching a heading line
`X.N Title The|Each|This|…` in the staged tree; also STANAG 4671 Ed. 1
G.3, which that pattern misses.

Seen in promoted EASA appendices (F-20261206e-08): H25.1(b) shares a line
with (a); H25.3, H25.5, H25.6 and A29.3 headings run into their body.

Seen in the promoted FAA appendices (F-20261206d-05, F-20261206b-03):
K25.2.3 and K25.3.3 headings run into their body, O25 `PART I - METEOROLOGY`
runs into the next body line (the source gives it its own heading), A36's
contents list is one run-in line, with the `Note` paragraphs after (ii)
indented as children of (ii), and `A23.3 Content The contents of the
manual…` is one line.

**To close:** pass the title boundary to the segmenter, or accept it.
For DRS and eCFR the boundary is in the source (the heading is its own
block); for EASA, the heading's bold font in the PDF.

### TEXT-13. A list that restarts inside one paragraph nests under its predecessor

**Importance:** medium · **Scope:** about 27 versions (TEXT-6, DOD-4); format decision · **Effort:** L

F23.1(b)@23-62 has `(1)…(3)`, a sentence, then a second `(1)…(4)`, laid out
as `(b)(3)(1)…(4)`. The format can't repeat a label under the same parent.
Also DOD-4.

**To close:** a format decision (contract change).

### TEXT-17. Figure captions a row restores run on into the text

**Importance:** low · **Scope:** 2 known captions (516D) plus embedded-caption cases · **Effort:** M

A `tools/overrides/figures.tsv` row with a `caption` puts back a caption the
text layer lost (516D FIGURES 3-4). Layout gives the figure mark a line of
its own, but the caption is ordinary text after it, so it shares a line with
the words that follow (`FIGURE 4. Position light … plane. Standard: …`).

The two known cases (516D 9.3.4.1 FIGURE 4, 9.1.2 FIGURE 2) have
`break_before` rows in `tools/overrides/text.tsv` (F-20261205-03). The scan
check `caption-runon` (scripts/scan_checks.py) finds new ones.

The reverse case is a caption the image already prints: 14 CFR 36 H36 figure
`49ac70eb0225f11f` shows "Figure H1. Comparison of Measured and Reference
Takeoff Profiles" and the text line after the figure line repeats it
(confirmed for H1; K1 has an embedded caption too, its text not checked;
F-20261206d-06).

**To close:** carry captions on the figure line (`[[figure <id>]] Caption`,
which the format allows) through layout: structure.py would need to know
where a caption ends in flat text, e.g. a caption mark in tools only.

### TEXT-20. A mid-paragraph line break becomes a paragraph, or lands at the wrong depth

**Importance:** medium · **Scope:** 2 held FAA files plus unscanned others · **Effort:** M

The FAA layout takes a DRS `<br>` as a paragraph start when the next line
isn't flush-left. Where the source prints one paragraph, this adds false
structure. Two staged files are held for it (F-20261206d-01, -02):

- 14 CFR 27 Appendix B, `faa/27/B27.json` at 27-44: "Additional unrelated probable
  failures affecting the control system must be considered. In addition—"
  becomes an unlabelled line at (2)'s depth. eCFR Parts 27 and 29 print one
  `<P>`; confirmed by a second reader.
- `faa/23/221.json` 23-0, 23-7: "For the flaps-extended condition, the flaps
  may be retracted during the recovery." on its own line. The DRS `<br>` is
  there, but the line is flush-left while real paragraphs are indented 3 to 6
  spaces, so it is probably a wrapped continuation (inferred; no print source
  for Part 23; readers split 2:2, the second reader said staged is slightly
  worse, medium).
- Minor, promoted: 14 CFR 26.33 `26-7` (h): the unlabelled "Within 210 days…"
  is indented as a sibling of (1)/(2) where DRS prints it unindented;
  23.49@23-44 puts `[(e)]` on its own line (right) but indents it under (4)
  and leaves `[(f)` at column 0; 29.807@29-3 has `[(1)` on its own line where
  the source prints `[1)` (the `(` is added by a text override, a deliberate
  repair of an FAA typo).

Check candidate: an unlabelled line starting with a capital after a labelled
line that ends in a full stop, at a sibling's depth; a line starting with a
bracketed label `[(e)]` / `[(f)`.

**To close:** a rule or `no_break` rows for the two held files, re-stage and
promote them; then decide whether to scan FAA for other `<br>` splits (a
check candidate above, PROC-21).
