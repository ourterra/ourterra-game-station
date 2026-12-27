# Arena shooter

**Promise:** Skill, map knowledge and movement decide every duel.  
**Study:** Quake III Arena, Unreal Tournament  
**Common mixes:** team modes, capture the flag, bots  
**Engine fit:** Unreal, Unity or Godot

## Core loop

- Moment: move fast, track targets, control pickups.
- Session: short matches on a few well-known maps.
- Long term: learn routes, timing and weapons; ranked play.

## Build in this order

1. Movement with air control, jumps and optional advanced techniques (strafe jumping).
2. Weapon set with clear strengths: rocket, rail, automatic, close range.
3. Timed item spawns: armour, health, power-ups.
4. One symmetrical and one asymmetrical map with many routes.
5. Scoreboard, respawn rules and bots for practice.
6. Server-authoritative netcode from the start.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Respawn time | 2 to 3 s | quick return to action |
| Armour and power-up timers | 25 to 30 s | learnable control rhythm |
| Match length | 5 to 10 min | rematches feel cheap |
| Tick rate | 60 Hz | responsive hits for a fast game |

## Design rules

- Every weapon has a counter and a preferred distance.
- Maps reward movement knowledge with shortcuts.
- Sound tells players where pickups and opponents are.
- Spawn points never favour one player.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Dead game at launch | too few players | bots, small modes and community tools |
| Feels laggy | no prediction or lag compensation | client prediction and server rewind |
| One weapon dominates | no trade-off | adjust damage, speed or ammo |
| Newcomers quit | veterans crush them | bots, skill matching, tutorial maps |

## Data model

- Player: health, armour, ammo, position history for rewind.
- Map: spawn points, pickup timers.
- Match: score, time, rules.

## Technical notes

- Predict own movement, interpolate others, rewind for hit checks.
- Validate everything on the server; never trust client hits blindly.
- Record demos for debugging and highlights.

## Tests to write first

- A rewound hit check uses the target's past position.
- Pickups respawn on their exact timer.
- Spawns never place a player next to an opponent.

## First prototype

One map, two weapons, two players over the network.

**Done when:** Two players fight several matches and argue about tactics.

## Playtest

- Heatmaps of kills and pickups to find dead areas.
- Weapon usage and win rate.
- Latency complaints.

## Art and audio

- Player models readable against every map surface.
- Clear pickup visuals and distinct sounds.
- Minimal effects that do not block vision.

## Accessibility

- Enemy highlight colour choice and field of view.
- Full remapping and sensitivity.
- Sound visualisation for directional cues.

## Cost and cut list

- Expensive: netcode and balance.
- Cut first: map count and cosmetics.

## Station skills

`cgs-systems:multiplayer`, `cgs-systems:input`, `cgs-systems:physics`, `cgs-systems:audio`, `cgs-core:balance`
