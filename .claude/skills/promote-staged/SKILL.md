---
name: promote-staged
description: Review what promoting tools/out/staged/ (documents, aircraft, deviation records and figures) into data/ would change and promote it if there are no major problems. Diffs staged against data/, verifies mechanical field changes and every figure by script (and reports duplicate figures for later consolidation), runs automated checks, has Sonnet subagents read only what changed against the local source copies within a token budget (new content is diffed against its closest known-good relative in data/ where there is one, and repeated substitutions are sampled once per document), holds back files that regress, promotes the rest and logs remaining problems to reviews/DATA_FINDINGS.md. Use when the user asks to review, check or promote the staged tree. Never changes the pipeline.
---

# promote-staged

Decide whether the staged tree is fit to promote, then promote what is.
The bar is **"no worse than data/, and no major new damage"**, not
perfection. Problems that don't block go in the findings log for a later
session.

A tree too big for one session is split into scopes (step 3) and promoted one
scope at a time; each scope is a complete run of every step below.

The question is always **"what did this promotion change, and is the change
right?"** Pre-existing problems don't block promotion, so readers don't
look for them: whole-tree auditing is the `audit-data` skill's job. Scripts
answer what scripts can (field values, layout-only, identical-apart-from-X);
readers get only the changes and new content, with source slices.

**data/ is the known-good starting point.** Most runs are mostly small
updates to regulations and TCDSs data/ already holds, so reading works from
diffs, never from scratch:

- a changed file is read as its hunks, each with the immediate surrounding
  words and a slice of the source;
- new content with a close relative in data/ is diffed against it too
  (`baseline.py`): an added version against the version before it
  (`amended`), a new TCB against the closest copy of its TCDS
  (`tcb-rebased`). Only content with no relative, or that a diff would
  mostly rewrite, is read whole;
- one substitution repeated across a document (`V_{S1}` restored in 300
  places) is one sampled `pattern` item (`patterns.py`), not 300 hunks.

Readers of an update **don't read the whole file or the whole source
document**: only the hunks, their slices, and a source page when a slice
doesn't settle a hunk (READER.md *Mode: diff*, "Read the change, not the
file"). Say so in every dispatch prompt.

## Rules

- **Don't change the pipeline.** No edits to `tools/` (code or `overrides/`),
  `certbuild/`, `schemas/` or `docs/`. Don't run extract, emit or assemble.
  Don't fetch anything. The staged tree is what it is. If it's broken, log it
  and stop.
- Only `tools.s03_promote.promote` writes `data/`. Never copy files into
  `data/` yourself, and never pass `--delete-orphans` (that run also copies
  staged files). Orphans are listed for the user. The one exception: after
  the promotion, delete the figure images `figorphans.py` calls SAFE, with
  plain `rm` of those exact paths (step 5, "Figure orphans"). UNSAFE figure
  orphans, `_figures.json` files and every orphan of documents, aircraft,
  deviations and relations stay list-only.
- Never `git add`, `commit` or `push`. The user commits.
- The only repo file you write is `reviews/DATA_FINDINGS.md` (append only;
  see `.claude/skills/audit-data/reference/LOG.md`). Keep everything else in
  `$S`, a fresh folder in the session scratchpad (`$S=<scratchpad>/promote-<date>`).
- Reading against the source is done by Sonnet subagents, not by you or the
  user. Your job is the scripts, the dispatch, the decision and the log.
- A script `ok` means "matches our copy of the source", not "verified". Say
  "checked by script" in the log, never "verified", unless a reader read it.

Scripts (run from the repo root):

```bash
D=.claude/skills/promote-staged/scripts
A=.claude/skills/audit-data/scripts
export PYTHONPATH=.:$A
ST=tools/out/staged     # the staged root: documents/ aircraft/ deviations/ figures/
SCOPE=                  # empty, or scopes.json:N once step 3 has split the run
```

`$ST` is where the emitters write: `tools/out/staged`, with figures in
`$ST/figures/` beside `$ST/documents/` (`tools/s00_common/paths.py`). Use
another root only when the user names one. Never mix two roots in one run: they can hold
different copies of the same document. If `ls -d tools/out/staged*/` shows
other roots, mention them to the user as candidates to clean up.

## 1. Is there anything to promote?

```bash
uv run python $D/delta.py --staged $ST ${SCOPE:+--scope $SCOPE} > $S/delta.jsonl 2> $S/delta_summary.txt
# $SCOPE stays empty on a first look; set it for a scoped run (step 3)
P="uv run python -m tools.s03_promote.promote"
$P --staged $ST/documents --dry-run </dev/null > $S/dry_docs.txt 2>&1
$P --aircraft --staged $ST/aircraft --dry-run </dev/null > $S/dry_aircraft.txt 2>&1
$P --deviations --staged $ST/deviations --dry-run </dev/null > $S/dry_deviations.txt 2>&1
$P --figures --staged $ST/figures --dry-run </dev/null > $S/dry_figures.txt 2>&1
```

If `delta.py` reports `0 files that would change` and `dry_figures.txt`
writes nothing, **stop**. Tell the user
there is nothing to promote, mention any orphans the dry runs list, and do
nothing else. Don't write a log entry.

Otherwise, read `delta_summary.txt`. Each row in `delta.jsonl` also lists its
scalar `fields` changes and a `residual` flag (anything else changed).

| Class | Question | Answered by |
|---|---|---|
| `fields-only` | is each changed field value right? (the file is otherwise identical to data/) | `fields.py`; readers get only its flags plus a sample |
| `metadata` | some field changed (alongside other changes, or alone) | `fields.py`, as above |
| `words` | does each word hunk move towards the source? | reader, diff mode: every hunk no pattern covers; a pattern's sample |
| `versions-added` | is the new version faithful? | reader, diff mode against the version before it (`amended`) when data/ has that one; else full mode |
| `new-file` | is the new content faithful? | reader, full mode (new documents sampled, see 3); a new TCB whose TCDS data/ holds: diff mode (`tcb-rebased`) |
| `versions-removed` | why did it go? | you: find the reason (dry-run flag, `suppress` row) |
| `markup-lost` | was data/'s markup wrong? | **hold back** unless reading shows it was |
| `markup-only` / `layout-only` | words unchanged (machine-checked): is the new markup or layout right? | reader, diff mode, a sample |
| `figure-lines` | the only word change is `[[figure <id>]]` marks added, removed or moved | `figcheck.py` (step 2d), no diff item |
| `basis-lines` / `references` | is each added, removed or re-parsed line right? | reader, diff mode: every one |
| `tcds-revision` | the TCB's revision, date or URL changed | `fields.py` for the fields; any basis change is `basis-lines` |
| deviation `new-file` | is the record what its listing says? | `fields.py`, every field (and every field the listing prints that the record leaves out); readers get a sample of whole records plus field samples |
| deviation `fields-only` | is each changed field (citations included) right? | `fields.py`, as above |

**Deviation records** (`data/deviations/{issuer}/{record_id}.json`) are link-only
metadata from the regulator's listing (docs/DATA_FORMAT.md §Deviation file),
so every change to one is a field change, named `deviation.<key>`. The source
is the cached listing, not the PDF: for FAA the DRS listing entry
(`input/cache/drs/deviations/{type}/pNNNN.json`, matched by docUniqueId), for
EASA the detail page (`input/cache/easa_deviations/detail/{key}.html`). See
`listing.py`.

**Figures** (`$ST/figures/{issuer}/{document}/`: images plus
`_figures.json`, docs/DATA_FORMAT.md §Figures) are images, not text:
`delta.py` doesn't see the images. `figcheck.py` checks every one (step 2d),
and readers look only at its flags and a sample: at the image itself, never
at text describing it. A hunk that only adds or moves figure lines is
`figure-lines`. A hunk where words go as a figure line comes in is `words`:
the extractor removes the figure's printed labels from the text, and the
diff reader checks that the removed words are the figure's labels.

The dry runs flag `VERSIONS n → m` (also in
`tools/out/reports/promote_version_counts.tsv`). Each one needs a reason (a
spurious version collapsing, a real amendment, a `suppress` row) before you
accept the file.

## 2. Automated checks

**a. Field values.**

```bash
uv run python $D/fields.py --staged $ST --delta $S/delta.jsonl > $S/fields.jsonl 2> $S/fields_summary.txt
```

Each line is one distinct check (the same value against the same source in
many files is one line): `ok`, `flag` or `unverifiable` (no verifier for that
field, or no source text). Verifier kinds are in `fields.py` (`FIELDS`). A
new field the schema gains is `unverifiable` until it gets a line there, so
it is read. That is the safe default. If a run shows a new field read many
times over, suggest a verifier to the user (it's a skill change, not a
pipeline change).

Deviation fields use two kinds from `listing.py`. `listed` (title, number,
applicant, make, model, regulation_ref, disposition, published_on): equal to
the value under the field's DRS label, or on the EASA page; an absent field
passes only when the listing prints nothing there. `derived` (kind, stage,
source_url, final, citations, citation_gaps): the listing type, the DRS view
URL or canonical link, a `final` that names a final record of the same kind
and docket, citation numbers that the title, number or regulation_ref names.
EASA `stage` can't be decided by script (EASA labels files inconsistently),
so it passes with a note unless the page says "with final publication", and
is sampled. Many deviation flags with one note mean a verifier or a pipeline
bug: look at `fields_summary.txt` before planning the reading.

`publication_cite` on a version that a reviewed cite override covers (CAR:
`tools/overrides/car_cites.tsv`) uses the kind `cited` from `cites.py`
instead of `verbatim`. These Federal Register cites aren't in the extracted
text. Each override row was checked against its page image when it was
written, so the script checks that the right row's cite is on each version,
that the row agrees with its evidence and with our FR copy (volume, printed
page, Part heading), and that the provision's section number is in the FR
document at that cite. The section check is the one that catches a version
on the wrong revision (about 96% of versions moved to the wrong revision's
cite flag) or a provision the amendment doesn't contain. One check line per
revision, so hundreds of versions come down to about 20 lines.

**b. Does the result build?** Overlay staged on a copy of data/ (orphans
stay, as with promote) and build it. Build data/ as well for comparison:

```bash
cp -r data $S/cand
for t in documents aircraft deviations figures; do
  [ -d $ST/$t ] && mkdir -p $S/cand/$t && cp -r $ST/$t/. $S/cand/$t/
done
uv run python build.py --data-dir $S/cand --out $S/cand.sqlite   # report: $S/cand_report.json
uv run python build.py --out $S/base.sqlite                     # report: $S/base_report.json
```

If the candidate fails to build, or has more unresolved references than
data/, **promote nothing**. Log a blocker with the build error and stop.
Compare the two reports' row counts, and explain any big drop.

**c. New damage.** Find hits the staged tree adds over data/:

```bash
uv run python $A/checks.py --root $ST --baseline-root data > $S/new_checks.tsv
uv run python -m scripts.scan_data --root $ST > $S/new_scan.tsv   # only hits not in the baseline
```

These cover documents and aircraft only; deviation records are covered by
`fields.py` and by the build (path vs identity, citations resolve, `cited`
slices printed, `final` is a final record of the same kind).

Every hit in these two files is new. `batches.py` attaches them to their
items (by designator for versions, by file for aircraft) and makes those
items must-read. A confirmed one is a blocker for its file. Hits that are
plainly expected (e.g. `regulation-no-refs` on a Part with no document in
data/) can be noted and dismissed without reading.

**d. Figures.**

```bash
uv run python $D/figcheck.py --staged $ST --panels $S/panels \
    > $S/figures.jsonl 2> $S/figures_summary.txt
```

One line per staged figure, checked against the documents promotion would
leave (data/ with `$ST/documents` on top). For every figure: the image
exists, its SHA-256 and header match its entry, a figure line places it, and
it is `new`, `changed` or `same` as data/. New and changed figures cut from
a PDF (`source_locator` `<file> p.N bbox …`) also get these checks: the page
exists and the bbox is on it; `cut-<side>` (ink runs across the crop's edge,
so the drawing is cut short); `text-crosses-edge` / `prose-inside` (the crop
cuts a text line or holds body text); `placement` (the words before the
figure line aren't on the pages up to N; checked once per run of
consecutive figures). Web figures (FAA) must equal their cached download in
`input/cache/figures/`. Page N is rendered at 50 dpi into `$S/panels/` for
the readers.

Verdicts: `error` (the build fails on it, so 2b fails too; a blocker for
the document), `flag`, `unverifiable`, `ok`. Read `figures_summary.txt`
before planning. Many flags of one kind in one PDF mean one extractor
defect (2026-12-05: CS25-3/-7/-11 drawings cut into horizontal strips,
about 90 figures). `batches.py` reads three of each such group and lists
the rest as capped. The readers' verdict on those three decides the whole
group.

**e. Duplicate figures** (report only, never a reason to hold):

```bash
uv run python $D/figsimilar.py --staged $ST --items $S/batches/dup_figures.jsonl \
    > $S/fig_similar.tsv 2> $S/fig_similar_summary.txt
```

This compares the new staged figures with each other and with data/figures/
(what the database holds). `exact`: the same bytes in two documents. `near`:
the same picture in different bytes (64-bit difference hash within 6 bits,
aspect within 8%), such as one drawing re-cut from each amendment's PDF, or
an EASA CS figure that FAA prints too. These are candidates for a later
consolidation task. Don't merge, drop or rename anything here. When there
are `near` clusters, `dup_figures.jsonl` holds up to 8 of them (clusters
that span documents first). Dispatch it as one more figure-mode reader
(after `batches.py`, which writes the same folder). It answers same figure
or different for each member, which keeps the threshold honest. Its token use counts in
the run's estimate.

## 3. Plan the reading, within a budget

```bash
uv run python $D/batches.py --staged $ST --delta $S/delta.jsonl \
    --fields $S/fields.jsonl --figures $S/figures.jsonl \
    --hits $S/new_checks.tsv --hits $S/new_scan.tsv --out-dir $S/batches \
    ${SCOPE:+--scope $SCOPE}
```

It builds items in four modes (see `items.py`, `figitems.py`, and the modes
in READER.md):

- **field**: every field flag and unverifiable field, plus a sample of 20
  passes per verbatim/date field, stratified by manufacturer or document.
  No miss in 20 means a script missing ≥15% of bad values would have gone
  unnoticed about 4% of the time (0.85²⁰).
- **diff**: each changed version or TCB, with only the changed hunks or
  lines, the data/ side, and a source slice (page and lines) for each.
  Also new content with a known-good base (`baseline.py`): an `amended`
  version against the version before it, a `tcb-rebased` TCB against the
  closest copy of its TCDS (same revision on another model first, else the
  latest revision). Either falls back to full mode when over half of it
  differs from the base. And `pattern` items (`patterns.py`): a word
  substitution seen at least 5 times in one document is one item with 3
  sampled occurrences (spread across files); the hunks it covers leave
  their items, and an item left with none isn't read. Items with a new
  check hit keep every hunk. Members: `$S/batches/patterns.json`.
  Identical changes across files (one TCDS shared by many models) are one
  item, and so is the same change in several versions of one document (a
  layout fix applied to every amendment): the item lists the other versions
  (`also`) and gives source slices from the first and the last.
- **full**: new content (new or added versions, a TCB not in data/, a new
  deviation record with its listing excerpt). A new TCB that is
  byte-identical to one already in data/ is skipped.
- **figure**: one new or changed figure: the image, its source page at 50
  dpi with the bbox in pixels (or, for a web figure, the cached download),
  figcheck's flags, and the text around the figure line.

Always read: words (the hunks no pattern covers), pattern samples, amended
and tcb-rebased diffs, versions-added with no base, basis-line diffs, new or
added TCBs with no base,
field flags (deviation ones included), figure flags and unverifiable
figures (at most 3 per source PDF and flag kind; the rest are listed in
`plan.json` `figure_capped`), anything with a new hit. Sampled:
field passes (20 per field; deviation `listed` fields share one pool of 20,
and deviation stage, final and citations get 20 each; `cited` FR-cite
passes get `--cite-sample 4`, since the rows were reviewed once already and
the sample tests the script), layout-only and
markup-only (8 each), new-file document versions (all when ≤24, else 24
stratified), new deviation records (`--dev-sample 16`, stratified by issuer,
kind and stage), figures that passed (`--fig-sample 12` per document,
stratified by source PDF; at most 4 for web figures). Never read: pattern occurrences beyond the sample, text an `amended` or
`tcb-rebased` item carries unchanged from its base, verified fields beyond
the sample, new
deviation records beyond the sample, markup-lost (held), TCBs identical to
data/, `figure-lines` hunks, figures the same as in data/, figcheck errors.

**Before dispatching**, read `$S/batches/plan.json` and tell the user in one
line: items, batches, estimated tokens, and any downscale steps. The budget
is `--budget 400000` (target), `--hard-stop 800000`. Over the budget,
`batches.py` shrinks the samples (layout/markup, then figures, then field
passes, then new documents, then deviation records, then FR cites). If the must-read alone is over the hard stop, it writes no
batches and exits 3.

**Scopes.** Whenever the whole tree (at the full sample sizes) costs more
than the budget, `batches.py` also writes `$S/batches/scopes.json` and prints
a table (`scopes.py`): the tree split into runs of at most the budget, from
units that can't be split without losing context: a document with its figures,
an aircraft manufacturer group (new and changed files apart), a deviation
issuer. Documents come first, then aircraft, then deviations (a record that
cites a document goes after that document's scope; a held-back final record
holds back every proposed record naming it, wherever that sits). A unit over
the budget is split into `[main]` (the must-read) and `[samples]`; a unit
still over the budget is listed as too big. In that case, or after the exit
3, **ask the user** with AskUserQuestion: run scope 1 (name what it covers and
its estimate), pick another scope, or give an explicit larger `--budget`
(never above the hard stop) for a too-big unit. Don't make the choice for
them. Then run the whole procedure for that scope only:
`delta.py --scope $S/batches/scopes.json:N` (set `SCOPE=$S/batches/scopes.json:N`;
the step 1 and step 3 commands take it, and `fields.py` follows the filtered
delta), keeping `$S`. Steps 2b–2e check the whole tree, so run them once and
reuse their output across scopes. Log the scopes still to run in the header
line of the findings entry ("Next: scope 2 of 5: Bell, ~310k") so the next
session picks up from there; the staged tree and `scopes.json` must be
re-made then, since promoted files leave the delta.

`$S/batches/not_read.tsv` lists every changed file no item covers, and why.
That goes in the log.

**Batches** hold one source family's items across modes (a document with its
figures, a manufacturer group, an issuer), up to `--batch-tokens` 110000, so
one reader opens each source once. A batch file is named for its modes
(`batch_03_diff+field.jsonl`). Small leftovers of different families share a
batch.

Dispatch one **Sonnet** subagent per batch (`model: "sonnet"`,
general-purpose), at most 16 at once (`plan.json` `waves`; the harness
allows 20). Start the next wave as readers finish. Prompt:

> Read `.claude/skills/audit-data/reference/READER.md`: *Core*, *Output* and
> the sections for the modes in your batch: **<modes, from the file name>**
> (a figure-only batch reads only *Mode: figure*). Your batch is `$S/batches/<name>.jsonl`:
> staged changes about to be promoted into data/. For diff items, read the
> change, not the file: work from the hunks and their source slices; don't
> read the whole provision, TCDS or source document. Write your findings to
> `$S/findings/<name>.jsonl`. Patterns already known (don't suggest them as
> candidates): <the last run's Check candidates line from
> reviews/DATA_FINDINGS.md>.

Wait for all of them to finish. Collect `$S/findings/*.jsonl`. Note each
reader's token use from its completion notice, for the log. Drop findings
with no source excerpt or reference. If a blocker has low confidence, send it
to a second Sonnet reader with just that item before you act on it.

**Field-sample misses.** If a reader finds a `field-sample` value wrong, the
script missed it. Log a finding against the verifier, then re-run
`batches.py` with `--field-sample 40 --seed 1` and read the new field batch
only (one more reader). Two misses: say in the log that the script's passes
for that field can't be relied on, and suggest a fix.

## 4. Decide

Hold back a file when it has any of:

- a confirmed `blocker` that isn't `pre_existing` (the staged version
  regresses, or new content is wrong);
- `markup-lost` that no reading justifies;
- versions removed, or a `VERSIONS` flag, with no reason found;
- a confirmed new hit from step 2c;
- a confirmed regression in a `pattern` sample: hold every file in that
  pattern's `relpaths` (`$S/batches/patterns.json`). A substitution wrong
  once is a rule bug; log it as one finding;
- a figcheck `error` (the build fails), or a confirmed figure problem: a
  figure in the wrong place (`blocker`), or one cut short or holding body
  text (`major`, but new damage: hold it). Hold the files that place the
  figure. In a capped flag group, two or more confirmed readings hold the
  whole group, and none confirmed accepts it;
- (deviation) a field a reader confirms the listing contradicts, when it
  misleads (wrong number, title, stage or `final` link).

Deviation records depend on each other: holding back a final record means
holding back every proposed record whose `final` names it, or the build
fails. Citations name document provisions: a record citing a provision that
is held back (or not yet in data/) fails the build too, so check
`$S/cand_report.json` against what you hold.

Promote everything else, including files with `major`/`minor` problems and
field values a reader found wrong but not misleading (e.g. a holder missing
its legal suffix): staged is no worse than data/ there, and the findings go
in the log.

**Stop the whole promotion** (promote nothing) if the build failed, or if
blockers are systemic: the same cause across many files, or over about 10% of
the items read. That's a pipeline bug for another session, not a per-file
decision.

## 5. Promote

Build an approved tree that holds only the files to promote, and promote
from it. Every conflict is pre-accepted, and stdin is closed, so nothing can
prompt:

```bash
mkdir -p $S/approved/documents $S/approved/aircraft $S/approved/deviations
# copy each approved staged file to the same relative path under $S/approved/,
# plus the _document.json of every document directory you copy into
# (unless its own delta removes revisions you haven't explained)
uv run python -m tools.s03_promote.promote --staged $S/approved/documents \
    --accept <relpath> ... --dry-run </dev/null      # check: only the approved files
uv run python -m tools.s03_promote.promote --staged $S/approved/documents \
    --accept <relpath> ... </dev/null
uv run python -m tools.s03_promote.promote --aircraft --staged $S/approved/aircraft \
    --accept <relpath> ... </dev/null
uv run python -m tools.s03_promote.promote --deviations --staged $S/approved/deviations \
    --accept <relpath> ... </dev/null
uv run python $D/approved_figures.py --approved $S/approved --staged $ST \
    > $S/approved_figures.txt                 # the --accept paths, one per line
uv run python -m tools.s03_promote.promote --figures --staged $S/approved/figures \
    $(sed 's/^/--accept /' $S/approved_figures.txt) </dev/null
```

Figures go with their documents. The build fails both on a figure line whose
image isn't in data/figures/ and on a listed image no figure line places.
`approved_figures.py` writes each approved `figures/{issuer}/{document}/`
to hold exactly the images that data/ plus the approved documents place
(from `$ST/figures` or data/), with `_figures.json` to match. Run it once
the approved documents are in place. Promote figures after documents and
before the build.

`--accept` paths are relative to `data/documents/` (or `data/aircraft/`,
`data/deviations/`), one per changed file. New files need no `--accept`. The orphan list from a run
against the approved tree is meaningless, because the tree is partial. Use the
orphans from step 1.

Afterwards:

```bash
$P --staged $ST/documents --dry-run </dev/null   # only held-back files left
$P --deviations --staged $ST/deviations --dry-run </dev/null   # likewise
mkdir -p $S/after
$P --figures --staged $ST/figures --dry-run --reports-dir $S/after </dev/null \
    > $S/after/dry_figures.txt 2>&1          # only held-back figures; fresh orphan list
```

**Figure orphans.** The new `_figures.json` drops figures a
re-stage no longer places, but their image files stay, and the build fails on
each one ("a file the manifest does not list"). Classify the orphan list from
the full-tree dry run just above (not step 1's, not the approved-tree run's),
after documents and figures are promoted, so a figure the new data/ manifest
dropped counts as unreferenced:

```bash
uv run python build.py --check 2> $S/after/check1.txt   # see below
uv run python $D/figorphans.py --orphans $S/after/promote_orphans_figures.tsv \
    --staged $ST > $S/after/fig_orphans.tsv 2> $S/after/fig_orphans.txt
awk -F'\t' '$1=="SAFE"{print $2}' $S/after/fig_orphans.tsv > $S/after/safe.txt
```

An orphan is SAFE only if its id appears in no data/ `_figures.json`, no
data/ document and no staged JSON (documents, aircraft, figures); everything
else is UNSAFE, with the files that reference it (typically figures of held
files, which data/ documents still use).

`check1.txt` must be clean apart from `a file the manifest does not list`
lines, each naming a path in `safe.txt`. Any other fault, or that fault on an
UNSAFE path: delete nothing, stop and report it. Otherwise delete exactly the
SAFE paths and check again:

```bash
xargs -d '\n' -r rm -- < $S/after/safe.txt
uv run python build.py --check                # must pass
uv run python build.py                        # must pass, zero unresolved
```

Report the deleted SAFE paths and the `build.py --check` result. List the
UNSAFE ones (from `fig_orphans.txt`, with their reasons) for the user,
unchanged. Never delete an orphan of documents, aircraft, deviations or
relations: those stay list-only.

## 6. Log and report

Append one run to `reviews/DATA_FINDINGS.md` in the format in
`.claude/skills/audit-data/reference/LOG.md`. The header gives the delta
classes, what scripts checked (fields.py counts), what was read (items by
reason, from `plan.json`, and what was sampled; patterns with their
occurrence and file counts), estimated and actual
subagent tokens, files promoted, files held back (each with its finding ID),
SAFE figure orphans deleted, and orphans left for the user (UNSAFE
figure orphans with their reasons, and all other orphans). Then list the findings, grouped by cause.
Duplicate figures go in as one `minor` finding (category `figure-table`):
cluster counts from `fig_similar_summary.txt`, the reader's same/different
tally, the largest clusters (members and locators), and the command
that regenerates the full list (`figsimilar.py --staged …`), since `$S`
doesn't last.

Tell the user, briefly:
- what was promoted and what was held back, and why;
- how many findings were logged (blockers first), and the duplicate-figure
  clusters found (for consolidation later);
- estimated vs actual reading cost;
- that the changes in `data/` (and `data/promotion.json`) are uncommitted
  and ready for them to review and commit.

## Scripts

| Script | Does | Tests |
|---|---|---|
| `delta.py` | staged vs data/: classes, field changes, residual | `test_fields.py` |
| `fields.py` | verifies field changes by kind (verbatim, date, derived) | `test_fields.py` |
| `context.py` | finds a phrase in a local source copy; slice with page and lines | `test_fields.py` |
| `listing.py` | deviation records: cached listing entry, `listed` and `derived` verifiers | `test_fields.py` |
| `cites.py` | `cited`: FR cites from a reviewed override, checked against the FR copy | `test_cites.py` |
| `items.py` | builds field/diff/full items from a delta row (deviation records too); dedup | `test_batches.py` |
| `baseline.py` | known-good bases in data/ for new content: the version before an added version, the closest copy of a new TCB's TCDS | `test_baseline.py` |
| `patterns.py` | folds a word substitution repeated in one document into one sampled `pattern` item | `test_baseline.py` |
| `batches.py` | selection, sampling, cost estimate, downscale, packing | `test_batches.py` |
| `packing.py` | cost estimate, family packing across modes, weighted item limits | `test_batches.py` |
| `scopes.py` | splits an over-budget tree into scopes; scope filters for delta.py and batches.py | `test_batches.py` |
| `figcheck.py` | every staged figure: files, placement, PDF crop edges and text, web bytes; page panels | `test_figcheck.py` |
| `figpdf.py` | poppler helpers for figcheck (page size, text boxes, ink across an edge, renders) | `test_figcheck.py` |
| `figitems.py` | figure items from figures.jsonl: flags (capped per group) and the sample | `test_figcheck.py` |
| `figsimilar.py` | exact and near-duplicate figures, staged and data/ (report only) | `test_figcheck.py` |
| `approved_figures.py` | the approved figures tree, matching the approved documents | `test_figcheck.py` |

```bash
uv run pytest .claude/skills/promote-staged/scripts/   # with PYTHONPATH as above; needs poppler, ImageMagick
```

Cost constants (`READER_OVERHEAD`, `BASE` in `packing.py`) are estimates
calibrated on the 2026-11-13 run; the 110k batches and the family packing
(2026-12-07) have not had a real run yet, so the first one recalibrates them
(ISSUES PROC-22). A `pattern` item is costed as `BASE["diff"]` per sample,
a guess until a run has one. When a run's actual tokens differ from the
estimate by more than a third, say so in the log so they can be adjusted.
