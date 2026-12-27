# Sandbox building

**Promise:** Anything I imagine can be built and shared.  
**Study:** Minecraft, Terraria  
**Common mixes:** survival, education, digital toy  
**Engine fit:** Unity, Godot with Voxel Tools, Bevy, three.js or Roblox

## Core loop

- Moment: place, remove, shape.
- Session: finish a part of a creation.
- Long term: bigger projects, redstone-like logic, sharing.

## Build in this order

1. Voxel or snapping block system.
2. Chunked meshing with face culling.
3. Palette of materials.
4. Creative flight or tools.
5. Save and export of builds.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Chunk size | 16 or 32 blocks | meshing cost and streaming |
| Reach | 5 to 8 blocks | comfortable building |
| Undo | available in creative | fearless experiments |

## Design rules

- Placement is precise and predictable.
- Tools for copy, mirror and fill appear early.
- Performance holds for big builds.
- Builds are never lost.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frame rate collapses | one mesh per block | greedy meshing per chunk |
| Holes between chunks | neighbour data missing | rebuild neighbours on edits |
| Memory growth | keeping all chunks | unload distant chunks |
| Boring creative mode | no goals | prompts, challenges and sharing |

## Data model

- Chunk: compact block array.
- Block palette with properties.
- Saved chunk changes.

## Technical notes

- Generate chunk meshes on a worker thread.
- Compress chunks (run-length).
- Lighting is a separate, incremental pass.

## Tests to write first

- Edits on a chunk border update both meshes.
- Saving and loading reproduce the blocks exactly.
- Memory stays bounded while travelling far.

## First prototype

A flat world, five blocks, place and remove, save.

**Done when:** A player builds something recognisable and shows it.

## Playtest

- Edit latency.
- Tools used.
- Size of builds.

## Art and audio

- Consistent block textures.
- Soft ambient occlusion for depth.
- Distinct place and break sounds.

## Accessibility

- Remapping and toggle flight.
- High-contrast block outline.
- Motion comfort settings.

## Cost and cut list

- Moderate art, engine work matters.
- Cut first: survival layer.

## Station skills

`ogs-systems:terrain`, `ogs-systems:saves`, `ogs-systems:procgen`, `ogs-systems:input`, `ogs-core:perf`
