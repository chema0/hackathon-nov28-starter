# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

## v6 · 12:12 · pending merge (P3)
made by:  coach
evidence: 2 lost runs to order-without-explicit-yes (P-001 cc521419, P-016 687ec91f): create_order fired after "please confirm once more: the total is €55 per month, correct?"
change:   prompt section 4 · Close, after "Place the order only after a yes with nothing pending.": a request to confirm the price or contents, a budget figure, or "that covers what we need" is not a yes; confirm in one sentence, ask "Shall I go ahead?" and wait.
result:   public set 14537 -> 16064.6 EUR over 40 runs (gain +10.5 %), 23 -> 26 counted sales, 0 Northstar fails, no regression. Merge blocked by uncommitted changes on development-branch.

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

## v2 · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · regressions, if any

## v1 · 10:00 · starting agent
result:   public set baseline, over N runs
