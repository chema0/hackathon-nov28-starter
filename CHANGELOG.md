# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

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
