"""Merge run-triager outputs for one batch, check them against docs/run-triage.md, write the summary.

Usage: python3 scripts/merge_batch.py runs/<branch>/<timestamp>
Reads <dir>/*.json and <dir>.manifest.json; writes <dir>.json and <dir>.md.
"""
import json
import sys
from collections import Counter
from pathlib import Path

OUTCOMES = {"counted_sale", "lost_sale", "not_in_market"}


def check(run, manifest_entry):
    """Return a list of rule violations for one run object."""
    errs = []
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
    manifest = {e["test"]: e for e in json.loads(Path(f"{batch_dir}.manifest.json").read_text())}
    runs, problems = [], {}
    for test, entry in sorted(manifest.items()):
        path = batch_dir / f"{test}.json"
        if not path.exists():
            problems[test] = ["missing output"]
            continue
        run = json.loads(path.read_text())
        run["northstar_grade"] = entry["northstar_grade"]  # manifest is the source of truth
        errs = check(run, entry)
        if errs:
            problems[test] = errs
        runs.append(run)

    Path(f"{batch_dir}.json").write_text(json.dumps(runs, indent=2, ensure_ascii=False) + "\n")

    outcomes = Counter(r["outcome"] for r in runs)
    loss = Counter(r["loss_reason"]["failure_mode"] for r in runs if r.get("loss_reason"))
    finding_runs = Counter(m for r in runs for m in {f["failure_mode"] for f in r.get("findings", [])})
    value = sum(
        12 * r["order"]["final_monthly_fee"] + (0 if r["order"].get("setup_waived") in (True, "true") else
                                                 49 if r["order"]["plan_id"].startswith("FIB_1G") else 0)
        for r in runs if r["outcome"] == "counted_sale"
    )

    lines = [f"# Batch {batch_dir.name} · {runs[0]['branch_name'] if runs else ''}", ""]
    lines += [f"Runs: {len(runs)} · " + " · ".join(f"{k}: {outcomes[k]}" for k in sorted(OUTCOMES)),
              f"Counted sales value: {value} EUR", ""]
    lines += ["## Loss reasons", "", "| Failure mode | Lost sales |", "|---|---|"]
    lines += [f"| `{m}` | {n} |" for m, n in loss.most_common()]
    lines += ["", "## Findings (runs with at least one)", "", "| Failure mode | Runs |", "|---|---|"]
    lines += [f"| `{m}` | {n} |" for m, n in finding_runs.most_common()]
    lines += ["", "## Per run", "", "| Test | Outcome | Loss reason | Fitting plan |", "|---|---|---|---|"]
    for r in sorted(runs, key=lambda r: r["test"]):
        lr = r.get("loss_reason") or {}
        lines.append(f"| {r['test']} | {r['outcome']} | {lr.get('failure_mode', '')} | {lr.get('fitting_plan', '')} |")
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
