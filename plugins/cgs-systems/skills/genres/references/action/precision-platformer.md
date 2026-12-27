# Precision platformer

**Promise:** Every death is my fault, and the next try takes one second.  
**Study:** Celeste, Super Meat Boy  
**Common mixes:** metroidvania, speedrunning modes, puzzle platformer  
**Engine fit:** Godot, LÖVE, Defold, Ebitengine or the web

## Core loop

- Moment: execute a short sequence of exact jumps, fail, retry at once.
- Session: clear a screen, then a chapter of screens with one new idea.
- Long term: harder optional screens, time trials and death counts for mastery.

## Build in this order

1. Very consistent controller: identical jump arcs from identical input, no random physics.
2. One-screen rooms with a single respawn point each.
3. Instant respawn with a short visible reset, no loading and no menu.
4. One signature move (dash, wall jump, grapple) that the whole game builds on.
5. Death counter, room timer and a chapter select.
6. Assist options from the start, not patched in later.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Coyote time | 0.08 to 0.1 s | tight but forgiving |
| Jump buffer | 0.1 s | chains of inputs feel reliable |
| Wall coyote time | 0.08 s | wall jumps survive a late press |
| Respawn delay | under 0.5 s | retries must not interrupt the flow |
| Room length | 3 to 10 s when perfect | longer rooms need a mid checkpoint |

## Design rules

- One new idea per screen; combine only ideas already learned.
- The player sees the whole challenge before starting it.
- Hitboxes of hazards are slightly smaller than their drawing, never larger.
- Difficulty comes from execution and reading, never from hidden traps.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frustration and quitting | long walk back or slow respawn | respawn at the room start instantly |
| Jumps feel random | frame-rate dependent physics or inconsistent input sampling | fixed step and input buffering |
| Difficulty spikes | several new things at once | split into two teaching rooms |
| Players cannot tell what killed them | hazard blends into the background | contrast rule for every hazard |

## Data model

- Room: tiles, hazards, spawn point, best time and death count.
- Ability state: dash available, wall contact, grab stamina.

## Technical notes

- Deterministic movement makes replays, ghosts and speedrun records possible.
- Store per-room best time and deaths; keep the save file small and versioned.
- Test on a gamepad and keyboard; input latency is felt immediately in this genre.

## Tests to write first

- The same recorded inputs produce the same path twice.
- Dash restores exactly on landing and refills.
- Each room's spawn point is safe without input.

## First prototype

Ten rooms that teach one move, then combine it with a second.

**Done when:** A player retries the hardest room more than ten times without quitting and improves.

## Playtest

- Attempts per room: spikes show where difficulty jumps.
- Whether deaths happen at the same spot (a learnable problem) or everywhere (unclear rules).
- Players who stop: note the room and what they said.

## Art and audio

- Flat shapes with crisp edges; the drawing and the collision shape match.
- No particles or camera shake that hide the landing spot.
- A short, distinct death and respawn sound that never gets tiring.

## Accessibility

- Game speed, extra dashes, invincibility and skip options.
- Screen shake and flashes adjustable.
- Full remapping, including holding versus toggling grab.

## Cost and cut list

- Expensive: level design and testing, not art.
- Cut first: story scenes; keep rooms that teach well.

## Station skills

`cgs-systems:feel`, `cgs-systems:input`, `cgs-systems:2d`, `cgs-systems:saves`, `cgs-core:balance`
