---
name: milestone
description: "Gate review of a milestone: go, fix or cut."
argument-hint: "[milestone]"
disable-model-invocation: true
---

# Milestone review

Milestone: $ARGUMENTS

1. Read the milestone's exit test and task list in `production/plan.md`.
2. Verify each item with evidence: a test run, a build, a measurement, or a playtest note. Items without evidence are NOT CHECKED, not done.
3. Check the performance budget on the target device and the asset ledger.
4. Verdict: **PASS**, **PASS WITH DEBT** (list it with owners and dates), or **FAIL** (the blocking items).
5. Propose scope cuts if the next milestone does not fit.
6. Save to `production/reviews/<date>-<milestone>.md` after approval.
