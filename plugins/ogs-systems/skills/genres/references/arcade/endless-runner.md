# Endless runner

**Promise:** One more run: further, faster, without a mistake.  
**Study:** Temple Run, Subway Surfers  
**Common mixes:** arcade score chaser, collection, events  
**Engine fit:** Defold, Godot, Unity, Phaser or PixiJS

## Core loop

- Moment: react to the next obstacle: jump, slide, change lane.
- Session: run until a mistake, then restart at once.
- Long term: missions, unlockable characters and new environments.

## Build in this order

1. Player moves in fixed lanes or one jump button; the world comes toward them.
2. Level chunks spawned ahead and recycled behind, with difficulty tags.
3. Speed that rises with distance up to a cap.
4. Collectibles that pull the player into risky paths.
5. Score, best score and instant restart.
6. Missions that change how the player plays.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Time from death to running again | under 2 s | the core of one more run |
| Speed ramp | cap after 1 to 2 min | difficulty stays learnable |
| Obstacle warning | at least 0.8 s at top speed | reactions remain possible |
| Chunk length | 10 to 30 m | variety without repetition patterns |

## Design rules

- Every chunk is possible from any lane it can be entered from.
- New obstacle types appear alone first.
- Coins draw the safe line early and risky lines later.
- One thumb is enough on phones.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Impossible gaps | random chunk combinations | validate entry and exit states of chunks |
| Monotony after a minute | no events or environment change | themes and short bonus sections |
| Unfair deaths | obstacle hidden by camera or effects | camera angle that shows far ahead |
| Frame drops | constant creation and destruction | pool chunks and objects |

## Data model

- Segment pool: obstacle layout, difficulty rating, length.
- Run state: distance, speed, coins.
- Profile: best distance and unlocks.

## Technical notes

- Move the world or reset the origin to avoid floating point drift on long runs.
- Seeded chunk order makes bugs reproducible.
- Test on a low-end phone early.

## Tests to write first

- Every segment joins every other with a passable route.
- The same seed produces the same run.
- Speed stops rising at its cap.

## First prototype

Three lanes, five chunks, one button or swipe, distance score.

**Done when:** A tester restarts three times without prompting.

## Playtest

- Death causes per chunk.
- Run length distribution and restarts per session.
- Whether swipes are recognised on the first try.

## Art and audio

- Obstacles clearly stand out from decoration.
- Strong sense of speed with near-ground detail.
- Coin and near-miss sounds that rise in pitch.

## Accessibility

- Tap alternative to swipes.
- Reduced motion and flash settings.
- Colour and shape coding for obstacles.

## Cost and cut list

- Expensive: many environments and characters.
- Cut first: cosmetics; keep tight controls.

## Station skills

`ogs-systems:input`, `ogs-systems:feel`, `ogs-systems:patterns`, `ogs-systems:ui`, `ogs-core:perf`
