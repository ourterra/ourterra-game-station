---
name: review
description: Review a code change or design document for defects before building on it.
argument-hint: "[files, diff or document]"
---

# Review

Target: $ARGUMENTS (default: uncommitted changes)

**Code**: look for wrong behavior, crashes, save/network incompatibility, security problems, per-frame allocations, missing error handling, missing tests, and violations of `.claude/rules/`. Engine pitfalls: freed node or destroyed object access, signals or events never disconnected, physics changes outside the physics step.

**Design documents**: contradictions with the brief or other documents, undefined states, missing numbers, untestable criteria, scope risk.

Verify each finding before reporting it. Rank by severity with `file:line` or section, the failing scenario, and the fix. State what was checked and what was not.

Self-written code deserves a second pair of eyes: when the person asks, use the `code-reviewer` agent so the review starts fresh.
