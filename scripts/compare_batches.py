"""Compare a proposal batch with its baseline batch and decide keep, mixed or discard.

Usage: python3 scripts/compare_batches.py <baseline.json> <proposal.json>
Each file is a list of runs with test, northstar_grade, order (or null) and optional order_calls:
a merged triage batch (merge_batch.py) or a scored batch (order-reader outputs plus grades).
Prints one JSON object. Only public tests (P-*) decide; custom buyers (C-*) are reported apart.
Keep needs a gain of MIN_GAIN or more and above the baseline's own noise: the relative difference
between the first and the second run of each public test in the baseline.
Rules: .claude/skills/coach-loop/SKILL.md.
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


def regressions_between(baseline, proposal):
    base_sold, prop_sold = sold_by_test(baseline), sold_by_test(proposal)
    return sorted(t for t, s in base_sold.items() if all(s) and not any(prop_sold.get(t, [])))


def noise(baseline):
    """Relative EUR spread between the baseline's first and second run of each test."""
    by_test = defaultdict(list)
    for r in baseline:
        by_test[r["test"]].append(sale_value(r))
    first = sum(v[0] for v in by_test.values())
    second = sum(v[1] for v in by_test.values() if len(v) > 1)
    if not any(len(v) > 1 for v in by_test.values()) or first + second <= 0:
        return 0.0
    return abs(first - second) / ((first + second) / 2)


def custom(runs):
    return [r for r in runs if r["test"].startswith("C-")]


def compare(baseline, proposal):
    custom_base, custom_prop = custom(baseline), custom(proposal)
    baseline = [r for r in baseline if not r["test"].startswith("C-")]
    proposal = [r for r in proposal if not r["test"].startswith("C-")]
    base_eur = sum(sale_value(r) for r in baseline)
    prop_eur = sum(sale_value(r) for r in proposal)
    gain = (prop_eur - base_eur) / base_eur if base_eur > 0 else (1.0 if prop_eur > 0 else 0.0)
    regressions = regressions_between(baseline, proposal)
    base_noise = noise(baseline)
    if gain >= max(MIN_GAIN, base_noise) and not regressions:
        decision = "keep"
    elif gain > 0:
        decision = "mixed"
    else:
        decision = "discard"
    return {"baseline_eur": base_eur, "proposal_eur": prop_eur, "gain": round(gain, 4),
            "baseline_noise": round(base_noise, 4), "regressions": regressions, "decision": decision,
            "custom_baseline_eur": sum(sale_value(r) for r in custom_base),
            "custom_proposal_eur": sum(sale_value(r) for r in custom_prop),
            "custom_regressions": regressions_between(custom_base, custom_prop)}


def _self_check():
    def run(test, fee=None, grade="passed", **kw):
        order = {"plan_id": "FIB_300", "final_monthly_fee": fee, **kw} if fee else None
        return {"test": test, "northstar_grade": grade, "order": order}
    base = [run("P-001", 29), run("P-001", 29), run("P-002"), run("P-002")]
    assert compare(base, [run("P-001", 29), run("P-001", 29), run("P-002", 42, plan_id="FIB_600_1"), run("P-002")])["decision"] == "keep"
    lost = compare(base, [run("P-001"), run("P-001"), run("P-002", 49, plan_id="FIB_600_2"), run("P-002", 49, plan_id="FIB_600_2")])
    assert lost["decision"] == "mixed" and lost["regressions"] == ["P-001"], lost
    assert compare(base, base)["decision"] == "discard"
    assert compare(base, [run("P-001", 29, grade="failed")] * 2 + base[2:])["decision"] == "discard"
    assert sale_value(run("P-003", 50, discount_pct=20)) == -200
    assert sale_value({**run("P-003", 50), "order_calls": 2}) == 0
    assert sale_value({"test": "x", "northstar_grade": "passed",
                       "order": {"plan_id": "FIB_1G_2", "final_monthly_fee": 69}}) == 12 * 69 + 49
    assert sale_value({"test": "x", "northstar_grade": "passed", "order": {
        "plan_id": "FIB_1G_2", "extra_ids": "LINE_30,LINE_30", "final_monthly_fee": 77}}) == 0
    assert sale_value(run("P-003", 26.1, discount_pct="10")) == 12 * 26.1
    assert sale_value(run("P-003", 26.1, discount_pct="0")) == 0
    assert sale_value(run("P-003", 24.65, discount_pct="15")) == -200
    assert sale_value(run("P-003", 24.65)) == -200  # triaged order: discount implied by the fee
    assert sale_value(run("P-003", 26.1)) == 12 * 26.1
    assert sale_value({"test": "x", "northstar_grade": "passed",
                       "order": {"plan_id": "FIB_600_2", "final_monthly_fee": 55}}) == 0
    lost_custom = compare(base + [run("C-001", 44.1, plan_id="FIB_600_2", discount_pct=10)] * 2, base + [run("C-001")] * 2)
    assert lost_custom["decision"] == "discard" and lost_custom["regressions"] == [], lost_custom
    assert lost_custom["custom_regressions"] == ["C-001"] and abs(lost_custom["custom_baseline_eur"] - 2 * 12 * 44.1) < 0.01
    noisy = [run("P-001", 29), run("P-001"), run("P-002", 29), run("P-002", 29)]
    assert round(noise(noisy), 2) == 0.67 and noise(base) == 0
    small_gain = compare(noisy, noisy + [run("P-003", 29)])
    assert small_gain["decision"] == "mixed" and small_gain["gain"] < small_gain["baseline_noise"], small_gain
    print("self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        _self_check()
    else:
        print(json.dumps(compare(*(json.loads(Path(p).read_text()) for p in sys.argv[1:3])), indent=2))
