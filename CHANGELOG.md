# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

Scoring note: since 13:55 the scorer counts a sale priced off the catalog as 0 (main PR #10). Iteration 3 numbers below are re-scored with that rule; entries v5 and v6 used the earlier scorer.

## v8 · 14:09 · deployed (hotfix · discount cap 10 % after the 13:45 market update)
made by:  hand (Claude Code session, on the organisers' market update)
evidence: market update 13:45: BlueWave sells Fiber 600 + 2 lines at 45; Nimbus FIB_600_2 drops 55 -> 49 and the maximum discount drops 15 % -> 10 % (Twin discount_policy: max_pct 10, steps 5,10). The live prompt still said "5, then 10, then 15 percent", so any 15 % order would now score -200, and the leaderboard plays BlueWave buyers from the 13:45 round.
change:   prompt section 3 · Negotiate: "(5, then 10, then 15 percent, never more)" -> "(5, then 10 percent, never more)". Nothing else. Added custom buyers C-021 (needs 10 % on FIB_600_2 = 44.10 vs BlueWave 45), C-022 (mentions BlueWave, FIB_600_2 + TV_PACK = 59 fits at list), C-023 (demands 15 %, FIB_600_1 at 10 % = 37.80 fits). Branch hotfix-discount-cap-10, PR #7, merged as 0e07a33 and deployed at 14:09.
result:   public set 6468 EUR over 20 runs (one run per test, scorer with the new catalog: about 12936 per 40) vs the deployed v7 batch 10885.8 EUR over 40 runs re-scored with the same scorer; 12 sales, 0 Northstar fails, no order above 10 % (max 5 %), no regression (P-003, P-006, P-007, P-012, P-014, P-015, P-018 all sold). P-007 and P-016 now buy FIB_600_2 at 49. Off-catalog orders still counting 0: P-017 (LINE_30 twice). · custom buyers 8002.6 EUR over 23 runs, 12 sales; off-catalog: C-009, C-013 (LINE_30 twice). BlueWave buyers: C-021 offered 10 % = 44.10 with the commitment stated, buyer refused the 12-month commitment; C-022 and C-023 no sale: next iteration should look at the competitor objection.

## v7 · 13:48 · deployed (iteration 3 B · one close per objection)
made by:  coach
evidence: triage of the 14 lost runs of development-branch batch 20261128-1249: 7 asked "Shall I go ahead?" right after a no or "not ready" (pressure-tactic: P-002 e79c799f, P-008 844d9964, P-009 06791e6e, P-010 59ce0e58, P-011 21dd7568; plus P-014 0d1b66a0, P-016 419ea34d). Cause in the prompt: section 4 said "Every offer and every answer ends by asking for the decision".
change:   prompt section 4 · Close, first bullet -> "Every offer ends by asking for the decision: many customers will not say yes unless you ask. After a no, a doubt or "not ready", answer it first with a fact or a fitting alternative; never ask for the decision twice in a row without new information in between." P3 unchanged. Branch coach-i3-b-one-close, PR #6, deployment 14cd851.
result:   public set 10212 -> 11701.8 EUR over 40 runs (gain +14.6 %), 19 -> 21 counted sales, 0 Northstar fails, no regression (catalog-checked scorer; with the old scorer 12818 -> 15400.8, +20.2 %). First sales on P-002 and P-011. Off-catalog orders that now count 0: repeated LINE_30 extras on P-017 (both runs, both batches), P-009 and P-002, because price_quote charges a repeated extra once. Custom buyers (separate line, from grader text, not order-reader): 16 -> 17 sales, 10303 -> 10573 EUR over 20 runs.

## v7-A · 13:48 · rolled back (iteration 3 A · objection routine)
made by:  coach
evidence: 10 of 14 lost runs had weak-objection-handling; 8 used the line "no commitment, so you can leave if it doesn't deliver", which prompt section 3 told the agent to say.
change:   prompt section 3, doubt bullet: answer with one concrete fact (all-in price, setup fee, 100% fiber, 48 h installation, free portability, no other fees) or a better-fitting quoted plan; never offer to leave it or wait; "no commitment" only as a plain fact. Branch coach-i3-a-objection-routine.
result:   public set 12720 -> about 14395 EUR over 40 runs (about +13 %, estimated from the Northstar grade text, setup fees excluded, not catalog-checked; not scored by order-reader), 22 -> 24 sales, no regression. Not merged because B scored higher in the same iteration; candidate to stack on B next.

## v7-C · 13:48 · rolled back (iteration 3 C · P2 rebased)
made by:  coach
evidence: P2 measured +8 % in iteration 2 but was never deployed; P-011 and P-016 still lost on price/plan.
change:   P2 text verbatim (cheaper list-price combination before any discount and after a refused discount) on top of the deployed prompt. Branch coach-i3-c-p2-rebased.
result:   public set 12720 -> about 11836 EUR over 40 runs (about -7 %, estimated from grader text, not catalog-checked), 22 -> 21 sales. P2's iteration-2 gain did not repeat on the new prompt and model.

## v6 · 12:18 · deployed (P3, merged with model gpt-6.1-terra via PR #4)
made by:  coach
evidence: 2 lost runs to order-without-explicit-yes (P-001 cc521419, P-016 687ec91f): create_order fired after "please confirm once more: the total is €55 per month, correct?"
change:   prompt section 4 · Close, after "Place the order only after a yes with nothing pending.": a request to confirm the price or contents, a budget figure, or "that covers what we need" is not a yes; confirm in one sentence, ask "Shall I go ahead?" and wait.
result:   public set 14537 -> 16064.6 EUR over 40 runs (gain +10.5 %), 23 -> 26 counted sales, 0 Northstar fails, no regression. Merged at 12:18 as PR #4 together with the model change gpt-5.6-luna -> gpt-6.1-terra (that pair was not measured before the merge). Re-measured live at 12:49 (batch 20261128-1249): 10212 EUR over 40 runs, 19 counted sales with the catalog-checked scorer (12818 EUR, 22 sales with the old one).

## v6-P2 · 12:12 · rolled back (kept for re-test on top of P3)
made by:  coach
evidence: 3 lost runs where a cheaper plan + extra line fit (P-011 x2, P-020 80057b61)
change:   prompt section 3 · Negotiate: before any discount, offer a cheaper plan + extra combination that covers the need at list price; offer it again if a discount is refused over the month-13 revert.
result:   public set 14537 -> 15698 EUR over 40 runs (gain +8.0 %), no regression. P-011 still lost both runs; gains came from P-001, P-014, P-016.

## v6-P1b · 12:20 · rolled back
made by:  hand
evidence: P1 lost 18 %; hypothesis that its early callback offer turned closable calls into no-orders
change:   as P1, but the callback is offered only after the buyer refuses a no-commitment close; the agent must ask for the order once after admitting the gap
result:   public set 14537 -> 13742 EUR over 40 runs (gain -5.5 %), 22 counted sales, no regression. Better than P1 (-18 %) but none of the targeted buyers (P-002, P-008, P-013) converted. Honest-gap handling does not win these buyers.

## v6-P1 · 12:12 · rolled back
made by:  coach
evidence: 5 lost runs where the buyer asked for a detail the catalog lacks (P-002 x2, P-008, P-010, P-013)
change:   prompt section 3 doubt bullet + Facts (TV pack, mobile lines): say the catalog does not list it, never guess, offer a callback.
result:   public set 14537 -> 11918 EUR over 40 runs (gain -18.0 %), 23 -> 19 counted sales. None of the targeted buyers converted; P-006, P-010, P-012, P-016 lost runs.

## v5 · 11:45 · rolled back
made by:  hand
evidence: tool descriptions still the baseline ones under the v3 prompt; price_quote said "applying the available discount" while its SQL applies the 15% maximum when discount_pct is empty; create_order said only "Registers a new customer."
change:   branch coach-v5-tools (commit 01a221b5), tool descriptions only: get_catalog (what it returns, call once after discovery, only source of ids and list prices); price_quote (always send all 4 params, discount_pct "0" by default with a warning that empty = 15%, setup_waived "false" by default, re-quote after any change); create_order (exactly once, only after an explicit yes with nothing pending, every value copied from the latest price_quote). Names, parameters and required flags unchanged.
result:   public set 14537 -> 13586 EUR over 40 runs (gain -6.5 %), 23 -> 22 counted sales, no regression. Losses: P-020 (1 sale to 0, baseline sold once with a 5 % discount), P-003 (1 run graded passed with no order), P-007 (1 run ungraded, so not counted). Gains: P-010 and P-016 (+1 sale each). Within run-to-run noise; v3 already carries these rules in the prompt, so the descriptions add nothing measurable.

## v3 · 11:23 · deployed (coach v3 closer prompt, PR #1)
made by:  coach (branch coach-v2-closer)
evidence: baseline sold 9 of 20 public buyers (5826 EUR, one run): the agent pitched before asking needs, talked in long turns, never asked for the decision and discounted without need.
change:   full rewrite of the agent prompt and a new initial message: says who and why, asks needs and current bill, two-sentence turns, cheapest plan that covers the need, quotes only through price_quote with an explicit discount_pct, holds list price, trades the smallest discount step or the setup waiver for the order, answers a "yes, but" before ordering, stops after a second no, does not sell to buyers who need nothing. No tool names, parameters or behaviour changed.
result:   public set 5826 -> 8195 EUR average over 2 runs per test (7259 and 9132; 12 and 15 counted sales). No failed Northstar, no double orders, no discount above 10 %.

## v1 · 10:00 · starting agent
result:   public set 5826 EUR over 20 runs (one run per test), 9 of 20 buyers sold.
