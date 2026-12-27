---
name: status
description: "Where the game project stands and the next step. Use for \"what next\"."
---

# Status

1. Read what exists: `CLAUDE.md`, `design/brief.md`, `design/gdd/`, `design/decisions/`, `production/plan.md`, `production/bugs/`, `git status`, the last 15 commits.
2. Report in this order:
   - Current milestone and its exit test.
   - Done since the last plan update, in progress, blocked.
   - Open bugs by severity.
   - Gaps that will hurt next (for example: no performance budget, no test, unlicensed assets).
3. Recommend **one** next step with the command for it, and at most two alternatives.

Base every statement on a file or a command output. If a document is missing, say it is missing. If the code contradicts a document, report the contradiction and ask which one is right.
