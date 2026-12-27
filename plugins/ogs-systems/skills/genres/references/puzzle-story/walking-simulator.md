# Exploration (walking simulator)

**Promise:** A place tells me its story if I pay attention.  
**Study:** Gone Home, Dear Esther  
**Common mixes:** horror, narrative, puzzle light  
**Engine fit:** Godot, Unity or Unreal; three.js for small web scenes

## Core loop

- Moment: walk, look, pick up, listen.
- Session: piece together what happened in one place.
- Long term: a story with a turn that recontextualises the space.

## Build in this order

1. Comfortable first or third person movement.
2. Inspect objects with rotation and notes.
3. Audio logs or narration triggered by places.
4. Level designed to lead the eye.
5. Recap journal.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Walk speed | 1.5 to 3 m/s with optional run | calm but not slow |
| Play length | 1 to 3 h | complete in one or two sittings |
| Points of interest | every 30 to 60 s of walking | curiosity stays fed |

## Design rules

- Environment does the storytelling.
- Gate the story by place, not by puzzle difficulty.
- Every room answers one question and asks another.
- Lead with light, sound and composition.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Boredom | empty spaces | tighten the map and add details |
| Missed story | optional key items | place essentials on the main path |
| Motion sickness | camera bob and narrow view | settings |
| Unclear end | no signal | clear finale |

## Data model

- Points of interest and their triggers.
- Collected notes and visited places.

## Technical notes

- Stream or hide areas for performance.
- Audio occlusion and reverb zones add much for little cost.
- Lighting is the main tool: budget it.

## Tests to write first

- The main route is walkable without jumping tricks.
- Story triggers make sense from any approach direction.
- The player cannot leave the world.

## First prototype

One house or clearing with six objects that tell a small story.

**Done when:** A player retells the story correctly afterwards.

## Playtest

- Objects ignored.
- Paths walked (heatmap).
- What players think happened.

## Art and audio

- Composition and light to guide.
- Ambient soundscape layered by area.
- Consistent style; detail where the player looks.

## Accessibility

- Subtitles for all audio with speaker names.
- Camera comfort options.
- Run toggle.

## Cost and cut list

- Expensive: environment art.
- Cut first: area size.

## Station skills

`ogs-systems:audio`, `ogs-graphics:lighting`, `ogs-graphics:fog`, `ogs-assets:meshes`
