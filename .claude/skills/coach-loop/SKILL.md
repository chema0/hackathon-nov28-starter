---
name: coach-loop
description: Runs the Nimbus coach loop - measure development-branch, get change proposals, test each on its own fork branch, keep the clearly better one (merge and deploy) or discard all, log every step. Use when the user says "coach loop", "/coach-loop", or asks to improve the sales agent on its own.
---

# Coach loop

Improve the Nimbus sales agent on its own: measure, propose, test, keep or discard, log, repeat. Terms are in `GLOSSARY.md`. Run triage is in `docs/run-triage.md`.

Starting this skill is the user's approval for these actions, and only these: create fork branches, edit and commit them, and open, approve, merge and deploy a pull request into `development-branch` for a proposal whose decision is `keep`. Never edit or commit `development-branch` directly: every commit there goes live and is scored at once. If a tool or the harness denies an action, stop and tell the user. Do not retry.

## Fixed values

| What | Value |
|---|---|
| Workflow (`use_case_id`) | `01a21e9a-e4ec-7c6c-9e82-651ed3cbe133` |
| `development-branch` id | `01a21e9a-e4f3-7317-b677-83279badcd77` |
| Agent node | `01a21e9a-e55b-7cd3-b976-6aadc3c51d40` |
| Prompt node (for `update_prompt`, `get_prompt_editing_context`) | `01a21e9a-e55b-7cd3-b976-6aa9220ddcbf` |
| Authoring mode | Classic |
| Runs per test per branch | 2 (20 public tests and 23 custom buyers, so 86 runs per batch) |
| Keep threshold | gain of 5 % or more in counted-sales EUR, above the baseline's own noise, and no regression |
| Stop | at 15:45, after 2 iterations in a row with no kept change, or when the user says stop |

## Setup, once per session

1. `start_authoring_session` with `mode` `classic`. Pass its `authoring_session_id` on every HappyRobot call that accepts it.
2. `get_adversarial_tests` with `useCaseId` and `branchId` of `development-branch`. Keep the 20 public tests (`P-001` to `P-020`) and the 23 custom buyers (`C-001` to `C-023`, folder `custom`): their `testId` and name. Ignore other tests the team added.
3. `get_deployment_targets`: keep the id of the target for the `development` environment.
4. Read the last block of `coach/LOG.md` to continue the iteration count.

## Run a batch on one branch

1. Note the start time. For each test, call `run_adversarial_test` twice with `testId`, `useCaseId`, `branchId` and `adversarialInputs` `{}`. Start all runs at once.
2. A run takes 20 to 70 seconds. Do other work, then call `get_adversarial_test_runs` (`testId`, `useCaseId`, `branchId`) per test. Keep the runs on this `branch_name` that started after the start time. Wait until each test has 2 finished runs. A run that stays unfinished after 5 minutes is `run-stuck`: score it as no sale.
3. Write `runs/<branch_name>/<YYYYMMDD-HHMM>.manifest.json`: one entry per run with `test`, `run_id` (`target_run_id`), `branch_name`, `commit_id` and `northstar_grade` (`passed` or `failed`, from `audit_remarks`). Never copy `adversarial_input_snapshot`: the persona stays hidden.

**Score** a batch (proposal branches): start one `order-reader` agent per run, all in parallel, with `run_id` and `test`. Write `runs/<branch_name>/<ts>.json`: each manifest entry plus `order_calls` and `order` from its reader.

**Triage** a batch (the baseline and the winner only): start one `run-triager` agent per run, all in parallel, with `run_id`, `test`, `branch_name` and `northstar_grade`. Save each reply to `runs/<branch_name>/<ts>/<run_id>.json`, then run `python3 scripts/merge_batch.py runs/<branch_name>/<ts>`. It writes `<ts>.json` and `<ts>.md`. Fix or re-run any run that it lists under rule violations.

## One iteration

0. **Scorer check.** The leaderboard is not scored on our tests. Every 15 minutes staff fork a branch `zz-scorer-public-<UTC time>` from the deployed commit and run their own copy of the 20 public buyers there; since 13:45 those buyers raise the BlueWave objection, ours do not. `get_workflows` with `workflow_id` lists the branches: take the newest `zz-scorer-public-*` whose `head_commit_id` is the last commit of `development-branch`. Read its runs only (`get_adversarial_tests`, `get_adversarial_test_runs`, then score them like a batch with `order-reader`); never run, edit or fork anything there. Save it as `runs/<scorer branch>/<ts>.json` and triage its no-sale runs. Log its counted sales and EUR next to the baseline. If the scorer batch sells 3 or more public tests fewer than our baseline, the gap is the first thing to fix: pass the scorer batch to `change-proposer` as `batch` instead of our baseline.
1. **Baseline.** Use the last triaged batch of `development-branch` if its `commit_id` is still the branch's last commit and the catalog in `scripts/merge_batch.py` (`PLANS`, `EXTRAS`, `MAX_DISCOUNT`) has not changed since that batch. A catalog change in the Twin makes no commit. Otherwise run and triage a new batch on `development-branch`.
2. **Propose.** Start one `change-proposer` agent with `batch` (the baseline path without extension) and `branch_id` of `development-branch`. Save its reply to `<baseline>.proposals.md`.
3. **Apply.** For each proposal `Pk`: `create_branch` from `development-branch`, named `coach-i<n>-p<k>-<short-slug>`. Apply the proposal's `apply` block with the named tool on that branch (`target` `{"type": "branch", ...}`). Read the result back with `get_prompt_editing_context` and check that the change is there and nothing else changed. `commit_branch` with the proposal title as the message.
4. **Test.** Run and score a batch on every proposal branch, all branches in parallel.
5. **Compare.** For each branch run `python3 scripts/compare_batches.py <baseline>.json runs/<branch>/<ts>.json`. It prints `baseline_eur`, `proposal_eur`, `gain`, `regressions` and `decision`:
   Only public tests decide. The script also prints `custom_baseline_eur`, `custom_proposal_eur` and `custom_regressions` for the custom buyers: log them, never use them to keep or discard.
   - `keep`: gain of 5 % or more, above `baseline_noise`, and no regression. A regression is a test that sold in both baseline runs and in neither proposal run. `baseline_noise` is the relative EUR difference between the first and the second run of each test in the baseline: two batches of one commit have differed by up to 26 %, so a smaller gain proves nothing.
   - `mixed`: some gain, but below 5 %, below `baseline_noise` or with a regression.
   - `discard`: no gain.
6. **Decide.**
   - One or more `keep`: take the one with the highest `proposal_eur`. First check with `get_commit_history` that the last commit of `development-branch` is still the baseline's `commit_id`. If someone committed there since (a teammate's merge or a direct commit), the comparison no longer holds: fork a new branch from the new head, apply the proposal again, and test it against a new baseline before merging. Then `create_pull_request` from its branch to `development-branch`, `review_pull_request` with `approve`, `get_pull_request` until `merge_blockers` is empty, `merge_pull_request`, then at once `create_deployment` on the development target. Check with `get_deployment_target` that the deployed commit is the last commit of `development-branch`. Then triage the winner's batch: it becomes the next baseline.
   - No `keep` but a `mixed`: show the user the best `mixed` result (gain, regressions, proposal) and wait for their decision. Merge only on their yes.
   - Otherwise: discard all. Leave the branches as they are.
7. **Log.** See below. Then check the stop rules and start the next iteration. After a discard, the next `change-proposer` call sees the failed proposals in the logs and must propose new directions.

## Log

`CHANGELOG.md` (judges read it): one entry per tested proposal, newest first, in its template. Use `deployed` for the merged one and `rolled back` for every other, with `made by: coach`. `evidence` is the proposal's evidence line. `change` is the exact edit. `result` is `public set <baseline_eur> -> <proposal_eur> EUR over 40 runs (gain x %)`, plus the regressions, then `· custom buyers <custom_baseline_eur> -> <custom_proposal_eur> EUR over 46 runs`, plus the custom regressions.

`coach/LOG.md` (the team's step log): one block per iteration, newest first:

```
## Iteration <n> · <HH:MM>
- baseline: <branch> <commit8>, public <counted sales>/40 <EUR> EUR, custom <counted sales>/40 <EUR> EUR, top loss reasons <mode (n)>, ...
- proposals: P1 <title> (<mode>, <EUR at stake>); P2 ...; P3 ...
- tested: P1 <branch> <EUR> (<gain>, <decision>, custom <EUR>); P2 ...; P3 ...
- decision: <merged Pk as commit8 and deployed | showed mixed Pk to the user: answer | discarded all>, because <reason>
- next: <what the next iteration starts from>
```

Commit both files to the git repo after each iteration. Push only if the user asked for it when they started the loop.
