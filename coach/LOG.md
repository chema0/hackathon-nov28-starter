# Coach log

One block per coach-loop iteration, newest first. Format and rules: `.claude/skills/coach-loop/SKILL.md`. Each tested change also gets an entry in `CHANGELOG.md`.

## Iteration 1 · 11:45
- baseline: development-branch 01a221ae (v3 prompt), 23/40 counted sales, 14537 EUR (scored with order-reader, not triaged; batch runs/development-branch/20261128-1133)
- proposals: P1 tool descriptions back the v3 prompt (hand-made, not from change-proposer)
- tested: P1 coach-v5-tools 13586 EUR (-6.5 %, discard), 22/40 counted sales, no regression
- decision: discarded all, because the gain is negative; the differences are single runs on P-020, P-003, P-007 vs P-010, P-016, i.e. noise
- next: start from development-branch 01a221ae; triage its batch and run change-proposer on it. Tool descriptions are not a lever while the prompt already states the same rules.
