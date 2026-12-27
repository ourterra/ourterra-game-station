---
name: plan
description: Milestones and tasks with acceptance criteria, sizes and risks.
argument-hint: "[milestone or scope]"
---

# Plan

Scope: $ARGUMENTS

1. Read `design/brief.md`, design documents and the current `production/plan.md`.
2. Milestones, each with a yes/no exit test:
   1. **Prototype**: the biggest risk answered.
   2. **Vertical slice**: a few minutes at near-final quality on the weakest device.
   3. **Alpha**: all systems in, content incomplete.
   4. **Beta**: content complete, bugs only.
   5. **Release**.
   For small or school projects, merge steps: prototype → playable → polished.
3. Detail only the current milestone: tasks with outcome, acceptance criteria, size (S/M, split L), dependencies, risk.
4. Put uncertain work first. Reserve time for testing and fixing; say what gets cut if time runs out.
5. Scope check on request: compare finished and remaining work with the time left, using how long past tasks took. If it does not fit, propose cuts, never longer days.
6. Keep a short technical debt list (what, cost if left, when to fix).
7. Save after approval. When a task finishes, update its state and note what took longer than expected.
