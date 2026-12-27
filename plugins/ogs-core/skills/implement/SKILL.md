---
name: implement
description: Implement a feature or task with tests and a verification run.
argument-hint: "<task>"
---

# Implement

Task: $ARGUMENTS

1. **Understand**: find the task in the plan or design document. State acceptance criteria; if there are none, propose them and get agreement.
2. **Look**: read the code and scenes involved; follow the existing style and the rules in `.claude/rules/`. Use the engine plugin's conventions skill.
3. **Plan**: files to add or change, data files for tunables, tests. For anything larger than a few files, show the plan and wait.
4. **Build** in small steps. No magic numbers, delta-time movement, events instead of cross-system references, user text through translation keys.
5. **Verify**: run tests and an engine headless check or a build. Fix what fails. Capture a screenshot or log when the change is visual and the tools allow it.
6. **Report**: what changed, what ran with its result, what is NOT CHECKED (for example device testing), and how the person can try it.

Do not claim it works if it was not executed. Do not commit or push unless asked.
