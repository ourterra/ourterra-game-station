---
name: patterns
description: "Game code patterns: state machines, events, pooling, data-driven design, game loop."
argument-hint: "[system]"
---

# Game code patterns

Arguments: $ARGUMENTS

Pick the smallest pattern that solves the problem in front of you; a pattern added "for later"
is code to maintain today.

| Problem | Pattern | Built in |
|---|---|---|
| Behaviour that depends on a mode (idle, run, attack) | state machine | Godot `AnimationTree` for animation, Unity Animator, Unreal StateTree |
| Many listeners for one event | signals / events | Godot signals and an autoload, C# events or ScriptableObject channels, Unreal delegates |
| Thousands of short-lived objects | object pool | Unity `ObjectPool<T>`; elsewhere a small pool |
| Balancing numbers in code | data-driven design | Godot `Resource`, ScriptableObject, Data Assets, JSON on the web |
| Physics that changes with frame rate | fixed timestep | `_physics_process`, `FixedUpdate`, Unreal fixed tick via settings; own loop on the web |

Rules:

- Composition over deep inheritance: health, hurtbox and mover are components.
- Dependencies point downward; children signal up, parents call down.
- Simulation state is plain data, separate from presentation. It makes saving, replays,
  tests and multiplayer possible later.
- Randomness that matters uses a seeded generator owned by the system.
- One test per rule of the game, not per node.

Tested building blocks: [references/snippets.md](references/snippets.md).
