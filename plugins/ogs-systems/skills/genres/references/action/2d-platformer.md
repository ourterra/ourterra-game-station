# 2D platformer

**Promise:** Moving through the level feels precise, readable and joyful.  
**Study:** Super Mario Bros., Rayman Legends  
**Common mixes:** metroidvania (ability gates), puzzle platformer, precision platformer  
**Engine fit:** Godot, Defold, Phaser, LÖVE or Ebitengine; Roblox for obstacle courses

## Core loop

- Moment: read the gap or enemy, jump, steer in the air, land.
- Session: clear a stage built around one or two ideas and reach the exit.
- Long term: new worlds add mechanics and then combine them; optional collectibles reward mastery.

## Build in this order

1. Character controller with its own gravity and velocity (kinematic, not a physics body): acceleration, deceleration, air control, terminal fall speed.
2. Jump: variable height (releasing cuts upward speed), coyote time, jump buffer, corner correction when the head clips a ledge.
3. Tile or polygon collision that never snags on seams, plus one-way platforms.
4. Camera with a dead zone, look-ahead in the running direction and calm vertical follow while airborne.
5. Hazards, checkpoints and respawn in under one second.
6. One enemy with a predictable pattern and one collectible.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Coyote time | 0.1 s | a jump just after leaving a ledge still works |
| Jump buffer | 0.12 s | a jump pressed just before landing still works |
| Jump height | 3 to 4 tiles | one number that all level geometry follows |
| Time to apex | 0.35 to 0.45 s | shorter feels snappy, longer feels floaty |
| Fall gravity | 1.5 to 2 times rise gravity | removes the floating descent |
| Camera look-ahead | 2 to 3 tiles | shows where the player is heading |

## Design rules

- Teach a mechanic somewhere safe, test it with risk, then combine it with an older one.
- Fix the jump arc before building levels, and keep a test level that shows the longest jump.
- Anything that hurts uses the danger colour or a sharp shape; decoration never does.
- Put the reward where the player can see it before they can reach it.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| The jump feels floaty | weak fall gravity or slow acceleration | raise fall gravity and cut upward speed on release |
| I was sure I landed | collision shape and drawing disagree | draw hitboxes in a debug view and align them |
| Blind drops | camera follows too tightly | look down on hold, or frame the drop zone |
| Levels feel the same | no new element per level | give each level one new element and one twist |

## Data model

- Player state: position, velocity, grounded, coyote and buffer timers.
- Level: tile layers, hazard and checkpoint positions, exit.
- Tuning: speeds, gravity and jump values in one file.

## Technical notes

- Run movement in a fixed time step so jump height does not depend on the frame rate.
- Keep tuning values in a data file and reload it without restarting.
- Record inputs and positions to replay a bug exactly.

## Tests to write first

- Jump pressed within coyote time after leaving a ledge still jumps.
- Holding jump reaches the designed height; releasing early is lower.
- Every checkpoint respawns on solid ground.

## First prototype

One grey level with the full controller and one hazard. No art, no enemies.

**Done when:** A new player keeps jumping around without being asked and can say why each death happened.

## Playtest

- Where deaths cluster, and whether the player blames themself or the game.
- Jumps that miss by a few pixels: forgiveness values are too small.
- Sections the player avoids or rushes through.

## Art and audio

- Background lower in contrast and saturation than the play layer; parallax layers move slower the further back they are.
- Squash, stretch and dust on jump and land; separate sounds for jump, land, collect and hurt.
- A readable silhouette matters more than detail at the size the player sees it.

## Accessibility

- Rebindable controls and analog dead zone settings.
- Assist options: slower game speed, extra air jump or invincibility, without punishing their use.
- No hazard signalled by colour alone.

## Cost and cut list

- Expensive: hand-animated characters and a unique background set per world.
- Cut first: boss fights and extra worlds; never cut controller polish.

## Station skills

`ogs-systems:2d`, `ogs-systems:feel`, `ogs-systems:input`, `ogs-core:level`
