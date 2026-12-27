# Turn-based tactics

**Promise:** A perfect move turns a losing position around.  
**Study:** Into the Breach, XCOM 2  
**Common mixes:** RPG, roguelite, puzzle  
**Engine fit:** Godot, Unity or a web engine

## Core loop

- Moment: move a unit, choose an action, see consequences.
- Session: win one battle of a few turns.
- Long term: recruit, upgrade and face new enemy types.

## Build in this order

1. Grid (square or hex) with movement and line of sight.
2. Actions with preview of damage and effects.
3. Enemy intent shown before the player acts, or clear rules.
4. Undo of movement before acting.
5. Cover or terrain effects.
6. Battle objectives beyond eliminate all.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Units per side | 3 to 6 versus 4 to 12 | quick turns |
| Battle length | 10 to 30 min | one sitting |
| Map size | 8x8 to 20x20 | decisions, not walking |

## Design rules

- The player sees enough to plan.
- Randomness, if any, is shown honestly.
- Objectives force movement.
- Each enemy type changes priorities.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Turtling | no time pressure | objectives and reinforcements |
| Feels unfair | hidden rules or misses at high chance | show numbers, avoid streaky results |
| Slow enemy turns | long animations | speed option |
| Unit loss spirals | permanent death only | recovery or recruits |

## Data model

- Grid: terrain, cover, height.
- Units: movement, actions, health.
- Action log for undo and replay.

## Technical notes

- Pathfinding with movement costs; breadth-first for reachable tiles.
- Separate simulation from presentation for previews and AI search.
- AI scores moves; limit thinking time.

## Tests to write first

- Reachable tiles match movement costs.
- The preview equals the applied result.
- Undo restores positions and resources exactly.

## First prototype

One 8 by 8 map, three units per side, two abilities and damage preview.

**Done when:** A player uses terrain on purpose.

## Playtest

- Turns per battle.
- Actions never used.
- Restarts after mistakes.

## Art and audio

- Distinct unit silhouettes and team colours.
- Highlight reachable and threatened tiles.
- Clear hit and miss feedback.

## Accessibility

- Colour and pattern for tile highlights.
- Undo and restart turn options.
- Adjustable animation speed.

## Cost and cut list

- Moderate: good for small teams.
- Cut first: campaign length.

## Station skills

`ogs-systems:ai`, `ogs-systems:navigation`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-core:balance`
