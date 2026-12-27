---
name: animation
description: "Character animation: rigs, state machines, blending, root motion, retargeting, IK."
argument-hint: "[character]"
---

# Character animation

Arguments: $ARGUMENTS

Choose one skeleton for all humanoids before importing anything: Godot
`SkeletonProfileHumanoid` with a `BoneMap` in the import dock, Unity Humanoid avatar, Unreal
mannequin skeleton with the IK Retargeter.

| Task | Godot | Unity | Unreal | Web |
|---|---|---|---|---|
| States and blends | `AnimationTree` (state machine, blend spaces) | Animator Controller | Animation Blueprint | `AnimationMixer`, `crossFadeTo` |
| Root motion | `root_motion_track` | Apply Root Motion | root motion montage | move the object yourself |
| Feet and hands | IK modifiers (`TwoBoneIK3D`) | Animation Rigging | Control Rig | custom or CCD IK solver |

Rules:

- Gameplay decides, animation shows: hit frames come from events on the clip, movement speed
  from the controller; match the clip speed to it so feet do not slide.
- In-place clips are simpler; use root motion only where the distance must match the animation.
- Short blends (0.1-0.2 s) for actions; an attack starts at once when the button is pressed.
- 2D: sprite sheets with a fixed frame rate and pivot; keep the pivot at the feet.

Sources and licences: Quaternius and Kenney are CC0. Mixamo animations may ship inside a game,
but the raw files must not be redistributed: keep them out of public repositories.
Record every file with `cgs-core:licenses`.
