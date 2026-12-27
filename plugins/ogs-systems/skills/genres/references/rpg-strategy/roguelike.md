# Roguelike and roguelite

**Promise:** Every run is new, and I get better at it.  
**Study:** Spelunky, The Binding of Isaac  
**Common mixes:** action, deckbuilder, tactics  
**Engine fit:** Godot, Unity, Bevy, LÖVE or pygame

## Core loop

- Moment: fight or solve the room, choose a reward.
- Session: one run ending in victory or death.
- Long term: knowledge, unlocks and harder modes.

## Build in this order

1. Run structure: start, floors, boss, results.
2. Procedural levels with hand-made room pieces.
3. Items that combine and change rules.
4. Permanent unlocks (roguelite) or pure knowledge.
5. Seed display and replay of seeds.
6. Run history.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Run length | 20 to 45 min | one more attempt |
| Items per run | 10 to 25 | builds emerge |
| Floors | 3 to 6 | escalation |

## Design rules

- Rooms are fair regardless of the seed.
- Death feels like learning.
- Items interact, not only stack.
- Difficulty comes from knowledge and choice.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Impossible seeds | unchecked generation | validator for path and resources |
| Repetitive runs | small content pool | rules-changing items and events |
| Meta grind required | power from unlocks only | unlocks widen options |
| Save scumming or lost runs | save timing | save on exit, delete on load |

## Data model

- Run: seed, floor, inventory, health.
- Room pieces with door positions and tags.
- Item effects as data.

## Technical notes

- Separate random streams for map, loot and combat.
- Validate levels automatically with many seeds.
- Log seeds with bug reports.

## Tests to write first

- Thousands of seeds produce connected levels with an exit.
- The same seed reproduces the run.
- No item combination crashes the game.

## First prototype

Three floors of hand-made rooms shuffled, ten items, one boss.

**Done when:** A player explains a build they want to try next.

## Playtest

- Floor of death distribution.
- Items that define or are ignored.
- Seeds reported as unfair.

## Art and audio

- Modular tiles that combine well.
- Item effects clearly visible.
- Music that rises per floor.

## Accessibility

- Assist options that do not erase the run structure.
- Seed sharing for teaching.
- Pause anytime.

## Cost and cut list

- Efficient content reuse; balance is the cost.
- Cut first: floors and characters.

## Station skills

`ogs-systems:procgen`, `ogs-systems:patterns`, `ogs-systems:saves`, `ogs-systems:ai`, `ogs-core:balance`
