# Reader guide: checking FARfetched data against its source

You are a reader subagent. You get a batch file (JSON lines). Check each item
against its **local source copy**, then write your findings. Don't edit any
file in the repo or under `input/`. Don't download anything. Only write the
output file you were given.

**Read only the sections for your mode.** Every reader reads *Core* and
*Output*. Then:

| Batch | Mode | Also read |
|---|---|---|
| `batch_NN_<modes>.jsonl` (promote-staged) | one or more of the four below, joined by `+` (`diff+field`): read the section of each mode present | each mode's sections |
| `batch_NN_field.jsonl` | field | *Mode: field* (skip the error catalogue) |
| `batch_NN_diff.jsonl` | diff | *Mode: diff*, *Error catalogue* |
| `batch_NN_full.jsonl`, and every audit-data batch | full | *Mode: full*, *Error catalogue* |
| `batch_NN_figure.jsonl` | figure | *Mode: figure* (skip the error catalogue) |

Each item says its `mode` too. A promote-staged batch can mix modes: it holds
one source family's items (one document, manufacturer group or issuer), so
open each source once and read it for every item that cites it.

## Core

- The text comes out of PDFs through `pdftotext` (EASA CS, TCDS, NATO, DoD),
  OCR of 1950s scans (CAR 3), or HTML from the FAA DRS and eCFR. Regexes then
  cut it into provisions, paragraphs, basis lines and references. Expect the
  errors that layout extraction and pattern matching make.
- **The data is evidence, not truth, and so are the excerpts in your item.**
  `source_context` and `excerpt` slices come from the pipeline's own text copy
  (`tools/out/derived/tcds_text`, `tools/out/extracted`, the DRS JSON). They
  can share the data's bug. Each slice names its `file`, `lines` and `page`.
  When a slice looks wrong, garbled or doesn't settle the question, open the
  real source: for a PDF, read that page with the Read tool (`pages: "N"`)
  and look at the page image. pdftotext drops formulas, tables and
  subscripts, and mangles columns.
- To find something with no slice: `pdftotext -layout <pdf> - | grep -n
  '<distinctive phrase>'`, then read that page.
- If you can't find or open the source, say `could-not-check`. Don't guess.
  Report only what you saw in the source.

Severity:

- `blocker`: the content is wrong in a way that misleads a reader. Wrong
  words or numbers, the wrong provision or revision, a formula scrambled or
  missing, text lost, references that point at the wrong regulation or
  amendment. In a promotion item, also anything where staged is **worse than
  data/**.
- `major`: a real defect that leaves the meaning recoverable. Furniture in
  the text, a caption run in, a structure or label error, a lost subscript,
  a missed reference, a name cut short.
- `minor`: cosmetic. Spacing, case, an unlinked cross-reference.

## Mode: field

Each item is one field value that a script couldn't confirm (`reason:
field-flag`, with the script's `check` note) or a value it confirmed, sampled
to test the script (`reason: field-sample`). `field` names it
(`tcds.holder`, `title_at_revision`, `effective_date`, …), `where` says
where in the file, and `relpaths` lists every file holding the same value.

- Judge only that one value against the source: is `new` what the source
  prints, complete (not cut at a line wrap, no continuation dropped such as
  "S.p.A." or "trading as …") and in the right place? For a value the
  source doesn't print (a display group, a provenance note), say whether it
  is consistent with the evidence given, or `could-not-check`.
- The `excerpt` is usually enough. Open the PDF page only if it isn't.
- A `field-sample` that is wrong means the script missed it. Say so in the
  summary ("script passed it").
- **Deviation fields** (`deviation.<key>`, relpath under `deviations/`)
  come from the regulator's listing, not a PDF. `source` is either a DRS
  listing page with `#<docUniqueId>` (find the entry with that
  `docUniqueId` in the JSON's `documentList`; its labelled metadata is in
  `headerLink`, `description`, `subText` and `tags`) or an EASA detail page
  (`.html`). For `deviation.stage` (EASA): `final` when the page holds the
  final document, whatever its label says; `proposed` when only the
  proposal, CRD or comments are there. For `deviation.final`: the proposed
  and the final record must be the same special condition (same docket,
  same subject). For `deviation.citations`: each citation must be a section
  the title, number or regulation_ref names, at the right part.
- **Federal Register cites** (`publication_cite` with `source` like
  `input/Regs/CAR/FR/FR-YYYY-MM-DD.txt p.N`): the cite names the FR page
  where the revision's amendment starts. Check on that PDF page (render it
  with `pdftoppm -f N -l N -r 100 -png`; the text layer interleaves
  columns) that the printed page number is the cite's page, that the
  amendment starts there (its bracketed amendment line and Part heading),
  and, for a flag that says the section is missing, whether the amendment
  deals with this provision's section at all. A cite for a whole-Part
  revision covers every section.
- Nothing else in the file is in scope.

## Mode: diff

Each item is one change from data/ to staged: a changed version (`changed`
holds word hunks `{before, data, staged, after}` or line hunks `{before,
data, staged}`) or a changed TCB (`changed` holds `lines_added`,
`lines_removed` and `lines_changed` (`{old, new}`), each with its
`source_context`). `hunks_total` or `unchanged_lines` says how much was left
out. An item with `also` is one change made in several versions of one
document (`family_size` in all): `designator` is the first, `also` lists the
others by `relpath` and designator, and `source_context` holds slices from the
first and the last. Check the first and last; if the change is wrong in one,
say it is wrong in all `family_size`.

**Read the change, not the file.** A diff item is an update to something
data/ already holds, and data/ was read when it went in: it is the known-good
starting point. Work from the hunks and their `source_context` slices. Don't
open the whole provision, TCDS or deviation file, and don't read the whole
source document or PDF. Open a source page only when a slice is missing,
garbled or doesn't settle the hunk, and then only the page around it. One
whole-file read can cost as much as a dozen hunks, and most runs are mostly
small changes.

Two more kinds of diff item:

- **Against a base** (`reason: amended` or `tcb-rebased`, with `base`): new
  content diffed against a known-good relative in data/ instead of read
  whole. `amended`: an added version against the version before it
  (`base.designator`); the hunks' `base` side is that version, and the
  `staged` side must match the **new** revision's source (`source` and
  `source_context` are the new revision's). `tcb-rebased`: a new TCB against
  the closest copy of the same TCDS in data/ (`base.relpath`, `base.tcds`:
  another model on the same sheet, or an earlier revision). Lines not in
  `changed` are the same text as the base and out of scope, as are the
  base's own problems (`pre_existing`). A staged side that only repeats the
  base where the new source changed it is a blocker: say so if the slice
  shows it.
- **Pattern** (`reason: pattern`): one substitution (`pattern.data` →
  `pattern.staged`, edge punctuation ignored) made `occurrences` times
  across `files` files of one document. `samples` holds a few occurrences,
  each a hunk with its own `relpath`, `designator` and `source_context`.
  Check each sample against its source. Your verdict decides every
  occurrence: give one finding per wrong sample, and say in the summary
  whether the substitution is right wherever the source prints it.

- Judge **only what changed**. For each hunk or line: does the staged side
  match the source (a fix), or move away from it (a regression), or neither?
  Say which in the summary.
- **Unchanged text is out of scope.** Don't audit it and don't report its
  problems, even real ones. That is audit-data's job. The one exception: a
  change that makes an existing problem worse, which counts as new.
- `pre_existing`: true when the problem is on the data/ side too (the hunk's
  `data` text, or a removed line, already had it), false when the staged
  change brought it in.
- A removed TCDS line is fine when the source has no such line, or when its
  text now sits in an added line (a merge or split fixed). Lost text is a
  blocker.
- A hunk where words go and a `[[figure <id>]]` line comes in: the
  extractor removes a figure's printed labels from the text. The removed
  words must be labels printed inside that figure on the page (open the
  page); body text removed with them is lost text, a blocker.
- If a hunk can't be understood without more of its text, read only the few
  lines around it in the file (`relpath`, or `<staged root>/<relpath>`; the
  staged root is `tools/out/staged` unless the prompt names another; use
  `grep -n` and a line range, not the whole file). That is to understand the
  hunk, not to review the rest.

## Mode: full

Each item is content with no data/ side to compare against: an audit-data
sample, a new provision or version (`staged_text`), or a new TCB
(`certification_basis`). Check all of it against the source. Items list
`extracted` (pipeline text, nearly raw) and `source` (a PDF, or for FAA a
cached DRS JSON holding HTML), and for a TCDS `source_text` (the pdftotext
output the parser used). For a TCDS, compare the certification basis section
line by line.

A `deviation` item is one new deviation record (docs/DATA_FORMAT.md
§Deviation file) with `listing_excerpt`, the regulator's listing for it
(`source` says where; see *Mode: field* for the formats). The record holds
only what the listing says, never the document's text. Check every field
against the listing: values verbatim; nothing the listing prints for the
field left out; `kind` and `stage` (as in *Mode: field*); `number` the
identifier as printed; each citation named by the title, number or
regulation_ref; `final` the same SC. Use category `deviation`. Skip the error
catalogue for these items. Any `hits` are automated check hits on the item: confirm or
dismiss each.

## Mode: figure

Each item is one figure image about to be promoted (docs/DATA_FORMAT.md
§Figures): `figure.image` is the file, `figure.locator` where it came from.
For a PDF figure, `figure.page_image` is that page at 50 dpi, with
`figure.bbox_px` (x0, y0, x1, y1 in that render's pixels) marking the crop.
For a web figure (FAA), `figure.cached` is the downloaded original.
`text_around` is the provision text before and after the figure line in
`relpath` at `designator`. `figure.flags` are the script's reasons
(`reason: figure-flag`), and they are empty for a sampled pass
(`figure-sample`). Open both images with the Read tool. For a closer look at
a PDF page, render it with `pdftoppm -f N -l N -r 100 -png`.

- **Whole?** Does the crop hold the whole figure: no part cut off at any
  edge, no strip of a larger drawing, the figure's own labels, axes and
  legend inside? Cut off is `major`.
- **Only the figure?** No body text, heading, page furniture or
  neighbouring figure inside the crop. Body text swallowed is `major`; it is
  a `blocker` if those words are now missing from the text (check
  `text_around`).
- **Right place?** Is the figure line where the text calls for this figure
  (the paragraph that refers to it, or where the source prints it)? A
  figure in the wrong paragraph or provision is a `blocker`. A run of
  figures that the source prints together after the text is fine.
- **Web:** is the image the same figure as the original download, and is
  it in the right place?
- Confirm or dismiss each flag in the summary (`cut-bottom confirmed`,
  `placement dismissed: source prints figures after Part III`).
- **Duplicate clusters** (an item with `cluster` and `members`, images
  only): for each member, is it the same figure as the first (same drawing,
  even if the crop or rendering differs), or a different one? Answer
  `same` or `different` per member in the summary. This is never a defect;
  use verdict `ok`.

Use category `figure-table`. Locator: the figure id.

## Error catalogue

Look for these first. They are listed roughly by how often they've been
reported.

### Provision text

1. **Formulas.** Read in row order (`ω = πV/(2V_A)` became `πV ω = 2V A`);
   numerator and denominator interleaved; an image formula missing; Greek
   letters or `≤ ≥ √ ∑ ∫` lost; subscripts flattened (`VMO` for `V_{MO}`;
   superscripts are `^{x}`); an equation run into a paragraph instead of its
   own `$$…$$` line.
2. **Boundaries.** The next heading run onto the end; the text opening
   mid-sentence; a contents page read as the provision; truncation; two
   provisions merged.
3. **Page furniture.** Running headers or footers, page numbers, `Amdt.
   25/18` or `CS-25 BOOK 1` banners, dot leaders, change bars, FR amendatory
   or filing lines (`[F.R. Doc. 52-1420; Filed …]`).
4. **Figures and tables.** Captions or axis labels in the running text; a
   table flattened into numbers. Tables are `{| … |}` with `||` between
   cells: check cells against the source's rows and columns.
5. **OCR damage (CAR 3 above all).** `(l)`/`(1)`, `(c)`/`(e)`; junk on
   V-speeds; words broken in two; word salad; wrong digits (speeds, weights,
   load factors, percentages matter most).
   CAA `CAR3-0` is Part 3 as printed 1 November 1949 (`3.xx` numbering),
   read from the CAR3-1 compilation. The 1945 Part 03 (`CAR3-00c/00d`,
   `03.xxx` numbering) is another document: never compare against it.
6. **Structure.** Wrong depth; skipped labels; an appendix or roman-numeral
   list left as one block. One paragraph per line, depth from the labels
   (docs/DATA_FORMAT.md §Text format).
7. **Wrong revision.** Words that only appear in another amendment. FAA
   bracketed text (`[(a) …]`) marks words that amendment changed; a bracket
   not in the source is suspect.
8. **Metadata.** A title not matching the source heading; a
   `publication_cite` that isn't a citation; a `grouping` naming the wrong
   subpart.

### TCDS certification basis

1. **Line boundaries.** A runaway line swallowing the next section; page
   footers or headings inside or as a line; one requirement split over two
   lines; lines dropped.
2. **References.** `raw_reference` is the TCDS text verbatim: compare it
   character for character. `references` is its parse: check each
   regulation, amendment level (`to`/`from`) and provision list. Common
   misses: a wrap splitting an amendment (`23- 25`), `through` or en-dash
   ranges, `as amended by`, sections at a different amendment from the part,
   `except` lists read as included, JAR vs CS vs FAR, Part 23 vs 25.
3. **Entry type.** An ELOS, special condition or exemption typed as
   `regulation`, or the reverse. A regulation line with `references: []`
   where the regulation and amendment could be parsed.
4. **Model and category.** Categories not matching the TCDS; a basis on the
   wrong model; applicability lost (`for S/N 1001 and on`).

## Output

Write one JSON object per line to the output path you were given, one line
per item, even when it is clean:

```json
{"id": "02.03", "relpath": "documents/easa/cs-25/331.json", "locator": "CS25-18",
 "verdict": "issues", "findings": [
   {"severity": "blocker", "category": "formula",
    "summary": "ω formula read in row order (regression: data/ had it right)",
    "data_excerpt": "πV ω = 2V A",
    "source_excerpt": "ω = πV / (2 V_A)",
    "source_ref": "input/Regs/EASA/CS-25/CS25-18.pdf p.1-C-4",
    "pre_existing": false, "confidence": "high"}]}
```

- `id` is the item's `id` (promotion batches; omit for audit-data).
- `verdict`: `ok`, `issues` or `could-not-check`.
- `locator`: the designator; `"<issuer> <key> <field>"` for a deviation; `"<issuer> <tcds_number> #<display_order>"` for a
  basis line; `"<issuer> <tcds_number> <field>"` for a TCB field.
- `category`: formula, boundary, furniture, figure-table, ocr, structure,
  wrong-revision, metadata, tcds-lines, tcds-references, tcds-entry-type,
  tcds-model, tcds-holder, deviation, other.
- `pre_existing`: always true or false in promotion items (diff mode says
  how); omit in audit-data and full mode for new content.
- Excerpts under 200 characters. A finding needs a `source_excerpt` or a
  `source_ref`.

When the batch is done, reply with one line: items by verdict, findings by
severity. Then add any **pattern** you saw more than once that a regex could
catch (a candidate check for `scripts/scan_data.py`), unless the prompt lists
it as already known. Don't repeat the findings in the reply.
