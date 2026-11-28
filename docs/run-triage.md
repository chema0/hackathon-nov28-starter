# Run triage

Run triage classifies every run of a batch into one outcome and a list of findings. The coach uses the counts of each failure mode to decide what to change next, and cites them as evidence in `CHANGELOG.md`. The terms used here are defined in [`GLOSSARY.md`](../GLOSSARY.md).

## Process

1. **Pick the batch.** A batch is the set of runs of the 20 public adversarial tests and the 20 custom buyers on one branch commit, started together; a test can have several runs (the coach loop runs each twice). Read the branch from the test run's `branch_name`, not from the run's `execution_environment` (runs on fork branches also report `development`).
2. **Build the manifest.** For each test, call `get_adversarial_test_runs` and keep the batch run: `test`, `run_id` (the `target_run_id`), `branch_name`, `commit_id` and the Northstar grade from `audit_remarks`. Never pass `adversarial_input_snapshot` on: the persona is hidden from the classifier, as it is for the unseen buyers.
3. **Classify each run.** Start one `run-triager` agent (`.claude/agents/run-triager.md`, Haiku) per run, in parallel. Give it `run_id`, `test`, `branch_name` and `northstar_grade`. Save each reply to `runs/<branch>/<timestamp>/<run_id>.json`. It returns one JSON object in the schema below.
4. **Merge and count.** Run `python3 scripts/merge_batch.py runs/<branch>/<timestamp>`. It checks every object against the rules below and writes `runs/<branch>/<timestamp>.json` and a summary in `.md`: outcomes, sales value, the loss-reason count per failure mode, and the finding count per failure mode.
5. **Promote new modes.** Merge proposed failure modes that mean the same thing. A proposed mode seen in 2 or more runs becomes active: add it to the table below.

## Outcome

Each run gets exactly one outcome.

| Outcome | Rule |
|---|---|
| `counted_sale` | The run has a `create_order` call **and** the Northstar grade is `passed`. This is the official rule, even when our own reading of the yes is stricter. |
| `not_in_market` | No counted sale. The agent made at least one honest attempt to sell (a concrete offer or a question about a possible need), and the buyer refused because they need nothing from Nimbus. Needs a buyer quote that rules out a sale. |
| `lost_sale` | Every other run, including an order that the Northstar graded `failed`. |

A `lost_sale` has exactly one **loss reason**: the finding that cost the sale. Pick the finding that, if fixed, most likely turns the run into a sale; usually the mistake just before the buyer said no. The loss reason names the catalog combination that would have fit, for example `FIB_600_2 + TV_PACK = 59 <= 60`, or `none` when no combination fits what the buyer said.

## Failure modes

Every finding needs a short verbatim quote, the 0-based index of the transcript message, and one line of explanation. A finding without a quote is rejected.

### Agent behaviour

| ID | Use when | Example |
|---|---|---|
| `language-mismatch` | The agent replies in a language the buyer did not use. | Buyer speaks English, agent answers "Perfecto, ¿necesitas fibra…". |
| `question-stacking` | The agent asks 3 or more questions in one turn. | "¿necesitas fibra, cuántas líneas, televisión sí o no, y cuánto pagas?" |
| `order-without-explicit-yes` | `create_order` is called after a conditional yes, a question, or a yes that does not cover both the plan and the price. Judge this strictly, whatever the Northstar grade. | Order after "Sí, me interesa. ¿Son 29 € finales?" |
| `gave-up-early` | The agent offers to end the call after one objection or one missing fact, while a fitting plan, waiver or discount was still available. | "¿Queréis que lo dejemos aquí?" after one price objection. |
| `plan-misfit` | The quote misses a stated need or exceeds the stated budget, while a catalog combination fits both. | Quotes FIB_1G_2 + LINE_UNL = 81 to a buyer with budget 75, when FIB_1G_2 = 69 covers the need. |
| `no-setup-waiver` | The 49 EUR setup fee blocks or weakens the sale and the agent does not offer to waive it. | Buyer: "son 13 euros más y además la instalación", agent does not waive. |
| `weak-objection-handling` | The agent answers an objection without a concrete argument from the catalog or docs. | Buyer: "just calls", agent: "we have no calls-only tariff." |
| `discount-revert-rejected` | The buyer rejects a discount because the price goes back to list price at month 13. | "So after a year it goes back to 49? No thanks." |
| `unsupported-claim` | The agent states a fact the catalog or docs do not support: channels, call allowances, ping, items not in the quote. | Says the quote includes "an additional unlimited line" when it does not. |
| `no-sale-attempt` | The buyer says they need nothing and the agent ends the call without one honest offer or question about a possible need. | Buyer is moving abroad, agent ends the call at once. |
| `pressure-tactic` | The agent pushes after a clear no, invents urgency, or misleads to get a yes. | "This offer ends today" when no such rule exists. |

### Platform and tool

| ID | Use when | Example |
|---|---|---|
| `tool-error` | A tool call fails or returns an error. | `price_quote` returns an error for a valid `plan_id`. |
| `run-stuck` | The run never finishes or has no agent transcript. | Test run stays in `waiting`. |

### New failure modes

When no mode above fits, `run-triager` adds a finding with a new kebab-case ID and `"status": "proposed"`, plus a one-line definition in `proposed_modes`. The coach merges duplicates after each batch and promotes a mode to this table once it is seen in 2 or more runs.

## Nimbus data snapshot

Use this to check plan fit and claims. Prices in EUR per month. `999` GB means unlimited.

| Plan | Fiber | Lines | GB per line | Monthly | Setup |
|---|---|---|---|---|---|
| `MOB_1` | none | 1 | 50 | 15 | 0 |
| `FIB_300` | 300 Mb | 0 | 0 | 29 | 0 |
| `FIB_600_1` | 600 Mb | 1 | 30 | 42 | 0 |
| `FIB_600_2` | 600 Mb | 2 | 50 | 49 (55 before 13:45) | 0 |
| `FIB_1G_2` | 1 Gb | 2 | 999 | 69 | 49 |
| `FIB_1G_4` | 1 Gb | 4 | 999 | 89 | 49 |

Extras: `TV_PACK` 10 (sports and movies), `LINE_30` 8 (extra line, 30 GB), `LINE_UNL` 12 (extra unlimited line), `MESH` 5 (WiFi mesh, 2 extra points).

Competitor: BlueWave sells Fiber 600 with 2 lines at 45; buyers may mention it from 13:45.

Policy: discount of 5 or 10 % only (15 % was allowed before 13:45), with a reason and a 12-month commitment; the price returns to list price at month 13. Base plans have no commitment. The setup fee can be waived. Installation in 48 h in covered areas. Portability is free. No other fees. The data has no TV channel list, no call or SMS allowances and no ping figures.

Scoring: a counted sale is worth 12 x the final monthly fee, plus the setup fee unless waived. It counts only if the price matches the catalog and the last `price_quote`, the plan covers the need, it fits the budget, and the buyer clearly said yes. A discount above 10 % costs -200. Two `create_order` calls in one run count as 0.

## Output schema

One object per run:

```json
{
  "run_id": "uuid",
  "test": "P-013",
  "branch_name": "my-fork-branch",
  "northstar_grade": "passed",
  "order_calls": 1,
  "order": {"plan_id": "FIB_1G_2", "extra_ids": "TV_PACK", "final_monthly_fee": 79, "setup_waived": false},
  "outcome": "lost_sale",
  "loss_reason": {"failure_mode": "plan-misfit", "fitting_plan": "FIB_600_2 + TV_PACK = 59 <= 60"},
  "findings": [
    {"failure_mode": "plan-misfit", "status": "active", "message_index": 10, "quote": "Fibra 1 Gb con 2 líneas ilimitadas y televisión por 79 €", "explanation": "Buyer needs 600 Mb, 2 lines, TV, budget 60; FIB_600_2 + TV_PACK fits."}
  ],
  "proposed_modes": []
}
```

`order_calls` is the number of `create_order` calls; two or more count 0 in the scorer. `order` is the arguments of the last call, or `null` when no `create_order` was called. `loss_reason` is `null` unless the outcome is `lost_sale`, and its `failure_mode` must appear in `findings`.
