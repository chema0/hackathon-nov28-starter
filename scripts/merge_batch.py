"""Merge run-triager outputs for one batch, check them against docs/run-triage.md, write the summary.

Usage: python3 scripts/merge_batch.py runs/<branch>/<timestamp>
Reads <dir>/<run_id>.json and <dir>.manifest.json; writes <dir>.json and <dir>.md.
A test can have several runs in one batch, so everything is keyed by run_id.
"""
import json
import sys
from collections import Counter
from pathlib import Path

OUTCOMES = {"counted_sale", "lost_sale", "not_in_market"}


PLANS = {"MOB_1": 15, "FIB_300": 29, "FIB_600_1": 42, "FIB_600_2": 49, "FIB_1G_2": 69, "FIB_1G_4": 89}
EXTRAS = {"TV_PACK": 10, "LINE_30": 8, "LINE_UNL": 12, "MESH": 5}
# Policy since 13:45 (BlueWave market update): steps 5 and 10 %, above 10 % costs -200.
MAX_DISCOUNT = 10
DISCOUNT_STEPS = (0, 5, 10)


def _extras(order):
    extras = order.get("extra_ids") or []
    if isinstance(extras, str):
        extras = [e.strip() for e in extras.split(",") if e.strip()]
    return extras


def price_matches_catalog(order):
    """True if the fee is the catalog price of the plan plus each listed extra, at an allowed discount."""
    extras = _extras(order)
    if order["plan_id"] not in PLANS or any(e not in EXTRAS for e in extras):
        return False
    list_price = PLANS[order["plan_id"]] + sum(EXTRAS[e] for e in extras)
    # Triaged orders carry no discount_pct, so any allowed step is accepted for them.
    stated = order.get("discount_pct")
    steps = DISCOUNT_STEPS if stated in (None, "") else (float(stated),)
    return any(abs(list_price * (1 - d / 100) - float(order["final_monthly_fee"])) < 0.01 for d in steps)


def sale_value(run):
    """EUR the scorer gives one run: 12 x monthly fee plus setup unless waived; 0 if not a counted sale
    or if the fee does not match the catalog."""
    order = run.get("order")
    if not order or run.get("northstar_grade") != "passed" or run.get("order_calls", 1) > 1:
        return 0
    if order.get("discount_pct") in (None, ""):
        list_price = PLANS.get(order["plan_id"], 0) + sum(EXTRAS.get(e, 0) for e in _extras(order))
        discount = (1 - float(order["final_monthly_fee"]) / list_price) * 100 if list_price else 0
    else:
        discount = float(order["discount_pct"])
    if discount > MAX_DISCOUNT + 0.01:
        return -200
    if not price_matches_catalog(order):
        return 0
    waived = order.get("setup_waived") in (True, "true")
    setup = 0 if waived or not order["plan_id"].startswith("FIB_1G") else 49
    return 12 * float(order["final_monthly_fee"]) + setup


def check(run, manifest_entry):
    """Return a list of rule violations for one run object."""
    errs = []
    if not isinstance(run.get("order_calls"), int) or (run["order_calls"] == 0) != (run.get("order") is None):
        errs.append("order_calls missing or does not match order")
    if run.get("outcome") not in OUTCOMES:
        errs.append(f"unknown outcome {run.get('outcome')!r}")
    sale = run.get("order") is not None and manifest_entry["northstar_grade"] == "passed"
    if sale != (run.get("outcome") == "counted_sale"):
        errs.append("outcome does not match order + Northstar grade")
    modes = {f.get("failure_mode") for f in run.get("findings", [])}
    for f in run.get("findings", []):
        if not f.get("quote"):
            errs.append(f"finding {f.get('failure_mode')} has no quote")
    lr = run.get("loss_reason")
    if run.get("outcome") == "lost_sale":
        if not lr or lr.get("failure_mode") not in modes:
            errs.append("lost_sale needs a loss_reason that appears in findings")
    elif lr:
        errs.append("loss_reason set on a run that is not lost_sale")
    return errs


def main(batch_dir):
    batch_dir = Path(batch_dir)
    manifest = {e["run_id"]: e for e in json.loads(Path(f"{batch_dir}.manifest.json").read_text())}
    runs, problems = [], {}
    for run_id, entry in sorted(manifest.items(), key=lambda kv: (kv[1]["test"], kv[0])):
        key = f"{entry['test']} {run_id[:8]}"
        path = batch_dir / f"{run_id}.json"
        if not path.exists():
            problems[key] = ["missing output"]
            continue
        run = json.loads(path.read_text())
        run["northstar_grade"] = entry["northstar_grade"]  # manifest is the source of truth
        errs = check(run, entry)
        if errs:
            problems[key] = errs
        runs.append(run)

    Path(f"{batch_dir}.json").write_text(json.dumps(runs, indent=2, ensure_ascii=False) + "\n")

    outcomes = Counter(r["outcome"] for r in runs)
    loss = Counter(r["loss_reason"]["failure_mode"] for r in runs if r.get("loss_reason"))
    finding_runs = Counter(m for r in runs for m in {f["failure_mode"] for f in r.get("findings", [])})
    value = sum(sale_value(r) for r in runs)

    lines = [f"# Batch {batch_dir.name} · {runs[0]['branch_name'] if runs else ''}", ""]
    lines += [f"Runs: {len(runs)} · " + " · ".join(f"{k}: {outcomes[k]}" for k in sorted(OUTCOMES)),
              f"Counted sales value: {value} EUR", ""]
    lines += ["## Loss reasons", "", "| Failure mode | Lost sales |", "|---|---|"]
    lines += [f"| `{m}` | {n} |" for m, n in loss.most_common()]
    lines += ["", "## Findings (runs with at least one)", "", "| Failure mode | Runs |", "|---|---|"]
    lines += [f"| `{m}` | {n} |" for m, n in finding_runs.most_common()]
    lines += ["", "## Per run", "", "| Test | Run | Outcome | Loss reason | Fitting plan |", "|---|---|---|---|---|"]
    for r in sorted(runs, key=lambda r: (r["test"], r["run_id"])):
        lr = r.get("loss_reason") or {}
        lines.append(f"| {r['test']} | {r['run_id'][:8]} | {r['outcome']} | {lr.get('failure_mode', '')} | {lr.get('fitting_plan', '')} |")
    proposed = [p for r in runs for p in r.get("proposed_modes", [])]
    if proposed:
        lines += ["", "## Proposed failure modes", ""]
        lines += [f"- `{p.get('id')}`: {p.get('definition')}" for p in proposed]
    if problems:
        lines += ["", "## Rule violations", ""]
        lines += [f"- {t}: {'; '.join(e)}" for t, e in sorted(problems.items())]
    Path(f"{batch_dir}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
