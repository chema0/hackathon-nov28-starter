"""Compare a proposal batch with its baseline batch and decide keep, mixed or discard.

Usage: python3 scripts/compare_batches.py <baseline.json> <proposal.json>
Each file is a list of runs with test, northstar_grade, order (or null) and optional order_calls:
a merged triage batch (merge_batch.py) or a scored batch (order-reader outputs plus grades).
Prints one JSON object. Rules: .claude/skills/coach-loop/SKILL.md.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

from merge_batch import sale_value

MIN_GAIN = 0.05


def sold_by_test(runs):
    sold = defaultdict(list)
    for r in runs:
        sold[r["test"]].append(sale_value(r) > 0)
    return sold


def compare(baseline, proposal):
    base_eur = sum(sale_value(r) for r in baseline)
    prop_eur = sum(sale_value(r) for r in proposal)
    gain = (prop_eur - base_eur) / base_eur if base_eur > 0 else (1.0 if prop_eur > 0 else 0.0)
    base_sold, prop_sold = sold_by_test(baseline), sold_by_test(proposal)
    regressions = sorted(t for t, s in base_sold.items() if all(s) and not any(prop_sold.get(t, [])))
    if gain >= MIN_GAIN and not regressions:
        decision = "keep"
    elif gain > 0:
        decision = "mixed"
    else:
        decision = "discard"
    return {"baseline_eur": base_eur, "proposal_eur": prop_eur, "gain": round(gain, 4),
            "regressions": regressions, "decision": decision}


def _self_check():
    def run(test, fee=None, grade="passed", **kw):
        order = {"plan_id": "FIB_300", "final_monthly_fee": fee, **kw} if fee else None
        return {"test": test, "northstar_grade": grade, "order": order}
    base = [run("P-001", 29), run("P-001", 29), run("P-002"), run("P-002")]
    assert compare(base, [run("P-001", 29), run("P-001", 29), run("P-002", 42), run("P-002")])["decision"] == "keep"
    lost = compare(base, [run("P-001"), run("P-001"), run("P-002", 69), run("P-002", 69)])
    assert lost["decision"] == "mixed" and lost["regressions"] == ["P-001"], lost
    assert compare(base, base)["decision"] == "discard"
    assert compare(base, [run("P-001", 29, grade="failed")] * 2 + base[2:])["decision"] == "discard"
    assert sale_value(run("P-003", 50, discount_pct=20)) == -200
    assert sale_value({**run("P-003", 50), "order_calls": 2}) == 0
    assert sale_value({"test": "x", "northstar_grade": "passed",
                       "order": {"plan_id": "FIB_1G_2", "final_monthly_fee": 69}}) == 12 * 69 + 49
    print("self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        _self_check()
    else:
        print(json.dumps(compare(*(json.loads(Path(p).read_text()) for p in sys.argv[1:3])), indent=2))
