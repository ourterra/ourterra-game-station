# 3D platformer

**Promise:** I can see a place far away, plan a route and get there with style.  
**Study:** Super Mario 64, A Hat in Time  
**Common mixes:** collectathon, adventure, light combat  
**Engine fit:** Godot, Unity or Unreal; three.js for small web games

## Core loop

- Moment: judge distance, jump, correct mid-air, grab or land.
- Session: collect the goals of one area by several routes.
- Long term: new areas, new moves and hidden goals that reward exploration.

## Build in this order

1. Controller relative to the camera, with acceleration, air control, coyote time and jump buffer.
2. Camera that follows, avoids walls and can be rotated; automatic recentring that can be turned off.
3. Drop shadow or ground marker under the character, always visible.
4. Ledge grab or forgiveness at edges.
5. Collectibles that are visible from far away and make routes obvious.
6. One or two hazards and a safe respawn point.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Camera distance | 4 to 7 m | wide enough to judge gaps |
| Camera pitch | 15 to 30 degrees down | shows the landing area |
| Coyote time | 0.12 s | depth makes timing harder than in 2D |
| Air control | 50 to 80 percent of ground acceleration | lets players correct judgement errors |
| Ledge grab reach | 0.3 to 0.5 m | near misses become successes |

## Design rules

- Design areas as playgrounds with landmarks visible from everywhere.
- Surfaces that can be climbed, bounced on or grabbed share one visual language.
- Offer a safe route and a clever route to the same goal.
- Never require a jump that the camera cannot frame.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Players miss jumps they thought were easy | no depth cues | drop shadow, contrast between platforms and floor |
| Camera fights the player | automatic control overrides input | player input always wins, then ease back |
| Camera clips through walls | no collision on the camera boom | spring arm with collision and fade blocking geometry |
| Motion sickness | fast or forced camera motion | limit rotation speed and allow manual control |

## Data model

- Character state: ground normal, velocity, air time, ledge target.
- Level: platforms, collectibles, safe respawn volumes.

## Technical notes

- Use capsule collision with step and slope handling; test on stairs and seams early.
- Occlusion and level of detail matter in open areas; profile on the weakest target.
- Keep a debug overlay for speed, state and ground contact.

## Tests to write first

- Walking off any edge and pressing jump in time still jumps.
- The camera never ends inside geometry on the test route.
- Falling below the world respawns at the last safe point.

## First prototype

One floating island with three routes to one high point.

**Done when:** A player reaches the top, then tries another route on their own.

## Playtest

- Where players fall repeatedly and whether the camera showed the gap.
- Where they look for the next goal and how long they search.
- Whether anyone asks to turn the camera manually, and if it works.

## Art and audio

- Strong silhouettes against the sky; consistent materials for walkable and dangerous surfaces.
- Landmarks by shape and colour for orientation.
- Footstep and landing sounds that differ by surface.

## Accessibility

- Camera sensitivity, inversion and automatic recentre switch.
- Field of view slider and reduced camera motion.
- Outlines or high-contrast mode for platforms and collectibles.

## Cost and cut list

- Expensive: unique environment art and camera tuning per area.
- Cut first: the second half of the worlds; keep the first world polished.

## Station skills

`cgs-systems:feel`, `cgs-systems:input`, `cgs-systems:physics`, `cgs-systems:animation`, `cgs-graphics:lighting`
