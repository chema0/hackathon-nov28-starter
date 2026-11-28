# Coach log

One block per coach-loop iteration, newest first. Format and rules: `.claude/skills/coach-loop/SKILL.md`. Each tested change also gets an entry in `CHANGELOG.md`.

## Coach review · 15:45 (outside the loop)
- trigger: leaderboard 15:07 showed Team 04 last (3,720 EUR, 8 orders) while our own batches of the same commit sold 12 of 20.
- found: (1) the loop measured only our own tests; the leaderboard is scored on `zz-scorer-public-*` branches with the scorer's buyers, who raise the BlueWave objection since 13:45, and the loop never read them; (2) a 5 % keep threshold sits inside run-to-run noise: batches of one commit differed by up to 26 %; (3) teammates committed on `development-branch` between a baseline and a merge (model change 15:24), so a kept comparison could be stale.
- change: `/coach-loop` step 0 reads the newest scorer branch of the live commit (read-only) and uses it as evidence when it sells 3 or more tests fewer than our baseline; `compare_batches.py` reports `baseline_noise` and keeps only above it (`--self-check` covers it); step 6 checks the head of `development-branch` before merging.
- not tested in a loop run: the org froze at 16:00. Reading the scorer branches by hand at 15:10 is what found the "I can't confirm" losses fixed in Iteration 6 (leaderboard 3,720 -> 5,616 EUR at 15:32).

## Hotfix · 14:09 (outside the loop, market update)
- trigger: organisers' market update 13:45: FIB_600_2 55 -> 49, maximum discount 15 % -> 10 % (above 10 % costs -200), BlueWave buyers on the leaderboard from 13:45; workflow changes now allowed under 4 conditions.
- change: prompt discount ladder "5, then 10, then 15 percent" -> "5, then 10 percent"; custom buyers C-021 to C-023 (BlueWave objection) added on the same branch.
- tested: hotfix-discount-cap-10, 43 runs (20 public + 23 custom, once each): public 6468 EUR, 12/20 sales; custom 8002.6 EUR, 12/23; 0 Northstar fails; max discount 5 %; no regression vs the v7 batch 20261128-1326.
- decision: merged PR #7 as 0e07a33 and deployed 14:09, because the old prompt could now earn -200 per sale and the fix showed no regression.
- next: scorer and docs updated on git branch chore/market-update-bluewave (FIB_600_2 49, cap 10 %, 23 custom buyers, 86 runs per batch); new baseline = development-branch 0e07a33; BlueWave buyers C-021 to C-023 sold 0/3: the competitor objection is the next direction.

## Iteration 3 · 13:21
- baseline: development-branch 01a221e2 (v3 + P3 + gpt-6.1-terra), batch 20261128-1249: 19/40, 10212 EUR with the catalog-checked scorer (22/40, 12818 EUR with the old one); the 14 lost runs triaged: weak-objection-handling 10, gave-up-early 2, unsupported-claim 1, plan-misfit 1. Root causes found in the prompt text: section 3 told the agent to say "no commitment so they can leave if it doesn't deliver"; section 4 told it that "every answer ends by asking for the decision". Also price_quote charges a repeated extra once (P-009 55 vs 63, P-002 87 vs 95, P-017 77 vs 85).
- proposals (human-chosen directions, edits from change-proposer and the live prompt): A objection routine; B one close per objection; C P2 rebased. Dropped: a third honest-gap variant (P1/P1b failed twice), question stacking (0 EUR).
- tested (60 runs each, 20 public x2 + 10 custom x2): B 11701.8 vs 10212 EUR with the catalog-checked scorer from main PR #10 (+14.6 %, keep, no regression, order-reader scored; old scorer 15400.8 vs 12818, +20.2 %); A about 14395 EUR (about +13 %, grader-text estimate); C about 11836 EUR (about -7 %). Custom: baseline 16 sales, A 16, B 17, C 15.
- decision: B merged (PR #6) and deployed at 13:48 (deployment 14cd851). The merge was blocked by 10 uncommitted custom tests (C-011 to C-020) on development-branch; committed on development-branch at the user's explicit request (tests only), then merged.
- next: fix the repeated-extra pricing first (a prompt line: never repeat an extra id; pick a plan with enough lines): with the catalog-checked scorer those orders count 0, worth about 2-3k EUR per 40 runs (P-017 x2, P-009, P-002); then stack A on the deployed B; from now on batches include C-001 to C-020 (80 runs per branch, main PR #10); correct the prompt node id in CLAUDE.md (…6aa9220ddcbf is the prompt; …6aadc3c51d40 is the voice-agent node).

## Iteration 2 · 12:12
- baseline: development-branch 01a221ae, 23/40, 14537 EUR, top loss reasons weak-objection-handling (4), unsupported-claim (3), plan-misfit (3), order-without-explicit-yes (2)
- proposals: P1 admit missing details (unsupported-claim, 4635 EUR); P2 cheaper plan+extra before discount (plan-misfit, 1488 EUR); P3 confirm request is not a yes (order-without-explicit-yes, 1008 EUR); P1b hand-made variant of P1 with the callback only after a refused close
- tested: P1 coach-i2-p1-honest-gaps 11918 EUR (-18.0 %, discard); P2 coach-i2-p2-cheaper-combo 15698 EUR (+8.0 %, keep); P3 coach-i2-p3-confirm-not-yes 16064.6 EUR (+10.5 %, keep, 26/40); P1b coach-i2-p1b-honest-gaps-close-first 13742 EUR (-5.5 %, discard)
- decision: P3 chosen (highest EUR). PR #3 opened and approved, but merge refused: development-branch has uncommitted working changes from someone else. Waiting for the team to commit or discard them. Not deployed. The uncommitted change was only the model (gpt-5.6-luna -> gpt-6.1-terra); it was moved to branch coach-i2-p3-terra (P3 prompt + terra, commit 01a221dc) with PR #4, and is being tested. The copy on development-branch must be discarded in the UI (README §10) before either PR can merge.
- next: merge PR #4 if P3 + terra beats 16064.6 EUR, else PR #3; deploy at once; then rebase P2 on it and re-test, since P2 and P3 fix different losses.

## Iteration 1 · 11:45
- baseline: development-branch 01a221ae (v3 prompt), 23/40 counted sales, 14537 EUR (scored with order-reader, not triaged; batch runs/development-branch/20261128-1133)
- proposals: P1 tool descriptions back the v3 prompt (hand-made, not from change-proposer)
- tested: P1 coach-v5-tools 13586 EUR (-6.5 %, discard), 22/40 counted sales, no regression
- decision: discarded all, because the gain is negative; the differences are single runs on P-020, P-003, P-007 vs P-010, P-016, i.e. noise
- next: start from development-branch 01a221ae; triage its batch and run change-proposer on it. Tool descriptions are not a lever while the prompt already states the same rules.
