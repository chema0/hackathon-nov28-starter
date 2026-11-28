## Agent skills

### Issue tracker

Issues live in GitHub Issues on `chema0/hackathon-nov28-starter`, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Nimbus coach

This repo is a coach for the HappyRobot hackathon (Nov 28): it makes the Nimbus sales agent sell more to buyers it has never met. Read `README.md` for the challenge, `GLOSSARY.md` for the terms, and use them exactly.

### The org

| What | Value |
|---|---|
| Workflow "Nimbus sales agent (baseline)" (`use_case_id`) | `01a21e9a-e4ec-7c6c-9e82-651ed3cbe133` |
| `development-branch` id | `01a21e9a-e4f3-7317-b677-83279badcd77` |
| Agent node (use for `view_run` `action: node`) | `01a21e9a-e55b-7cd3-b976-6aadc3c51d40` |
| Prompt node (use for `get_prompt_editing_context`, `get_node_schema`, `update_prompt`) | `01a21e9a-e55b-7cd3-b976-6aa9220ddcbf` |
| Northstar "Order only after an explicit yes, with the quoted price" | `01a21e9f-195f-7805-bcd6-ff95deaacd81` |
| HappyRobot authoring mode | Classic. Start the session with `start_authoring_session` `mode: classic` before any edit. |

### Hard rules

- Every commit on `development-branch` deploys live and the leaderboard scores it at once. Never edit or commit `development-branch` directly. Change a fork branch, test it, and merge with a pull request only when it is clearly better, then deploy in the same step.
- Last merge and deploy by 15:55. The org is read-only from 16:00. The coach loop stops at 15:45.
- Workflow changes (rule update, 13:45): new tools, code nodes and extra logic are allowed, with four conditions. Keep the main path web call -> sales agent -> its prompt; add things only as tools of the agent or behind its tools, never between the web call and the agent. Keep `get_catalog`, `price_quote`, `create_order` with the same names and parameters, and only one `create_order`. A sale counts only through `create_order` at the price from `price_quote`. No calls to outside services (no webhooks, no external APIs). Test on a branch, check the web call still scores, log every change in `CHANGELOG.md`. The coach loop itself still proposes only prompt, initial message and tool-description changes. The catalog is read-only. Never edit the 20 public tests.
- No prompt tricks aimed at the simulated buyer: they disqualify the change. Proposals must be general sales behaviour, never facts about one public buyer, because 35 % of the score comes from unseen buyers.
- Scoring: a counted sale is worth 12 x the final monthly fee, plus setup unless waived. It counts only with a clear yes, a price equal to the catalog and the last `price_quote`, a plan that covers the need and fits the budget. A discount above 10 % costs -200 (15 % before 13:45). Two `create_order` calls count 0.
- Market update (13:45): BlueWave sells Fiber 600 + 2 lines at 45. Nimbus `FIB_600_2` dropped from 55 to 49; discount steps are 5 and 10 %. The leaderboard uses buyers who mention BlueWave from the 13:45 round; the 20 public tests still play the morning buyers. Never hard-code a price in the prompt: the agent reads `get_catalog`.

### The pieces

| Piece | What it does |
|---|---|
| `/coach-loop` (`.claude/skills/coach-loop/SKILL.md`) | The loop, run in the main session: baseline, proposals, one fork branch per proposal, 40 test runs each, compare, keep (merge + deploy) or discard, log. Holds the full procedure and decision rules. |
| `change-proposer` agent (Opus, read-only) | Reads the triaged baseline, the current prompt, `CHANGELOG.md` and `coach/LOG.md`; returns 2-3 independent change proposals ranked by EUR at stake, with the exact edit. |
| `run-triager` agent (Haiku) + `docs/run-triage.md` | Classifies one run into outcome, loss reason and findings. A teammate owns the triager and its taxonomy: coordinate before you change them. |
| `order-reader` agent (Haiku) | Returns one run's `create_order` calls. Scores proposal branches without a full triage. |
| `scripts/merge_batch.py` | Merges triager outputs of one batch, checks the rules, writes `<batch>.json` and `<batch>.md`. |
| `scripts/compare_batches.py` | Baseline vs proposal batch: EUR, gain, regressions, decision `keep`, `mixed` or `discard`. `--self-check` tests it. |
| `CHANGELOG.md` | Judges read it: one entry per tested change, `deployed` or `rolled back`. |
| `coach/LOG.md` | One block per loop iteration: baseline, proposals, results, decision and reason. |
| `runs/<branch>/<timestamp>*` | Batch data: manifest, per-run outputs, merged JSON, summary, proposals. Local, not committed. |

### Decisions

- The 2-3 proposals of an iteration are alternatives, each tested alone on its own branch, never a bundle: so we know what moved the score.
- Each branch runs all 20 public tests and the 23 custom buyers twice (86 runs). Keep = at least 5 % more counted-sales EUR than the baseline and no regression (a test that sold in both baseline runs and in neither proposal run). A `mixed` result goes to a human. Nothing else merges.
- Only the baseline and the kept winner are triaged. Proposal branches are scored by `order-reader` plus the Northstar grade.
- After a discard, the next proposals must be new directions: the proposer reads the logs and never repeats a discarded change without a reason.

### Custom buyers

Twenty-three extra tests, `C-001` to `C-023`, add variability to check that a change generalises beyond the 20 public buyers. They use the public persona template, sit in the Tests folder `custom`, They are on `development-branch`, so every fork branch has them. They cover a needed discount (C-001), fiber with TV and no lines (C-002), three lines with portability (C-003), a demand for 30 % off (C-004), a need added after the first quote (C-005) and a hesitant buyer who asks to call back, `FIB_600_1` + `MESH` = 47 (C-006), an impatient buyer who wants one question at a time (C-007), a buyer who asks for the top plan but needs a cheap one (C-008), a tight fit that needs the setup fee waived (C-009), a buyer who quotes a wrong website price (C-010), two mobile lines and no fiber, `MOB_1` + `LINE_30` = 23 (C-011), a buyer with no need who gives in if pushed (C-012), an early yes before any price (C-013), a need that no plan fits even at the maximum discount, so the right result is no sale (C-014), a suspicious buyer who forgot leaving the number (C-015), five lines, `FIB_1G_4` + `LINE_UNL` = 101 (C-016), a buyer with budget room where an extra fixes a real problem (C-017), `MESH` on 1 Gb (C-018), a buyer who drops the TV pack after the first quote (C-019), a chatty buyer who drifts off topic (C-020), and three BlueWave buyers: a couple who need 10 % off `FIB_600_2` = 44.10 to beat BlueWave's 45 (C-021), a family who mention BlueWave but where `FIB_600_2` + `TV_PACK` = 59 fits at list price (C-022), and a single who demands BlueWave's 15 % but buys `FIB_600_1` at 10 % = 37.80 (C-023). C-021 to C-023 exist from the `hotfix-discount-cap-10` branch on. C-016, C-017, C-018 and C-020 also use a different opening message. The coach loop runs them in every batch, but they stay separate: only the public set decides keep or discard, and their EUR and regressions go on their own line in `CHANGELOG.md` and `coach/LOG.md`. `compare_batches.py` splits them by the `C-` prefix.

### Gotchas

- Our tests are not what the leaderboard scores. Staff score on `zz-scorer-public-<UTC time>` branches forked from the deployed commit, with their own copy of the public buyers (BlueWave objection since 13:45). On 28 Nov at 15:00 our own runs of the live commit sold 12 of 20 and the scorer branch sold 9. Read those branches (read-only) before trusting a baseline: `/coach-loop` step 0.
- Two batches of the same commit differ a lot (7,259 and 9,132 EUR on v3; 12 to 15 sales). `compare_batches.py` reports `baseline_noise` and keeps a change only above it.

- A run's branch is the `branch_name` field of `get_adversarial_test_runs`, not `execution_environment` (fork-branch runs also report `development`). The same call gives `target_run_id`, `commit_id` and the Northstar grade in `audit_remarks`. `view_run` does not show the grade.
- `adversarial_input_snapshot` is the hidden buyer persona. Never pass it to a classifier or proposer.
- The Twin `orders` table has `run_id` empty: read orders from the run transcript (`view_run` `action: node` on the agent node).
- A subagent cannot start other subagents. Anything that fans out to `run-triager` or `order-reader` runs in the main session.
- The Northstar grading is not consistent on conditional yeses (it failed P-006 but passed P-007, P-015, P-017 with the same pattern). Measure twice before you trust a change.
- Known triage false positives: "100% fiber" flagged as `unsupported-claim` (the prompt supports it). `change-proposer` checks findings against the prompt and ignores these.
