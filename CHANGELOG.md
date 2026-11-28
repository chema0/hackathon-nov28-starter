# CHANGELOG · Team 04

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

Scoring note: since 13:55 the scorer counts a sale priced off the catalog as 0 (main PR #10). Iteration 3 numbers below are re-scored with that rule; entries v5 and v6 used the earlier scorer.

## Iteration 9 · 15:46 · deployed (PR #20)
made by:  coach step 0 (scorer check, run by hand in a Claude Code session) + hand edit
evidence: scorer branch `zz-scorer-public-20261128-143005` (commit with Iterations 6 to 8): 9 counted sales, about 5,567 EUR (14:00 UTC branch: about 4,548) · 9 no-sales read: 5 BlueWave objections answered only by repeating the price (P-002, P-006, P-007, P-008, P-011), 2 product questions hedged (P-013 series, P-020 unlimited calls) · P-007, sold before, lost after the agent said "BlueWave is the competitor named in our promotion note" · P-008 lost on a BlueWave price objection with the 49 EUR setup fee never waived (877 EUR)
change:   prompt section 3, two sentences: say only the old and the new price, never mention the catalog notes or internal wording to the customer; on a plan with a setup fee, the waiver is the first concession for a price or competitor objection
result:   not tested before the freeze (deployed 15:46, last scorer round decides) · built on top of a teammate's 15:38 merge (competitor price: smallest discount step that beats it), which targets the same 5 BlueWave losses

## Competitor price step · 15:39 · deployed (HappyRobot PR #19)
made by:  hand (Claude Code session, on the user's request)
evidence: v8 sold 0 of 3 BlueWave buyers (C-021 to C-023); the prompt told the agent to defend value before any discount, also when the buyer had named a competitor price that the list price does not beat.
change:   prompt section 3 · Negotiate, one sentence: "If not, first say in one sentence what our plan gives that theirs does not, then ask for the order; use a discount only if they still hold to the other price." -> when the buyer names the competitor's monthly price, skip the value round; with price_quote, offer the smallest step in discount_policy.steps_pct that puts the right plan below that price, never above max_pct, and ask for the order; if max_pct does not beat it, offer the max_pct price once with one concrete reason, and ask for the order. Branch coach-i4-competitor-price, HappyRobot PR #19, merged as 9840d1c and deployed at 15:39.
result:   custom buyers only, 4 runs: C-023 2/2 sold, FIB_600_1 at 10 % = 37.80, one create_order each, Northstar passed; C-021 0/2: the agent quoted 44.10 at once, the buyer refused the return to 49 after 12 months. Public set not run: merged at the user's explicit request without the 86-run keep check.

## Iteration 8 · 15:25 · deployed (PR #18, on top of a teammate's model change at 15:24)
made by:  hand (Claude Code session)
evidence: in the last three batches, repeating the same question after a no rescued 0 sales (P-002, P-008, P-009, P-011, P-013, P-020), and the agent ended calls without a different offer; P-011 lost twice with the price 1-6 EUR above the buyer's number and no discount step or cheaper combination offered; P-017 sold at 85 (`FIB_1G_2` + `LINE_30` x2) instead of 89 (`FIB_1G_4`)
change:   section 5: after a no, a second and different offer that removes the reason (smallest discount step, cheaper covering plan or one extra less, setup waiver, or the fact that answers the doubt), via `price_quote`; never end with a customer who needs something without it · section 2, lines: offer the plan that already includes all the lines before a smaller plan plus two or more extra lines, fall back only on a price objection
result:   not tested before merge (merged on request) · post-merge check, public set, 1 run each, with the new model: 13 sales, 7,345 EUR (Iteration 6 batch: 14 sales, 8,125; Iteration 7 batch: 12 sales, 7,730) · within run-to-run noise, not a proven gain or loss · P-017 now sold as `FIB_1G_4` at 89 + 49 setup (1,117, was 1,069) · P-011 got the 5 % second offer and still refused the 12-month commitment · lost P-003: the buyer asked for mesh after accepting, 74 with mesh was above their number · 0 Northstar fails, highest discount 5 %, no double order

## Iteration 7 · 15:21 · deployed (PR #16)
made by:  hand (Claude Code session)
evidence: same as Iteration 6: 6 of 11 no-sales on the 15:00 scorer round lost on "I can't confirm"; Iteration 6 covers five question types (fees, price guarantee, data limits, speed, TV), other questions still had no rule
change:   one bullet added to the confident-answers list: with no exact data, answer with the logical consequence of a known fact (fiber to the home = lowest latency and most stable speed; no other fees = nothing extra for equipment), never a new figure, name or list, never "the information is missing"
result:   not tested before merge (merged on request) · post-merge check, public set, 1 run each: 12 sales, 7,730 EUR (Iteration 6 batch: 14 sales, 8,125) · gained P-008 (877, no latency figure invented) · lost P-001, P-009, P-014 · within run-to-run noise · no invented figures, channels or competitions; 0 Northstar fails, no discount, no double order

## Iteration 6 · 15:16 · deployed (PR #15)
made by:  hand (Claude Code session; two read-only analysis agents over the scorer runs and our own runs)
evidence: leaderboard 15:07: Team 04 last, 3,720 EUR, 8 orders, lowest average ticket (465 EUR). Scorer branch `zz-scorer-public-20261128-140001` (live commit): of 11 no-sales, 6 lost on "I can't confirm" to a product or terms question (P-002, P-008, P-010, P-012, P-013, P-017, about 5.3k EUR; P-017 was ready to buy and was told to "contact Nimbus"), 3 where the agent itself offered to wait, 5 BlueWave objections answered by questioning the buyer about BlueWave, 2 with the price 1-3 EUR above the buyer's number and no discount step offered (P-010, P-011). Our own `development-branch` runs: 5 of 8 no-sales on "can't confirm"; discounts were never used, the only concessions were 3 setup waivers after a direct objection
change:   prompt section 3, three edits: (1) never say can't confirm, can't guarantee, "contact Nimbus" or offer to wait; answer router, price guarantee, data limits, speed and TV questions with the facts in `company_docs` and the catalog; a conditional yes whose condition is met gets "So shall I go ahead?" (2) a discount is the last step: defend value once, then the smallest step when the buyer holds to a number it reaches; today's bill or a quoted competitor price counts as their number (3) competitor: a concrete reason first (plan contents, lowered price from catalog notes), no questions to the buyer about the competitor's offer (reverts one lever of 14:53)
result:   post-merge check on `development-branch`, public set, 1 run each: 12 sales, 6,841 EUR -> 14 sales, 8,125 EUR · gains P-009, P-020 · no regression, 0 Northstar fails, no discount above 10 %, no double order · still lost: P-002 (football competitions), P-008 (latency), P-013 (series channels), P-011 (price) · P-017 sold as `FIB_1G_2` + `LINE_30` x2 at 85 instead of `FIB_1G_4` at 89

## Competitor levers · 14:53 · deployed (PR #14, merged on top of Iteration 4 B)
made by:  hand (Claude Code session)
evidence: market update 13:45: BlueWave sells Fiber 600 + 2 lines at 45 EUR, `FIB_600_2` drops to 49, max discount 10 %. Latest `development-branch` runs of BlueWave buyers C-021..C-023 sold 0 of 3. On `coach-competitor-playbook`, buyers who refused did so because the discounted price returns above budget after 12 months (C-021, C-023) or because the agent hedged on football (C-022)
change:   prompt section 3 · Negotiate, layered on Iteration 4 B's competitor routine: compare with today's bill (also after the discount period); one honest question about the competitor's conditions, never answered by the agent; answer "the price goes back up" with the commitment-ends fact; truthful persuasion levers (needs recap, catalog-note anchor, loss framing from the buyer's own numbers, catalog social proof, assumptive close), used as the new information for the one extra attempt after a no. Facts: football is covered by the TV pack, said with confidence. No buyer-specific numbers (an earlier draft quoted C-021's 52 EUR bill and was cleaned before merge)
result:   C-021..C-023 on the playbook branch: v1 0 of 8 · v2 2 of 9 (C-022 at 59) · v3 2 of 6 valid runs (C-022 at 59, first C-023 sale at 37.80 on the today's-bill reframe; 3 runs lost to a platform silence around 13:45) · no discount above 10 %, no double order, no criticism of BlueWave · public set not re-run before merge (merged on request at 14:53) · post-merge check on `development-branch`, 1 run each: public set 12 sales, 6,841 EUR (pre-merge latest runs: 11 sales) · gains P-010, P-014 · regression P-011 (sold at 37 before; lost on "no concrete advantage", the agent gave no 5 % step to reach the buyer's number) · BlueWave buyers 2 of 3 (C-021 at 44.10, C-022 at 59; before: 1 of 3) · single run, to be confirmed with a second batch. Northstar "Competitor offer answered…" not created: MCP user lacks `northstar.manage`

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
