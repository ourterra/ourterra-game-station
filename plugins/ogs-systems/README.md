# Ourterra Game Station Systems

Engine-neutral guidance for the systems most games need, with the matching tool in Godot 4,
Unity 6, Unreal Engine 5 and the web. For Roblox, Defold, LÖVE, Bevy, pygame and
Ebitengine the same principles apply; their engine plugins hold the specifics.

| Skill | For |
|---|---|
| `patterns` | state machines, signals, pooling, data-driven design |
| `physics` | Jolt and engine physics, layers, stability |
| `navigation` | Recast/Detour navigation meshes and agents |
| `ai` | behaviour, perception, utility scoring |
| `terrain` | heightfields, Terrain3D, voxels, chunks |
| `procgen` | seeded generation and validation |
| `vfx` | particles and effects, budgets, flashing safety |
| `animation` | rigs, blending, root motion, retargeting |
| `audio` | buses, variation, adaptive music |
| `input` | actions, rebinding, touch and gamepad |
| `ui` | scaling, safe areas, focus, menus |
| `saves` | versioned, safe save files |
| `multiplayer` | authority, prediction, testing |
| `feel` | camera, shake, hit pause, forgiveness |
| `2d` | sprites, tilemaps, pixel art, parallax |
| `dialogue` | Ink, Yarn Spinner, Dialogic, branching |
| `genres` | 74 genre guides, one file each, with art direction |

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-systems@ourterra-game-station
```

## What is tested

Code examples are compiled or syntax-checked by `tests/compile_snippets.py`; the navigation
example was also run in Node with `recast-navigation` 0.44. The advice for Unity and Unreal
comes from their documentation and was not run in their editors.
