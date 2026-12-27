# Hidden object

**Promise:** Spot things others miss in a rich, charming scene.  
**Study:** Hidden Folks, Mystery Case Files  
**Common mixes:** narrative, casual, education  
**Engine fit:** Defold, Godot, Unity, Phaser or PixiJS

## Core loop

- Moment: scan the scene and tap a found object.
- Session: find a list in one or two scenes.
- Long term: many scenes with a story thread.

## Build in this order

1. Large scene with zoom and pan.
2. Object list with names or silhouettes.
3. Forgiving hit areas.
4. Hint with cooldown.
5. Small interactive surprises.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Objects per scene | 10 to 30 | focused but rich |
| Hit area | larger than the drawing on touch | fair tapping |
| Hint cooldown | 30 to 60 s | help when stuck |
| Penalty for wrong tap | none or tiny | exploring is fun |

## Design rules

- Hide with composition, not with tiny size.
- Every listed object is visible at some zoom.
- Scenes reward curiosity with small reactions.
- Same names used consistently per language.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frustration | objects blend completely | contrast edges and hints |
| Random tapping | penalties absent and large scene | slight cooldown after many misses |
| Bad on phones | no zoom | pinch zoom and pan |
| Translation problems | object names baked into art | text outside the art |

## Data model

- Scene: image and object list with hit areas.
- Found objects and hints used.

## Technical notes

- Define hotspots as data over the artwork.
- Split huge scenes into textures within device limits.
- Test on the smallest screen.

## Tests to write first

- Every listed object has a hit area inside the image.
- Hit areas work at every screen size and zoom level.
- No object is counted twice.

## First prototype

One scene with ten objects, zoom and hint.

**Done when:** A player finds everything and keeps clicking for surprises.

## Playtest

- Objects found last or never.
- Hint use.
- Zoom usage.

## Art and audio

- Dense, charming illustration.
- Each interaction has a tiny animation and sound.
- Consistent line style.

## Accessibility

- Outline hint mode.
- Zoom and larger list text.
- No time limits.

## Cost and cut list

- Expensive: detailed illustration.
- Cut first: scene count.

## Station skills

`cgs-systems:2d`, `cgs-systems:ui`, `cgs-systems:audio`, `cgs-core:localize`
