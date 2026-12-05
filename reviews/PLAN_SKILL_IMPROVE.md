# promote-staged: figures, scoped runs, fewer and fuller readers

Status: planned 2026-12-02. Parts 1 and 2 (figures) done 2026-12-05; parts 3 and 4 open.
Decisions: figure sample 12 per document; batch target 110k.

Done 2026-12-05, with these differences from the plan below:

- **Part 1:** `$ST` threaded through SKILL.md and the scripts. `roots.py` was
  dropped: the user confirmed the separate root was a one-off. The emitters write
  figures to `tools/out/staged/figures` (paths.STAGED_FIGURES_DIR). SKILL.md
  says to use only the default unless the user names another root, and to
  mention other `tools/out/staged*/` roots for cleanup.
- **Part 2:** `figcheck.py` + `figpdf.py` (poppler, no PIL), `figitems.py`,
  `approved_figures.py`, `figure-lines` in delta.py, READER.md *Mode:
  figure*. Changes: no red-box panels (the page render plus `bbox_px`
  instead). The placement check looks 8 pages back and runs once per run of
  figures. Web placement is left to the readers' sample (no section-HTML
  check). Flags are capped at 3 per (source PDF, flag kind), with the rest
  listed as `figure_capped`. On staged: 554 figures, 118 flagged, 30
  read after the cap, ~395k for the figure batches. The cut flags found
  EASA-28 (drawings cut into strips; fixed and closed 2026-12-05, tools e7e061b).
- **Added (user request):** `figsimilar.py`, which reports exact and near-duplicate
  figures (staged and data/) for a later consolidation task, plus one reader
  that checks up to 8 clusters. staged: 67 near clusters, 22 spanning
  documents (e.g. CS-25 and FAA 25 Appendix F figures).

Still open: parts 3 and 4. staged's must-read is ~2.0M (diff 1.27M,
field 0.39M, full 0.24M, figure 0.40M), still over the hard stop.

## Context

Three problems with `.claude/skills/promote-staged`, measured on 2026-12-02 against the
current trees (read-only `delta.py` + `batches.py` runs in the scratchpad):

| Root | Delta | Must-read est. | Batches | of which fixed reader overhead |
|---|---|---|---|---|
| `tools/out/staged` (then) | 69 aircraft (55 new TCDS) | ~1.88M | 33 × ~57k | 33 × 40k = 1.32M |
| `tools/out/staged` (figure restage, now merged in) | 342 document files (+565 new figures, not counted) | ~1.51M | 26 × ~58k | 26 × 40k = 1.04M |

1. **Figures aren't really covered.** The figure restage (then a separate root,
   now in `tools/out/staged`) was a newer restage of the same 13 documents, with layout
   changes the old tree lacked, plus `figures/`. Step 2d asks a reader to look
   at every new figure at ~1.5k each, which is ~850k for 565 figures (none are in data/ yet).
   FAA figures are archived web GIFs, not PDF crops, so the "page the PDF has" check doesn't
   apply to them. Figure lines show up as `markup-only` hunks, so they use up the
   markup sample.
2. **Every run hits the hard stop, and the user splits it by hand** (see the 11-14 ×3,
   11-14 sixth/seventh and 12-01 runs in reviews/DATA_FINDINGS.md). The skill only says
   "ask the user to split", and gives no suggestion.
3. **Readers are mostly overhead.** `--batch-tokens 60000` with `READER_OVERHEAD 40000`
   leaves ~18k of payload per reader: one TCDS, or ~5 diffs. Batches are packed per mode,
   so each mode's leftover batch pays another 40k.

Rules that stay: no pipeline changes, scripts answer what scripts can, Sonnet readers read
only changes, and only `tools.s03_promote.promote` writes data/.

## Changes

### 1. Staged root as a parameter (SKILL.md + scripts)

- Introduce `ST` (default `tools/out/staged`) in SKILL.md and use it everywhere it currently
  hardcodes the path. `delta.py`, `batches.py` and `fields.py` already take `--staged`. Also
  thread it through the `checks.py --root`, the `scan_data --root`, the 2b overlay (including
  `figures/`), the dry runs (`promote --staged $ST/<tree>`, figures `--staged $ST/figures`)
  and `items.py` source lookups.
- New **step 0**: `roots.py` lists every `tools/out/staged*/`. For each one it gives the
  trees it has, its newest mtime, how many files differ from data/, and which document
  directories overlap another root, and whether the two copies differ. Several roots that
  touch the same document must not be mixed in one run. Pick the newer one, or ask when it
  isn't clear. Roots with nothing to promote (e.g. `staged_16` or `staged_easa`, if they
  match data/) are mentioned as candidates for the user to clean up.

### 2. Figures: script first, readers on flags and a sample

New `figcheck.py` (writes `figures.jsonl`, one line per figure; summary on stderr):

- **All figures:** each figure line names a manifest entry, each entry is placed, the
  image's SHA-256 and size match, and the figure is new, changed or the same as in data/.
  Only new or changed figures go further.
- **PDF crops** (`source_locator` = `X.pdf p.N bbox …`). The page exists and the bbox is on
  the page. **Cut-off:** render a band ~6 pt outside the bbox (`pdftoppm -x -y -W -H`) and
  flag ink touching the crop edge. **Swallowed text:** `pdftotext -bbox-layout` lines that
  cross the bbox edge, or prose lines (column-wide) inside it. **Placement:** the words
  before the figure line in the provision text are on page N (or N−1) above the bbox.
- **Web images** (FAA): the bytes match the cached original in `input/cache/figures/*.body`
  (its `.url` names the source). **Placement:** the text before the figure line comes before
  the `<img>` in the cached section HTML. Without a cache, the figure is `unverifiable`.
- **Panels** for figures that will be read: one PNG per PDF figure (page at 50 dpi with the
  bbox drawn in red, next to the crop capped at 600 px), about 0.6–0.9k image tokens. Web
  figures get the GIF plus an HTML text snippet.

Reading (user's choice): every flag and every `unverifiable`, plus `--fig-sample 12` per
document (stratified by source PDF/revision; web figures whose bytes match get 4 per
document). Est. ~150–170 figure items, ~1.2k each (~200k). The figure sample is added to
DOWNSCALE (12 → 6 → 3), after the layout/markup samples.

- `delta.py`: a new class **`figure-lines`** for hunks that only add, remove or move
  `[[figure <id>]]` lines. It no longer counts as `markup-only`. `batches.py` gives these no
  diff item. The figure item carries the text around the line, and `not_read.tsv` says
  "figure lines: covered by figcheck".
- New `approved_figures.py`: from `$S/approved/documents`, `$ST/figures` and data/, it writes
  `$S/approved/figures/` with only the images placed by approved files (or already in data/),
  with `_figures.json` trimmed to match. This replaces the hand-written prose at the end of
  step 5.

### 3. Split suggestions: `scopes.py`

When `plan.json`'s must-read is over the budget (not only over the hard stop), `batches.py`
writes `scopes.json` and prints a table. Units that can't be split, each with its cost:

- documents: `(issuer, document)`. Figures always go with their document. A unit over the
  budget splits into "words + versions" then "layout/markup/figure samples";
- aircraft: `(changed | new, manufacturer_group)` (e.g. Leonardo 17, Bell 9 = Canada + Inc,
  Robinson 6, Sikorsky 5, the changed fixed-wing files together);
- deviations: issuer. A held-back final pulls in its proposed records, and records that cite a
  document go after (or with) that document's scope.

Units are packed into runs of ≤ `--budget`, keeping similar ones together (sorted by kind,
issuer/group, then status). A unit too big for one run is flagged. `delta.py --only
<relpath-prefix>` (repeatable) and `--scope scopes.json:N` limit a run to one scope, and
`fields.py`/`batches.py` use the filtered delta. In SKILL.md: present the scopes with
AskUserQuestion, run one, and log the remaining scopes in the header so the next session
picks up from there ("Next: scope 2 of 5 — Bell, ~310k").

### 4. Fewer, fuller readers

- **Pack by source family across modes**, not per mode. The family key is the document
  (`easa/cs-25`) for documents and figures, `manufacturer_group` for aircraft, and the issuer
  for deviations. One reader gets that family's field, diff, full and figure items, and reads
  the source PDF once. The prompt lists the modes present ("READER.md *Core*, *Output*, and
  the *diff*, *field* and *figure* sections"). Small leftovers from different families can
  share a batch.
- Raise `--batch-tokens` to **110k** (user's choice) and weight `MAX_ITEMS` (diff 24, field 40, full 4,
  figure 16), so payload goes from ~18k to ~70k per reader.
- **Same-hunk families:** identical hunks in several versions of one document (e.g. one CS-25
  layout fix across amendments) become one item, listing all designators, with source slices
  from the first and last revision. Measured saving: 14% on words and 15% on layout.
- READER.md gets a short **figure mode** section (crop whole? text swallowed? right
  paragraph?), with severities as in the current 2d (cut or swallowed = `major`, wrong
  paragraph = `blocker`).

Rough effect on today's trees (to recalibrate after the first run): the documents and figures ~1.5M →
~0.65M must-read plus ~0.2M figures, split into 2 scopes (EASA CS, FAA+DoD+NATO); the aircraft
~1.9M → ~1.0M, split into 3–4 manufacturer scopes.

## Files

- `.claude/skills/promote-staged/SKILL.md`: step 0, `$ST`, the figure step rewritten, a
  scoping section in step 3, the reader prompt for mixed modes, and step 5 using
  `approved_figures.py`
- `scripts/roots.py`, `scripts/figcheck.py`, `scripts/approved_figures.py`,
  `scripts/scopes.py` (new; each under ~350 lines)
- `scripts/delta.py` (`figure-lines`, `--only`), `scripts/items.py` (figure items,
  same-hunk families, `$ST`), `scripts/batches.py` (family packing, figure pool, new
  defaults, calls scopes)
- `.claude/skills/audit-data/reference/READER.md` (figure mode), `LOG.md` (scopes line in
  the header)
- Tests: `test_batches.py` (family packing, scopes, figure-lines), new `test_figcheck.py`
  (synthetic PDF with a figure and a cut crop, made with stdlib + existing poppler)

Reuse: `sample.round_robin` (stratification), `items.dedup`, `context.locate/excerpt`
(placement text), `tools/s00_common/figures.py` (manifest loading and line regex, imported
read-only, not modified), and `certbuild.text` figure-line parsing.

## Verification

- `uv run pytest .claude/skills/promote-staged/scripts/` (with PYTHONPATH as in SKILL.md),
  `ruff`, `mypy`.
- Dry sizing, no readers: run steps 0–3 against `tools/out/staged` and
  `tools/out/staged` into the scratchpad. Check that `roots.py` reports the overlap, that
  `figcheck.py` checks all 565 figures with a plausible flag count (a Sonnet subagent
  spot-checks a few flagged panels), that `figure-lines` takes the 17 figure-only hunks out of
  markup-only, and that `scopes.json` gives runs under 400k. Compare `plan.json` with the
  figures in the table above.
- No promotion or data/ change as part of this work. The first real run recalibrates
  `READER_OVERHEAD`/`BASE` (the existing one-third rule).
