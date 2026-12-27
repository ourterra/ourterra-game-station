---
name: architecture
description: Code structure and technical decision records before building larger systems.
argument-hint: "[question or system]"
---

# Architecture

Question: $ARGUMENTS

1. Read the brief, the performance budget, existing ADRs and the current code layout.
2. For a new project write `design/architecture.md`: modules and their dependencies (one direction), scene or level structure, data files and formats, events between systems, save format with version number, platform layer, test strategy.
3. For a single decision write an ADR in `design/decisions/NNNN-title.md`: context, options with trade-offs (include "do nothing"), decision, consequences, how to verify, when to revisit.
4. Check engine-specific APIs against the installed version, not memory. Mark anything unverified.
5. Get approval before writing, and before any refactor that follows from the decision.

Use `ogs-systems:patterns` for common game architecture patterns. For deep reviews, the `technical-director` agent can give a second opinion when the person asks.
