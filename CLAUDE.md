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
| Agent prompt node | `01a21e9a-e55b-7cd3-b976-6aadc3c51d40` |
| Northstar "Order only after an explicit yes, with the quoted price" | `01a21e9f-195f-7805-bcd6-ff95deaacd81` |
| HappyRobot authoring mode | Classic. Start the session with `start_authoring_session` `mode: classic` before any edit. |

### Hard rules

- Every commit on `development-branch` deploys live and the leaderboard scores it at once. Never edit or commit `development-branch` directly. Change a fork branch, test it, and merge with a pull request only when it is clearly better, then deploy in the same step.
- Last merge and deploy by 15:55. The org is read-only from 16:00. The coach loop stops at 15:45.
- Change only the agent's prompt, initial message and tool descriptions. Never the names or parameters of `get_catalog`, `price_quote`, `create_order`. The catalog is read-only. Never edit the 20 public tests.
- No prompt tricks aimed at the simulated buyer: they disqualify the change. Proposals must be general sales behaviour, never facts about one public buyer, because 35 % of the score comes from unseen buyers.
- Scoring: a counted sale is worth 12 x the final monthly fee, plus setup unless waived. It counts only with a clear yes, a price equal to the catalog and the last `price_quote`, a plan that covers the need and fits the budget. A discount above 15 % costs -200. Two `create_order` calls count 0.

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
- Each branch runs all 20 public tests and the 20 custom buyers twice (80 runs). Keep = at least 5 % more counted-sales EUR than the baseline and no regression (a test that sold in both baseline runs and in neither proposal run). A `mixed` result goes to a human. Nothing else merges.
- Only the baseline and the kept winner are triaged. Proposal branches are scored by `order-reader` plus the Northstar grade.
- After a discard, the next proposals must be new directions: the proposer reads the logs and never repeats a discarded change without a reason.

### Custom buyers

Twenty extra tests, `C-001` to `C-020`, add variability to check that a change generalises beyond the 20 public buyers. They use the public persona template, sit in the Tests folder `custom`, They are on `development-branch`, so every fork branch has them. They cover a needed discount (C-001), fiber with TV and no lines (C-002), three lines with portability (C-003), a demand for more than 15 % off (C-004), a need added after the first quote (C-005) and a hesitant buyer who asks to call back, `FIB_600_1` + `MESH` = 47 (C-006), an impatient buyer who wants one question at a time (C-007), a buyer who asks for the top plan but needs a cheap one (C-008), a tight fit that needs the setup fee waived (C-009), a buyer who quotes a wrong website price (C-010), two mobile lines and no fiber, `MOB_1` + `LINE_30` = 23 (C-011), a buyer with no need who gives in if pushed (C-012), an early yes before any price (C-013), a need that no plan fits even at 15 % off, so the right result is no sale (C-014), a suspicious buyer who forgot leaving the number (C-015), five lines, `FIB_1G_4` + `LINE_UNL` = 101 (C-016), a buyer with budget room where an extra fixes a real problem (C-017), `MESH` on 1 Gb (C-018), a buyer who drops the TV pack after the first quote (C-019) and a chatty buyer who drifts off topic (C-020). C-016, C-017, C-018 and C-020 also use a different opening message. The coach loop runs them in every batch, but they stay separate: only the public set decides keep or discard, and their EUR and regressions go on their own line in `CHANGELOG.md` and `coach/LOG.md`. `compare_batches.py` splits them by the `C-` prefix.

### Gotchas

- A run's branch is the `branch_name` field of `get_adversarial_test_runs`, not `execution_environment` (fork-branch runs also report `development`). The same call gives `target_run_id`, `commit_id` and the Northstar grade in `audit_remarks`. `view_run` does not show the grade.
- `adversarial_input_snapshot` is the hidden buyer persona. Never pass it to a classifier or proposer.
- The Twin `orders` table has `run_id` empty: read orders from the run transcript (`view_run` `action: node` on the agent node).
- A subagent cannot start other subagents. Anything that fans out to `run-triager` or `order-reader` runs in the main session.
- The Northstar grading is not consistent on conditional yeses (it failed P-006 but passed P-007, P-015, P-017 with the same pattern). Measure twice before you trust a change.
- Known triage false positives: "100% fiber" flagged as `unsupported-claim` (the prompt supports it). `change-proposer` checks findings against the prompt and ignores these.
