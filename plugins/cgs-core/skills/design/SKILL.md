---
name: design
description: "Design one game system: rules, numbers, formulas, edge cases, acceptance criteria."
argument-hint: "<system name>"
---

# System design

System: $ARGUMENTS

Read `design/brief.md` and existing documents in `design/gdd/` first; do not contradict them silently.

Write `design/gdd/<system>.md` section by section, getting approval for each:

1. **Purpose**: which pillar it serves and what decision it gives the player.
2. **Rules**: states, inputs, outcomes, in testable sentences.
3. **Numbers**: table of tunables with default, safe range, effect, and the data file that will hold them.
4. **Formulas**: variables, ranges, a worked example.
5. **Feedback**: what the player sees, hears and feels.
6. **Edge cases**: at least five, each with the expected behavior.
7. **Dependencies**: systems it needs and systems that need it.
8. **Acceptance criteria**: yes/no checks a tester can run.
9. **Open questions** and how playtesting will answer them.

When an existing rule or number changes, search the other design documents, data files and tests for it, update them together and list what changed.

For small features, a half-page version with sections 1, 2, 3 and 8 is enough. Ask which size the person wants if unclear.
