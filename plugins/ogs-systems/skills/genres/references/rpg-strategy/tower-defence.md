# Tower defence

**Promise:** My defence design holds against the wave.  
**Study:** Kingdom Rush, Bloons TD 6  
**Common mixes:** roguelite, strategy, co-op  
**Engine fit:** Godot, Defold, Phaser, PixiJS, Unity or Roblox

## Core loop

- Moment: place or upgrade a tower as enemies approach.
- Session: survive all waves of one map.
- Long term: new towers, enemy types and maps.

## Build in this order

1. Path or maze with placement spots.
2. Towers with targeting priorities (first, last, strong).
3. Enemy types: fast, armoured, flying, swarm.
4. Waves as data with preview of the next one.
5. Economy: earn from kills, sell and refund.
6. Speed-up button and pause.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| First map waves | 10 to 15 | a 10 to 15 minute win |
| Sell refund | 60 to 80 percent | experimentation |
| Between-wave time | skippable, about 10 s | planning |
| Tower types at start | 3 or 4 | meaningful choices |

## Design rules

- Each enemy type demands a different tower.
- The player sees range before placing.
- Interest comes from placement, not clicking.
- Losing shows which enemy got through.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| One tower solves everything | no counters | armour, flying and resistance types |
| Waiting | slow waves | speed up and early call bonus |
| Performance with many units | per-tower full searches | spatial hashing |
| Economy snowball | income grows too fast | income curve tuning |

## Data model

- Towers: cost, range, rate, damage type.
- Enemies: health, speed, armour.
- Waves and paths.

## Technical notes

- Data-driven waves and towers.
- Pool enemies and projectiles.
- Simulate waves headless to check winnability.

## Tests to write first

- A scripted build wins each map on every difficulty.
- Selling returns the stated share.
- Placement can never block the only path completely.

## First prototype

One path, two towers, two enemy types, five waves.

**Done when:** A player rebuilds a tower in a better place.

## Playtest

- Leaks per wave.
- Towers never built.
- Use of speed-up.

## Art and audio

- Path and placement spots obvious.
- Tower roles by silhouette.
- Wave warning sound.

## Accessibility

- Pause and place.
- Colour and icon for damage types.
- Range display toggle.

## Cost and cut list

- Moderate; a strong candidate for a first strategy game.
- Cut first: tower upgrade branches.

## Station skills

`ogs-systems:patterns`, `ogs-systems:navigation`, `ogs-systems:ui`, `ogs-core:balance`, `ogs-core:level`
