---
name: level
description: "Plan a level or map: metrics, pacing, guidance, blockout."
argument-hint: "<level name>"
---

# Level design

Level: $ARGUMENTS

1. Read movement and camera metrics from data files or code. If none exist, agree them first.
2. Define the level's purpose: what the player learns or proves here.
3. Beat list with expected minutes: introduce, practice, twist, test, reward.
4. Layout as ASCII map or numbered areas with connections; mark critical path, optional paths, checkpoints.
5. Guidance: landmarks, light, color and composition; where a hint appears if the player stalls.
6. Failure cases: soft locks, sequence breaks, falling out of bounds, camera traps.
7. Cost hot spots: foliage density, overdraw, shadow casters, particle areas. Name the fallback per quality tier.
8. Blockout plan using primitives or the engine's grid tools; art pass only after a playtest.

Save to `design/levels/<name>.md` after approval. For worlds built by rules instead of hand, use `ogs-systems:procgen` and keep the seed reproducible.
