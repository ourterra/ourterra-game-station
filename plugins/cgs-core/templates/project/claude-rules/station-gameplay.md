---
paths:
  - "src/**"
  - "scripts/**"
  - "Assets/**/*.cs"
  - "Source/**"
  - "**/*.gd"
  - "game/**"
  - "**/*.lua"
  - "**/*.script"
---

# Gameplay code

- Tunable values come from data (Resources, ScriptableObjects, DataAssets, JSON), not from literals.
- Movement and timers use delta time; physics runs in the fixed or physics step.
- Game systems communicate through signals or events; gameplay never calls UI code.
- Seed randomness that affects gameplay, so a run can be replayed.
- Keep rules testable without a scene where the engine allows it.
- Version every save format and migrate old saves.
