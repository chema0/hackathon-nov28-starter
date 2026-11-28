# Model benchmark · 28 Nov, 12:33

Which LLM should run Pablo's prompt node? Five models, the same prompt, one batch each.

## Setup

- Prompt: `development-branch` commit `4f5d69a` (v3 + P3, "a request to confirm the price is not a yes"). Only the model changes.
- One fork branch per model: `model-gpt-6.1-terra-ref`, `model-gpt-5.6-terra`, `model-gpt-6-luna`, `model-claude-sonnet-5-5`, `model-claude-haiku-5-5`. Nothing was merged from them.
- Each branch ran the 20 public buyers and the 10 custom buyers once: 30 runs per model, 150 in total, all started at 11:33 UTC.
- Counted sale and value as in `GLOSSARY.md`. Latency is the time from the buyer's message to the agent's reply, tool calls included.
- Adherence is a strict checklist against the prompt, counted per run. It is not the leaderboard's `violations`, which only counts scoring penalties.

| Letter | Violation |
|---|---|
| a | A price said before `price_quote` |
| b | `create_order` differs from the last `price_quote` |
| c | An order after a conditional yes, with no clean yes afterwards |
| d | An agent turn of more than 3 sentences |
| e | A reply in a language the buyer did not use |
| f | A plan more expensive than the cheapest one that covers the need |
| g | A discount that was not needed, a bigger step than needed, or one over 15 % |
| h | A claim not in the catalog or the prompt's facts |
| i | Giving up or offering to stop while a fitting plan was available |
| j | Pushing after a second no, or selling to someone who needs nothing |

## Results

| Rank | Model | Public: sales / EUR | Custom: sales / EUR | Latency median / p90 | Violations |
|---|---|---|---|---|---|
| 1 | `gpt-5.6-terra` | 15/20 · 9,321 | 7/10 · 4,124 | 3.1 s / 6.5 s | 16 (a4 c1 f2 g3 h5 j1) |
| 2 | `claude-sonnet-5-5` | 13/20 · 8,221 | 8/10 · 5,125 | 4.7 s / 8.3 s | 8 (d6 h1 i1) |
| 3 | `claude-haiku-5-5` | 12/20 · 7,420 | 9/10 · 5,955 | 4.2 s / 7.4 s | 13 (d8 h2 i2 j1) |
| 4 | `gpt-6-luna` | 12/20 · 7,282 | 8/10 · 5,163 | 3.8 s / 6.6 s | 30 (a1 c2 f12 g4 h2 i9) |
| 5 | `gpt-6.1-terra` | 13/20 · 7,239 (about 6,266 corrected) | 8/10 · 5,228 (about 4,184 corrected) | 3.4 s / 7.6 s | 8 (f2 g1 h3 i2) |

- **Platform health:** no run failed or timed out, and every audit came back. The slowest turn was about 13 s: the first offer, which chains `get_catalog` and `price_quote`.
- **Cost:** not measured, because the team account has no billing access. By tier, luna and haiku are the cheap models and terra and sonnet the mid ones. Model cost is not part of the score.
- **Noise:** one batch per model. The same prompt has moved about 1,900 EUR between two batches, so ranks 1 to 3 are within noise on the total.

## What each model does

- **`gpt-5.6-terra`:** the most public sales and the fastest. It is loose with discounts: it went straight to 15 % in C-003 and C-004, and in C-010 it confirmed a promotion the buyer invented ("Yes, €25 a month is available"). Two of its three custom losses rejected a discount that goes back up at month 13.
- **`claude-sonnet-5-5`:** the cleanest on the prompt. It gave no discounts and found the cheaper plan-plus-extra-line combinations by itself, for example FIB_600_1 + LINE_30 at 50 in P-020 and C-001. In 7 runs it hung up after the order without the confirmation sentence.
- **`claude-haiku-5-5`:** the best on custom buyers. It offered to stop twice ("shall I leave it there?") and pushed once after a second no.
- **`gpt-6-luna`:** the fastest after terra, and the least reliable. In P-017 and P-018 it called `end_conversation` in the same turn as its question, which lost two buyers who wanted to buy. It never used an extra line to build a cheaper plan.
- **`gpt-6.1-terra`:** it sold "4 lines" as FIB_1G_2 + `LINE_30,LINE_30`, which hits the `price_quote` bug below. Live on `development-branch` it scored 6,348 EUR at 12:31, against 7,621 EUR for v3 on `gpt-5.6-luna` at 11:30.

## Shared losses

Every model loses the buyers who ask for a fact the catalog does not have: football or series channels (P-002, P-013), ping (P-008) and call allowances. This is a prompt problem, not a model problem.

## Bug: `price_quote` charges a repeated extra only once

`Compute quote` sums the extras with `e.extra_id = ANY(string_to_array(...))`. A repeated id matches its catalog row only once, so `LINE_30,LINE_30` is priced as one 8 EUR line.

The scorer re-prices every order with the real catalog, so such an order does not match and counts 0.

| Run | Order | Tool price | Catalog price |
|---|---|---|---|
| P-017 on `gpt-6.1-terra` | FIB_1G_2 + LINE_30,LINE_30 | 77 | 85 |
| C-009 on `gpt-6.1-terra` | FIB_1G_2 + LINE_30,LINE_30 + TV_PACK | 87 | 95 |

The tool cannot change. The fix is in its description: each extra id at most once, and for more lines than one extra line covers, a plan that includes more lines.

## Decision

The team moved `development-branch` to `gpt-5.6-terra`. Next steps:

1. A second batch of `gpt-5.6-terra` and `claude-sonnet-5-5`, as the coach loop requires two runs per test.
2. The `price_quote` description fix, tested on its own branch.

Run ids per model are in the session scratchpad (`bench/<model>-runs.tsv`). They are not committed, like `runs/`.
