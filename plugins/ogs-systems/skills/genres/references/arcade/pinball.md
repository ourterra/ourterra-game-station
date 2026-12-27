# Pinball and physics arcade

**Promise:** A lively ball, a skill shot and a little luck.  
**Study:** Pinball FX, Peggle  
**Common mixes:** roguelite, puzzle, score chaser  
**Engine fit:** Godot, Unity or the web with a physics library

## Core loop

- Moment: time a flipper or launch angle and watch the chain reaction.
- Session: a few balls or turns for a score.
- Long term: new tables, missions and unlockable modifiers.

## Build in this order

1. Stable physics for a small fast ball with continuous collision detection.
2. Flippers or launcher with precise input.
3. Bumpers, targets, ramps and lights that react.
4. Mission logic and multipliers.
5. Ball save and tilt-like limits.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Physics step | 120 to 240 Hz | no tunnelling at high speed |
| Flipper response | under 1 frame after input | control feels honest |
| Ball save | first 10 to 15 s | early mistakes forgiven |
| Restitution per surface | tuned per material | lively but predictable |

## Design rules

- The player can aim with practice.
- Every hit gives light, sound and points.
- Missions guide the eye to targets.
- Luck spices, skill decides.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Ball passes through walls | discrete collision | continuous collision and smaller step |
| Ball stuck | flat corners | slopes and a gentle nudge |
| Unreadable table | too many lights | highlight only active targets |
| Frame-rate dependent physics | variable step | fixed physics step |

## Data model

- Table: walls, bumpers, ramps, targets and their states.
- Rules: missions, multipliers, ball save.
- Ball and score state.

## Technical notes

- Fixed step independent of rendering.
- Tune materials in data.
- Record inputs to reproduce odd bounces.

## Tests to write first

- The ball never passes through a flipper at top speed.
- Every mission can be completed and reset.
- A drain removes exactly one ball.

## First prototype

One table with two flippers, three bumpers and a target bank.

**Done when:** A player learns to hit the target bank on purpose.

## Playtest

- Ball drain positions.
- Shots that never work.
- Session length.

## Art and audio

- Clear separation between ball and table art.
- Light choreography that signals missions.
- Mechanical, punchy sounds.

## Accessibility

- Larger flipper option and ball save toggle.
- Reduced flashing lights.
- Remappable flipper keys.

## Cost and cut list

- Expensive: table art and tuning.
- Cut first: table count.

## Station skills

`ogs-systems:physics`, `ogs-systems:feel`, `ogs-systems:audio`, `ogs-systems:ui`, `ogs-graphics:lighting`
