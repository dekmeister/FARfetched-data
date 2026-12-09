"""Choose what readers read for a promotion, estimate the cost, write batches.

Inputs: delta.jsonl (delta.py), fields.jsonl (fields.py), figures.jsonl
(figcheck.py) and the new-hit files from checks.py / scan_data.py. Items are
built by items.py (modes diff, full, field) and figitems.py (mode figure);
see there and READER.md.

Known-good bases (baseline.py): an added version whose previous version is
in data/ is an `amended` diff against it, and a new TCB whose TCDS is in
data/ a `tcb-rebased` diff against the closest copy, instead of a full read.
Rewrite patterns (patterns.py): a substitution repeated at least
patterns.MIN_OCCURRENCES times in one document's word hunks is one `pattern`
item of patterns.SAMPLE occurrences; the hunks it covers leave their items,
and items left empty are not read. Members: OUT_DIR/patterns.json.

What is read:
  always    words (less the hunks a pattern covers), pattern samples,
            amended and tcb-rebased diffs, versions-added and new or added
            TCBs with no base, basis-lines / references diffs, field flags and unverifiable fields, figure flags and
            unverifiable figures, and any item with a new check hit;
  sampled   --field-sample passes per verbatim/date field (stratified by
            directory), and as many over all `listed` deviation fields
            together and per judgement field (SAMPLED_FIELDS), --cite-sample
            `cited` publication_cite passes (override rows already reviewed
            once; the sample tests the script), --class-sample
            each of layout-only and markup-only, new-file document versions
            (all when ≤ --new-docs, else that many stratified, hits always),
            --dev-sample new deviation records (stratified by issuer, kind
            and stage), --fig-sample new or changed figures per document
            that passed figcheck (stratified by source PDF; web figures at
            most figitems.WEB_SAMPLE);
  never     fields-only files whose fields all passed (beyond the sample),
            new deviation records beyond the sample (every field is checked by
            script against the listing),
            markup-lost (held back by rule), TCBs identical to data/,
            figure-lines hunks (the figure is covered by figcheck), figures
            the same as in data/, figcheck errors (the build fails on them).

Cost: each item gets an estimate (BASE[mode] + payload chars / 4 tokens), each
batch READER_OVERHEAD on top. Calibrated on the 2026-11-13 run: 23 readers,
~2.23M tokens, ~97k per batch of 8 whole-TCDS items (~9k payload tokens).
Recalibrated on the 2026-11-14 run (CAR text diffs): 13 readers, ~886k tokens
against an estimate of ~691k (+28%). Diff batches of 12 items ran ~66k each
(estimated ~55k); the one field batch of 20 items (mostly cite flags that
needed page images) ran 96k (estimated 40k). BASE["diff"] and BASE["field"]
were raised to match.
Recalibrated again on the 2026-11-14 fifth run (13 items, 3 readers): ~167k
against an estimate of ~109k (+53%). The diff batch (10 items) ran 59k, as
estimated; the 1-item field batch ran 52k (est. 24k) and the 2-item full
batch 55k (est. 26k). Small batches cost far more than the fixed overhead
assumed: READER_OVERHEAD went 20k -> 40k, BASE["full-doc"] 3k -> 8k and
BASE["diff"] 3.4k -> 2k, so big diff batches stay near actual.
Figure batches recalibrated 2026-12-06 (EASA figures): five 10-item batches
ran 75k-94k (mean 82k) against ~59k: BASE["figure"] 1.5k -> 3.7k.
Batches are packed by source family across modes (packing.py: one reader gets
a document's, a manufacturer group's or an issuer's field, diff, full and
figure items) up to --batch-tokens (110k since 2026-12-07; MAX_ITEMS weights
the item count per mode). The same change in several versions of one document
is one item (items.merge_same_hunks). If the total
is over --budget, the optional samples shrink step by step (DOWNSCALE). If
the must-read alone is over --hard-stop, nothing is written and the exit
code is 3: the change is pipeline-sized, so ask the user to split it.
When the whole tree costs more than --budget (also then), scopes.py splits it
into runs that each fit: OUT_DIR/scopes.json and a table on stderr. Run one
with `--scope scopes.json:N` (delta.py takes the same flag).

    PYTHONPATH=.:.claude/skills/audit-data/scripts uv run python \\
        .claude/skills/promote-staged/scripts/batches.py \\
        --delta $S/delta.jsonl --fields $S/fields.jsonl \\
        --hits $S/new_checks.tsv --hits $S/new_scan.tsv --out-dir $S/batches

Writes OUT_DIR/batch_NN_<modes>.jsonl (modes joined by +), OUT_DIR/plan.json (counts, estimate,
downscale steps, batches, dispatch waves) and OUT_DIR/not_read.tsv (every
changed file no item covers, and why). Summary on stderr. Read-only outside
OUT_DIR.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from items import (  # noqa: E402
    aircraft_items,
    dedup,
    deviation_item,
    document_items,
    field_excerpt,
    merge_same_hunks,
    tcb_index,
)
from baseline import tcds_index  # noqa: E402
from packing import (  # noqa: E402,F401
    BASE,
    DEFAULT_BATCH_TOKENS,
    MAX_ITEMS,
    MODES,
    READER_OVERHEAD,
    est,
    modes_of,
    pack,
    total,
)
from sample import round_robin  # noqa: E402

import figitems  # noqa: E402
import patterns  # noqa: E402
import scopes  # noqa: E402

WAVE = 16  # readers dispatched at once (the harness allows 20)
ALWAYS = {
    "words",
    "pattern",
    "amended",
    "tcb-rebased",
    "versions-added",
    "basis-lines",
    "references",
    "tcb-added",
    "field-flag",
    "figure-flag",
}
SAMPLED_FIELD_KINDS = {"verbatim", "date"}
# all `listed` deviation fields share one sample: they are one exact rule
LISTED_POOL = "deviation listed fields"
# derived fields whose script check is partial: their passes are sampled too
SAMPLED_FIELDS = {"deviation.stage", "deviation.final", "deviation.citations"}
# publication_cite passes from a reviewed cite override (fields.py `cited`)
CITED_POOL = "publication_cite (cited)"
# (setting, value) applied in order while the estimate is over --budget
DOWNSCALE = [
    ("class_sample", 4),
    ("fig_sample", 6),
    ("field_sample", 10),
    ("new_docs", 8),
    ("dev_sample", 8),
    ("cite_sample", 2),
    ("class_sample", 0),
    ("fig_sample", 3),
    ("field_sample", 5),
    ("new_docs", 0),
    ("dev_sample", 0),
]


def load_hits(paths: list[Path]) -> dict[tuple[str, str], list[str]]:
    """(relpath, locator) → hit summaries, from checks.py or scan_data.py rows.
    The locator is the designator for a version; aircraft hits match by file."""
    hits: dict[tuple[str, str], list[str]] = defaultdict(list)
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = line.split("\t")
            if cells[0] == "check" or len(cells) < 4:
                continue
            if "/" in cells[1]:  # checks.py: check, relpath, locator, detail
                rel, loc = cells[1], cells[2]
                note = f"{cells[0]} {cells[2]}: {cells[3][:150]}"
            else:  # scan_data.py: check, issuer, document, key, designator, ...
                rel = f"documents/{cells[1].lower()}/{cells[2]}/{cells[3]}.json"
                loc = cells[4]
                note = f"{cells[0]} {cells[4]}: {' '.join(cells[5:])[:150]}"
            key = (rel, loc if rel.startswith("documents/") else "")
            if note not in hits[key]:
                hits[key].append(note)
    return hits


def field_items(path: Path | None) -> tuple[list[dict], dict[str, list[dict]]]:
    """(must-read flags, passes by field) from fields.jsonl."""
    flags: list[dict[str, Any]] = []
    passes: dict[str, list[dict[str, Any]]] = defaultdict(list)
    if path is None:
        return flags, passes
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        item = {
            "mode": "field",
            "relpath": r["relpaths"][0],
            "relpaths": r["relpaths"],
            "field": r["field"],
            "where": r["where"],
            "old": r["old"],
            "new": r["new"],
            "check": f"{r['status']}: {r['note']}".rstrip(": "),
            "source": r["source"],
            "group": r["relpaths"][0].split("/")[1],
            "source_key": r["source"] or r["relpaths"][0],
        }
        if r["status"] != "ok":
            item["reason"] = "field-flag"
            item["excerpt"] = (
                r["excerpt"]
                if r["kind"] == "cited"
                else field_excerpt(r["source"], str(r["new"] or "")) or r["excerpt"]
            )
            flags.append(item)
        elif r["kind"] == "cited":
            item["reason"] = "field-sample"
            item["excerpt"] = r["excerpt"]
            passes[CITED_POOL].append(item)
        elif r["kind"] == "listed":
            item["reason"] = "field-sample"
            item["excerpt"] = r["excerpt"]
            passes[LISTED_POOL].append(item)
        elif r["kind"] in SAMPLED_FIELD_KINDS or r["field"] in SAMPLED_FIELDS:
            item["reason"] = "field-sample"
            item["excerpt"] = r["excerpt"]
            passes[r["field"]].append(item)
    return flags, passes


def stratified(items: list[dict], n: int, rng: random.Random) -> list[dict]:
    pools: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        pools[it["group"]].append(it)
    return round_robin(pools, n, rng)


def select(pools: dict[str, Any], s: dict[str, int], seed: int) -> list[dict]:
    rng = random.Random(seed)
    picked = list(pools["must"])
    for name, items in pools["fields"].items():
        n = s.get("cite_sample", 4) if name == CITED_POOL else s["field_sample"]
        picked += stratified(items, n, rng)
    for cls in ("layout-only", "markup-only"):
        picked += stratified(pools["optional"][cls], s["class_sample"], rng)
    docs = pools["optional"]["new-file"]
    picked += (
        docs if len(docs) <= s["new_docs"] else stratified(docs, s["new_docs"], rng)
    )
    devs = pools["optional"].get("deviation-new", [])
    picked += stratified(devs, s["dev_sample"], rng)
    picked += figitems.sample(pools.get("figures", {}), s.get("fig_sample", 12), rng)
    return picked


def build_pools(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict], dict]:
    rows = [
        json.loads(ln) for ln in args.delta.read_text(encoding="utf-8").splitlines()
    ]
    known = tcb_index(args.data)
    bases = tcds_index(args.data)
    hits = load_hits(args.hits)
    items: list[dict[str, Any]] = []
    notes: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["kind"] == "document":
            items += document_items(row, args.staged, args.data)
        elif row["kind"] == "deviation":
            if (dev := deviation_item(row, args.staged)) is not None:
                items.append(dev)
        else:
            its, nts = aircraft_items(row, args.staged, known, bases)
            items += its
            notes[row["relpath"]] += nts
    flags, passes = field_items(args.fields)
    fig_must, fig_pools, fig_errors, fig_capped = figitems.load(args.figures)
    pools: dict[str, Any] = {
        "must": [],
        "fields": passes,
        "optional": defaultdict(list),
        "figures": fig_pools,
        "figure_errors": fig_errors,
        "figure_capped": fig_capped,
        "patterns": [],
    }
    items = dedup(merge_same_hunks(items))
    for it in items + flags + fig_must:
        loc = it.get("designator", "") if it["relpath"].startswith("documents/") else ""
        if found := [h for rel in it["relpaths"] for h in hits.get((rel, loc), [])]:
            it["hits"] = found
    items, pools["patterns"] = patterns.fold(items, random.Random(args.seed))
    for it in items + pools["patterns"] + flags + fig_must:
        if (
            it.get("hits")
            or it["reason"] in ALWAYS
            or it["mode"] == "full"
            and it["relpath"].startswith("aircraft/")
        ):
            pools["must"].append(it)
        else:
            pools["optional"][it["reason"]].append(it)
    if args.scope:
        entries = scopes.load_scope(args.scope)
        pools = apply_scope(pools, entries)
        keep = scopes.prefixes_of(entries)
        rows = [r for r in rows if scopes.matches(r["relpath"], keep)]
    return pools, rows, notes


def apply_scope(pools: dict[str, Any], entries: list[dict]) -> dict[str, Any]:
    """Keep the pool items that belong to the scope (path and part)."""

    def keep(its: list[dict]) -> list[dict]:
        return [i for i in its if scopes.allows(i, entries)]

    return {
        **pools,
        "must": keep(pools["must"]),
        "fields": {k: keep(v) for k, v in pools["fields"].items()},
        "optional": defaultdict(
            list, {k: keep(v) for k, v in pools["optional"].items()}
        ),
        "figures": {k: keep(v) for k, v in pools["figures"].items()},
    }


def _why(rel: str, cls: set[str], failed: set[str], notes: dict) -> str:
    """Why a changed file is covered by no reading item."""
    if rel.endswith("/_document.json") and "fields-only" not in cls:
        return "index file (revision list): checked by the build"
    if "markup-lost" in cls:
        return "hold: markup-lost"
    if cls <= {"figure-lines"}:
        return "figure lines: covered by figcheck"
    if "fields-only" in cls:
        if rel in failed:
            return "fields: script flagged (see fields.jsonl)"
        return "fields: verified by script"
    if notes.get(rel):
        return "; ".join(notes[rel])
    if "versions-removed" in cls:
        return "versions removed: needs a reason"
    if rel.startswith("deviations/"):
        if rel in failed:
            return "deviation: script flagged a field (see fields.jsonl)"
        return "deviation: every field checked by script, not sampled"
    return "not sampled: " + ",".join(sorted(cls))


def not_read(
    rows: list[dict], picked: list[dict], fields: Path | None, notes: dict
) -> list[str]:
    covered = {rel for it in picked for rel in it["relpaths"]}
    failed: set[str] = set()
    if fields:
        for ln in fields.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            if r["status"] != "ok":
                failed.update(r["relpaths"])
    return [
        f"{row['relpath']}\t{_why(row['relpath'], set(row['class']), failed, notes)}"
        for row in rows
        if row["relpath"] not in covered
    ]


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--delta", type=Path, required=True)
    p.add_argument("--fields", type=Path, help="fields.jsonl from fields.py")
    p.add_argument("--figures", type=Path, help="figures.jsonl from figcheck.py")
    p.add_argument("--hits", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--staged", type=Path, default=Path("tools/out/staged"))
    p.add_argument("--data", type=Path, default=Path("data"))
    p.add_argument("--batch-tokens", type=int, default=DEFAULT_BATCH_TOKENS)
    p.add_argument("--scope", metavar="scopes.json:N", help="read only scope N")
    p.add_argument("--budget", type=int, default=400_000)
    p.add_argument("--hard-stop", type=int, default=800_000)
    p.add_argument("--field-sample", type=int, default=20)
    p.add_argument("--cite-sample", type=int, default=4)
    p.add_argument("--class-sample", type=int, default=8)
    p.add_argument("--new-docs", type=int, default=24)
    p.add_argument("--dev-sample", type=int, default=16)
    p.add_argument("--fig-sample", type=int, default=12)
    p.add_argument("--seed", type=int, default=0)
    return p.parse_args(argv)


def default_settings(args: argparse.Namespace) -> dict[str, int]:
    return {
        "field_sample": args.field_sample,
        "cite_sample": args.cite_sample,
        "class_sample": args.class_sample,
        "new_docs": args.new_docs,
        "dev_sample": args.dev_sample,
        "fig_sample": args.fig_sample,
    }


def plan_batches(
    args: argparse.Namespace, pools: dict
) -> tuple[list[list[dict]], dict, list[str]]:
    s = default_settings(args)
    steps: list[str] = []
    batches = pack(select(pools, s, args.seed), args.batch_tokens)
    for name, value in DOWNSCALE:
        if total(batches) <= args.budget:
            break
        if s[name] > value:
            s[name] = value
            steps.append(f"{name}={value}")
            batches = pack(select(pools, s, args.seed), args.batch_tokens)
    return batches, s, steps


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    pools, rows, notes = build_pools(args)
    batches, settings, steps = plan_batches(args, pools)
    must_cost = total(pack(pools["must"], args.batch_tokens))
    picked = [i for b in batches for i in b]
    estimate = total(batches)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    reasons = Counter(i["reason"] for i in picked)
    available = Counter(i["reason"] for i in pools["must"])
    for cls, its in [
        *pools["optional"].items(),
        *(("field-sample", v) for v in pools["fields"].values()),
        *(("figure-sample", v) for v in pools["figures"].values()),
    ]:
        available[cls] += len(its)
    plan = {
        "estimate_tokens": estimate,
        "must_read_tokens": must_cost,
        "budget": args.budget,
        "hard_stop": args.hard_stop,
        "settings": settings,
        "downscale_steps": steps,
        "items_by_reason": {
            k: [reasons.get(k, 0), n] for k, n in sorted(available.items())
        },
        "batches": [
            {
                "n": n,
                "mode": "+".join(modes_of(b)),
                "items": len(b),
                "est": READER_OVERHEAD + sum(est(i) for i in b),
            }
            for n, b in enumerate(batches, 1)
        ],
        "waves": -(-len(batches) // WAVE),
        "scope": args.scope,
        "figure_errors": len(pools["figure_errors"]),
        # flag group -> figures not read: decided with the group's readings
        "figure_capped": pools["figure_capped"],
        "patterns": len([i for i in picked if i["reason"] == "pattern"]),
    }
    if (
        not args.scope
        and total(
            pack(select(pools, default_settings(args), args.seed), args.batch_tokens)
        )
        > args.budget
    ):
        split = scopes.build(
            select(pools, default_settings(args), args.seed),
            rows,
            args.budget,
            args.batch_tokens,
        )
        (args.out_dir / "scopes.json").write_text(
            json.dumps(split, indent=1) + "\n", encoding="utf-8"
        )
        print(scopes.table(split), file=sys.stderr)
    pats = [i for i in picked if i["reason"] == "pattern"]
    (args.out_dir / "patterns.json").write_text(
        json.dumps(
            [
                {
                    "group": i["group"],
                    **i["pattern"],
                    "occurrences": i["occurrences"],
                    "relpaths": i["relpaths"],
                }
                for i in pats
            ],
            indent=1,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.out_dir / "plan.json").write_text(
        json.dumps(plan, indent=1) + "\n", encoding="utf-8"
    )
    if must_cost > args.hard_stop:
        print(
            f"STOP: must-read alone is ~{must_cost:,} tokens, over the hard stop {args.hard_stop:,}. No batches written; ask the user to split the promotion.",
            file=sys.stderr,
        )
        return 3
    for n, b in enumerate(batches, 1):
        with (args.out_dir / f"batch_{n:02}_{'+'.join(modes_of(b))}.jsonl").open(
            "w", encoding="utf-8"
        ) as fh:
            for i, item in enumerate(b, 1):
                item = {
                    "id": f"{n:02}.{i:02}",
                    **{
                        k: v
                        for k, v in item.items()
                        if k not in ("group", "source_key")
                        # a pattern's members are in patterns.json
                        and not (k == "relpaths" and item["reason"] == "pattern")
                    },
                }
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    skipped = not_read(rows, picked, args.fields, notes)
    (args.out_dir / "not_read.tsv").write_text(
        "".join(f"{ln}\n" for ln in skipped), encoding="utf-8"
    )
    if pools["figure_errors"]:
        print(
            f"{len(pools['figure_errors'])} figcheck errors (the build fails on "
            "these; see figures.jsonl): hold back the documents they're in",
            file=sys.stderr,
        )
    for k, (got, n) in plan["items_by_reason"].items():
        print(f"{got:5} / {n:<5} {k}", file=sys.stderr)
    over = " OVER BUDGET" if estimate > args.budget else ""
    print(
        f"{len(picked)} items in {len(batches)} batches ({plan['waves']} waves of ≤{WAVE}); "
        f"estimate ~{estimate:,} tokens (budget {args.budget:,}){over}; "
        f"downscale: {', '.join(steps) or 'none'}; {len(skipped)} changed files not read",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
