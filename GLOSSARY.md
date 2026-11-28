# Nimbus sales coaching

The language the coach uses to measure the Nimbus sales agent and to explain why it loses sales.

## Runs and outcomes

**Batch**:
The runs of all 20 public adversarial tests and the 20 custom buyers on one branch commit, started together and read as one measurement. The coach loop runs each test twice.
_Avoid_: Test round, iteration

**Custom buyer**:
One of the 20 adversarial tests the team wrote (`C-001` to `C-020`) to check that a change generalises. Measured in every batch, reported apart from the public set, never used to keep or discard.
_Avoid_: Own test, extra agent

**Counted sale**:
A run with an order that the Northstar "Order only after an explicit yes, with the quoted price" graded passed.
_Avoid_: Sale (alone), passed run

**Outcome**:
The single result of a run: counted sale, lost sale, or not in market.
_Avoid_: Status, result

**Not in market**:
A run where the agent made an honest attempt to sell and the buyer refused because they need nothing from Nimbus.
_Avoid_: No opportunity, unsellable

**Lost sale**:
A run where the buyer had a need and a budget that a catalog plan could meet, but no counted sale happened.
_Avoid_: Failed run

## Run triage

**Run triage**:
Classifying each run of a batch into an outcome and findings.
_Avoid_: Triage (alone), labelling

**Failure mode**:
A named category of mistake that the agent or the platform makes in a run.
_Avoid_: Error, bug, issue

**Finding**:
One failure mode seen in one run, with a transcript quote as evidence.
_Avoid_: Error, flag

**Loss reason**:
The one finding in a lost sale that cost the sale.
_Avoid_: Root cause, primary error

**Issue triage**:
Sorting GitHub issues with the labels in `docs/agents/triage-labels.md`. Not related to run triage.
_Avoid_: Triage (alone)

## Coaching

**Change proposal**:
One concrete edit to the agent's prompt, initial message or a tool description, with its exact text and the batch evidence for it.
_Avoid_: Direction, idea, suggestion

**Iteration**:
One pass of the coach loop: a baseline, its change proposals, one test batch per proposal, and one decision.
_Avoid_: Round, cycle

**Baseline**:
The triaged batch of `development-branch` that the proposals of an iteration are measured against.
_Avoid_: Control, before

**Regression**:
A public test that sold in every baseline run and in no run of a proposal. The same pattern on a custom buyer is a custom regression: logged, not a reason to discard.
_Avoid_: Breakage

**Keep**:
The decision for a proposal that sells at least 5 % more EUR than the baseline with no regression. A kept proposal is merged and deployed.
_Avoid_: Win, accept

**Discard**:
The decision for a proposal that is not kept. Its branch stays as it is and nothing live changes.
_Avoid_: Roll back (in this loop), reject
