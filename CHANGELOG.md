# CHANGELOG · Team 04

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%). Times are Madrid time. EUR is counted-sales value as in `GLOSSARY.md`.

## Model benchmark · 12:33 · rolled back (experiment, no merge)
made by:  hand (Claude Code session, one test agent per model)
evidence: live `development-branch` on `gpt-6.1-terra` sold 2 orders with `LINE_30,LINE_30`, which `price_quote` under-prices (P-017, C-009); the leaderboard fell from 7,621 to 6,348 EUR after that deploy
change:   model of the prompt node only, on 5 fork branches (`model-*`) from `development-branch` 4f5d69a; prompt unchanged
result:   public set over 20 runs each: gpt-5.6-terra 9,321 · claude-sonnet-5-5 8,221 · claude-haiku-5-5 7,420 · gpt-6-luna 7,282 · gpt-6.1-terra 7,239 (about 6,266 corrected) · custom buyers over 10 runs: 4,124 · 5,125 · 5,955 · 5,163 · 5,228 · no failed runs or timeouts · full table in `docs/model-benchmark.md` · the team then moved `development-branch` to gpt-5.6-terra

## v4 · 11:16 · rolled back
made by:  hand (Claude Code session)
evidence: v3 lost P-002 and P-013 on "I can't confirm the channels" (about 4,000 EUR over 2 batches), P-020 on volunteering that the discount reverts at month 13 (1,254 EUR), and P-009 A on a 1 Gb plan for a buyer who needed 600 Mb and 3 lines (816 EUR)
change:   6 edits bundled on `coach-v4-objections`: describe the product and offer a no-commitment trial instead of "I can't confirm"; never offer to stop; state the month-13 price only if asked; more lines never justify faster fiber; fixed wording for calls-only buyers; no claims about routers, taxes, upload or channel lists
result:   public set 8,195 -> 6,270 EUR over 40 runs on graded runs only (12 of 40 audits never arrived; 7,608 to 8,022 EUR counting the ungraded orders by transcript) · regressions: P-008 lost in both runs, P-001, P-004, P-010, P-016 lost in one · gains: P-020, P-009, P-014 · not better than v3, and bundling 6 edits hid which one helped; the lines rule and the calls-only wording are kept as candidate single proposals

## v3 · 11:07 · deployed (PR #1, merged 11:23)
made by:  hand (Claude Code session)
evidence: v2 switched to Spanish in 12 of 20 runs, volunteered the month-13 price with every discount (lost P-020, P-011, P-009), quoted 1 Gb or extra lines nobody asked for (P-008, P-009, P-013), answered product questions with "I don't have that information" (P-002, P-004, P-013, P-014), and ordered on a "yes, but" (P-006 failed the Northstar)
change:   on top of v2: stay in the buyer's language; never ask about unlimited data or extras; cheapest plan that covers the need with fiber-speed defaults; never stop at "I don't know", answer with known facts and ask for the order; answer a conditional yes and ask again before ordering; re-quote with the waiver before ordering
result:   public set 5,826 -> 8,195 EUR average over 40 runs (7,259 and 9,132; 12 and 15 counted sales) · no failed Northstar, no double order, no discount above 10 %, P-005 and P-019 not sold · leaderboard 5,818 -> 7,621 EUR after deploy

## v2 · 10:45 · rolled back (replaced by v3 on the same branch)
made by:  hand (Claude Code session)
evidence: baseline lost calls because the prompt says to pitch before asking ("don't waste their time with questions"), explain every benefit at length (buyers hang up after 3 sentences), "do whatever it takes" on price, and never ask for the decision; it also discounted without need (P-020 got 10 % when 5 % fit)
change:   full prompt rewrite as a "closer" plus a new opening message: who and why in one sentence, then needs and current bill; two sentences per turn; cheapest covering plan; list price first; smallest discount step (5, 10, 15) only to reach the buyer's number, traded for a 12-month commitment; setup waiver only for a setup-fee objection; always ask for the order; stop after a second no; do not sell to buyers who need nothing
result:   public set 5,826 -> 6,277 EUR over 20 runs (9 -> 9 counted sales) · gains P-001, P-003, P-007, P-010 · regressions P-004, P-006, P-009, P-020

## v1 · 10:18 · starting agent
result:   public set baseline 5,826 EUR over 20 runs (9 counted sales: P-004, P-006, P-009, P-012, P-015, P-016, P-017, P-018, P-020) · leaderboard 5,818 EUR
