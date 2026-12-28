# Ourterra Game Station Assets

Generators that create game assets on your own computer, so a new project has surfaces, effects, props, plants, a sky, colour grading and sounds without downloading anything or checking third-party licenses. Plus guidance on free asset sources and local AI models.

| Skill | What you get |
|---|---|
| `textures` | Tileable PBR sets for nature (bark, mud, leather, rock, moss) and buildings (brick, stone, plaster, slate, cobble, planks, wood, metal, iron), alpha cards (needles, fern, grass), and effect flipbooks (smoke, fire, explosion, dust, sparks) |
| `lighting-assets` | Equirectangular HDR skies with sun direction; LUTs for three.js, Godot, Unity and Unreal |
| `sounds` | Rain and wind loops, thunder, footsteps, game and UI effects |
| `meshes` | GLB files with LODs: spruce, pine, rock, fern, grass, and barrel, crate, pipe, lamp, fence, bench |
| `optimize` | glTF-Transform workflow for size, draw calls and LODs |
| `sources` | CC0 and other sources, redistribution limits, character animation |
| `ai-generation` | Images, seamless PBR textures, music and sound effects with local AI through ComfyUI |

Agent: `asset-producer`.

Example: `templates/godot-street`, a Godot scene in which every surface, prop and effect is generated.

Requirements: Python 3.9+, `pip install numpy pillow`; `ai-generation` also needs ComfyUI and the model files you choose to download. Generators record each file in `assets/ledger.csv` when the project has one (`/ogs-core:init` creates it).

The procedural assets are good for prototypes, learning and stylised games. They do not replace an artist for hero assets or characters.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-assets@ourterra-game-station
```
