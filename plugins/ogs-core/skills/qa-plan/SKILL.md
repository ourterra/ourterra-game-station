---
name: qa-plan
description: "Test plan for a milestone or release: devices, edge cases, regressions."
argument-hint: "[milestone or feature]"
disable-model-invocation: true
---

# QA plan

Scope: $ARGUMENTS

Produce `production/qa/<name>.md`:

1. **In scope / out of scope.**
2. **Devices and builds**: weakest target first; real devices, not only the editor or simulator.
3. **Smoke list** (under 5 minutes): launch, new game, core loop, save, load, quit.
4. **Feature checks** from acceptance criteria.
5. **Edge cases**: pause and resume, app backgrounded, phone call or notification, rotation, resize, unplugged controller, no network, full storage, language switch, very long session.
6. **Regression list** from past bugs.
7. **Performance and stability**: frame time, load times, and a soak run: play or idle for at least 30 minutes while logging memory and frame time; steady growth is a leak.
8. **Exit criteria**: allowed open bugs by severity.

Automate what repeats; mark the rest as manual with steps and expected result.
