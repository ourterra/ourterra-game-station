# Fighting game

**Promise:** I outthink one opponent in a duel where every frame counts.  
**Study:** Street Fighter, Tekken  
**Common mixes:** party modes, training tools, story mode  
**Engine fit:** Unity, Godot or a custom loop in Ebitengine or Bevy

## Core loop

- Moment: space, poke, block, punish a mistake, confirm into a combo.
- Session: best-of-three rounds against a friend or an opponent online.
- Long term: learn characters and matchups; ranked play and replays.

## Build in this order

1. Fixed 60 Hz game logic with frame data: startup, active, recovery, hit and block stun.
2. Hitboxes, hurtboxes and pushboxes authored per frame.
3. High, low, throw and block, so every defence has a counter.
4. Input buffer and motion recognition.
5. Training mode with frame display and dummy settings.
6. Local versus before anything online.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Input buffer | 3 to 8 frames | reliable specials without sloppiness |
| Fastest attack | 4 to 6 frames | defence can react to everything slower |
| Throw escape window | 7 to 10 frames | throws are strong but not free |
| Round time | 60 to 99 s | forces action |

## Design rules

- Every strong option has a punishable recovery or a clear counter.
- Damage scales down in long combos.
- Start with two characters that play differently and balance them well.
- Show players why they lost: replays and training tools.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Online feels unfair | delay-based netcode | rollback netcode with deterministic logic |
| Unbeatable move | missing recovery or too much reward | frame data review and replays |
| New players leave | inputs too strict | simplified input option and short tutorials |
| Desyncs online | non-deterministic math or random calls | deterministic simulation and state checksums |

## Data model

- Character: moves with frame data and boxes per frame.
- Match state: positions, velocities, health, frame counter, inputs, in one copyable struct.

## Technical notes

- Game state must be copyable and restorable within a frame for rollback.
- Keep logic free of rendering and engine physics.
- Log inputs per frame for replays and bug reports.

## Tests to write first

- Saving, simulating and restoring state reproduces the same frames.
- Block stun and hit stun match the frame data.
- Recorded inputs replay to the same result.

## First prototype

Two characters with the same five moves, block, throw and health.

**Done when:** Two players keep playing and start baiting each other.

## Playtest

- Moves that win too often.
- Whether new players can perform the specials.
- Frustration points after losing.

## Art and audio

- Readable poses at distance; hit and block effects are different.
- Clear audio cues for hit, block and counter.
- Stage backgrounds calmer than fighters.

## Accessibility

- Simplified special inputs and full remapping.
- Sound cues for spacing and state, which also help blind players.
- Color options for characters so both stay distinct.

## Cost and cut list

- Expensive: animation and balance for every character.
- Cut first: roster size; two excellent characters beat eight weak ones.

## Station skills

`ogs-systems:input`, `ogs-systems:animation`, `ogs-systems:multiplayer`, `ogs-systems:patterns`, `ogs-core:balance`
