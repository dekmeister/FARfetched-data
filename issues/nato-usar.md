# NATO USAR (NATO-)

STANAG 4671 Ed. 1 and AEP-4671 Ed. B. Pipeline `nato/usar`:
[tools/s00_docs/NATO_USAR.md](../tools/s00_docs/NATO_USAR.md). Reports:
`tools/out/reports/nato_usar_extract_report.tsv` and
`emit_nato_usar_report.tsv`. Continuity decisions:
`tools/overrides/nato_usar.tsv`. [Index](../ISSUES.md)

### NATO-1. Edition gap: STANAG 4671 Ed. 2 and AEP-4671 Ed. A

**Importance:** low · **Scope:** 1 missing edition (external) · **Effort:** S

Both are dated 9 February 2017 and aren't freely available. The history is
Ed. 1 → Ed. B (`Ed1` ordinal 0, `EdB-V1` ordinal 2; `1` is free), so a
paragraph that changed at Ed. 2/A shows its change at Ed. B. Nothing in the
format represents a missing revision (`TEXT MISSING` is for text known to
exist but unreadable).

**To close:** if the documents turn up, add them as input and re-run the
continuity review (decisions are keyed by designator and number).

### NATO-2. `source_url` is unverified

**Importance:** low · **Scope:** 2 URLs · **Effort:** S

`s01_extract/nato/usar/manifest.py` uses the NSDD pages `stanag-details/9175`
(Ed. 1) and `ap-details/2783` (Ed. B). Both answered HTTP 404 from the build
host on 2026-11-06 (bot blocking or wrong paths). Ed. 1's actual provenance,
the French MoD archive copy via the Wayback Machine, has no URL in the repo.
The 2009-09-03 date of Ed. 1 comes from the file name.

Also: the EdB-V1 `publication_cite` "NSO/0427(2019)JCGUAS/4671" (all NATO
files carry it) was not found in the pdftotext output; it may be on a cover
page image (F-20261114e-01).

**To close:** replace both with checked URLs (the Wayback snapshot for
Ed. 1) and confirm the Ed. 1 date against the NSDD record.

### NATO-3. Annexes and Book 2 are not ingested

**Importance:** low · **Scope:** annexes and Book 2 · **Effort:** L

Out of scope today: the introduction, Annex A (glossary), Annex B
(abbreviations), Annex C (the cross-reference table with EASA CS-23) and
Book 2 (the AMC; the `See AMC.17` pointer lines stay in each paragraph).

**To close:** ingest Annex C if ROADMAP-4 cross-document links go ahead; the
rest only if wanted.

### NATO-4. Figures, formulas and layout leftovers

**Importance:** medium · **Scope:** figures and about 5 formulas · **Effort:** M

Book 1's tables are rebuilt (geometry or transcribed rows; NATO_USAR.md
§Tables). Left:

- Figures are placed by `tools/overrides/figures.tsv` rows (the 333 flight
  envelope, the Ed. 1 Appendix D formula image, the U1733 knob shapes,
  Appendix K Figures 1-2). The 349(b) ΔCm formula and its legend, a raster
  image in both editions (Ed. 1 p. 45, Ed. B p. 61), are transcribed by
  `text.tsv` rows instead (F-20261206b-01): words printed only in an image
  are written as text, and an image is kept only for a formula the format
  can't write (TEXT-11). Not placed: the Ed. 1 risk matrix
  (p. 201), the K-factor and rolling-moment formula images (Ed. 1
  pp. 177-178, Ed. B pp. 217-218) and the Ed. 1 safe-life material table
  (p. 179): no provision text holds their lead-in sentences, so their pages
  aren't in data/.
- One version is `flat-failed`: Ed. 1 Appendix G. It isn't a table: G.3
  prints doubled labels (`(a) (I) UAV Maintenance Manual or section`,
  `(b) (II) Ground segment …`), which break the label sequence.
- Formulas are flat words: 415(a)(2) (`2.01 W/S + 4.45`, Ed. B
  `14.6√ 𝑊 𝑆 + 14.6`), 1401(e) (the effective-intensity integral), and Ed. B
  423 still carries Symbol-font private-use characters (U+F02B, U+F02D,
  U+F0E6-F0E8, U+F0F6-F0F8: a formula's signs and bracket pieces).
- 423's two `line-fallback` versions keep the plain reading.

- The 349 flight-envelope formula "ΔCm = -0.01δ where ΔCm is the moment
  coefficient increment; δ is the down aileron deflection…" (Ed. 1 p. 45,
  EdB-V1 p. 61) exists only as a cropped figure; its words are in no text, so
  search can't find them (F-20261206b-01, same crop as before).

**To close:** formula rows (TEXT- format) for 415, 423 and 1401; a
`replace_text` row or a fix for Ed. 1 Appendix G's doubled labels;
sample-review the 250 `line-split` versions (a spot check of 40 read right).

### NATO-5. Limits of the continuity review

**Importance:** low · **Scope:** 8 version pairs · **Effort:** S

506 provisions, 849 versions; eight decision rows cover the identity breaks.

- Not decided row by row: 8 same-number pairs that continue on an identical
  title with rewritten text (57, U2, 341, U850, 1195, 1197, 1199, 1201).
- Partial splits and merges aren't recorded (ROADMAP-4).
- Stubs are ingested as printed provisions (policy in NATO_USAR.md).

**To close:** confirm the 8 pairs; the maintainer to say if stubs should be
skipped.

### NATO-7. An unlabelled lead-in between two labels joins the label before it

**Importance:** low · **Scope:** 2 provisions (1323, U1769) · **Effort:** S

USAR.1323 (Ed1 and EdB-V1) prints "For all airspeed measuring devices:" as a
paragraph of its own between (b) and (c) (EdB-V1 pdftotext, blank lines
around it). The extractor keeps a source break only before a line that opens
with a label, so the lead-in ends (b)'s line. The format holds it (an
unlabelled depth-0 line between (b) and (c) parses), but `structure_version`
with `source_breaks` honours breaks only before labels, and `text.tsv` can't
add one. A whole-tree search (a label line ending in `. Xxx … :` followed by
the next sibling label) finds only this provision. Audit F-20261112-12.

Also USAR.U1769 (Ed1, EdB-V1): "See AMC.U1769" is a paragraph of its own in
both PDFs, but the staged text runs it into "Where a UAS…" (F-20261114e-01;
words and numbers match).

**To close:** keep a break before a whole source line that ends in `:` after
a sentence end and before a sibling label (extractor and structure rule), or
accept it for one provision.

### NATO-8. Long appendices have no paragraph breaks within sections

**Importance:** medium · **Scope:** long appendices, App K and G · **Effort:** M

STANAG 4671 Ed. B App. K (and other guidance appendices) now split at their
`K.1`…`K.8` headings (rule 7, v20, 2026-12-06), but each section is still one
line of up to ~5000 characters: the text has no labels inside a section and
the extracted text keeps no paragraph breaks (`source_breaks` keeps only
breaks before a labelled line). Same for Ed. 1 App. G.

**To close:** let the NATO extractor keep unlabelled paragraph starts from PDF
geometry (indent / vertical gap) as source breaks, and extend
`source_breaks` to take them as unlabelled lines.
