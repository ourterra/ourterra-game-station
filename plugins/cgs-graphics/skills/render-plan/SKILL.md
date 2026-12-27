---
name: render-plan
description: Choose renderer, effects and budgets for a look on the target devices.
argument-hint: "[look or reference] [platforms]"
---

# Render plan

Arguments: $ARGUMENTS

1. Read the engine, its version and the renderer from the project; read the targets from
   `.gamestation/` if present. Ask only for what is missing: devices with frame rate, one
   visual reference, 2D or 3D.
2. Pick the renderer per target (table below). The weakest target decides which effects
   are core and which are extras.
3. Choose the effects from the matrix. For each one note: purpose in the picture, the
   fallback on weaker targets, and how to switch it off.
4. Write `docs/render-plan.md`: targets, renderer, budgets, effect list, order of work.

## Renderer per target

| Engine | PC / Mac | iPhone, iPad, Android | Browser |
|---|---|---|---|
| Godot 4 | Forward+ | Mobile | Compatibility (only option) |
| Unity 6 | URP, Forward+ | URP, check overdraw on devices | URP |
| Unreal 5 | deferred, Lumen and Nanite | mobile renderer | not a practical target (experimental in 5.9) |
| three.js | WebGLRenderer | same, lower tier | same |

## Effect matrix (verified October 2026)

| Effect | Godot Forward+ | Godot Mobile | Godot Compatibility | Unity 6.7 URP | Unreal 5 | three.js |
|---|---|---|---|---|---|---|
| Volumetric fog | yes | no | no | no built-in | yes | custom pass (template) |
| Screen-space reflections | yes | no | no | yes | yes | no built-in pass |
| Real-time GI | SDFGI, VoxelGI | no | no | Surface Cache GI | Lumen | no |
| Soft sun shadows that widen with distance | angular distance | no | no | no | virtual shadow maps | no |
| Film LUT | yes | yes | yes | yes | yes | yes |

## Starting budgets

Treat these as hypotheses until measured on the real device, then write down the measured ones.

| Target | Frame | Draw calls | Visible triangles |
|---|---|---|---|
| Mid-range phone or browser | 33 ms (30 fps) | 300 | 0.5-1 M |
| Desktop or recent console | 16.6 ms (60 fps) | 2000 | 3-6 M |

Then hand over: `cgs-graphics:materials`, `lighting`, `weather`, `water`, `fog`, `forest`, `grading`.
