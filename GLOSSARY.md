# Nimbus sales coaching

The language the coach uses to measure the Nimbus sales agent and to explain why it loses sales.

## Runs and outcomes

**Batch**:
The latest run of each public adversarial test on one branch, read as one test pass.
_Avoid_: Test round, iteration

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
