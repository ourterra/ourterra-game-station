# Merge game

**Promise:** Combine small things into something wonderful.  
**Study:** 2048, Suika Game  
**Common mixes:** idle, decoration, physics puzzle  
**Engine fit:** Defold, Godot, Unity or PixiJS

## Core loop

- Moment: drag or drop two equal items to create the next one.
- Session: manage space and aim for a higher tier.
- Long term: collection book, orders, decoration.

## Build in this order

1. Item tiers as data with merge rules.
2. Board or container with limited space.
3. Spawner that creates low tiers.
4. Orders or goals that ask for specific items.
5. Collection screen showing what is still hidden.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Tiers | 8 to 12 per chain | long goals with visible steps |
| Free space target | 20 to 40 percent | decisions without deadlock |
| Order size | 1 to 3 items | short goals |
| Idle spawn rate | gentle | rewards returning without forcing it |

## Design rules

- Each merge is celebrated, bigger ones more.
- Space pressure creates decisions, not dead ends.
- Show the next tier as a silhouette.
- Physics versions must settle quickly.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Board locks with no way out | no discard | sell or undo |
| Grind wall | exponential costs without new content | new chains and orders |
| Physics jitter | unstable stacking | friction and sleeping bodies, fewer contacts |
| Accidental merges | small touch targets | drag threshold and highlight |

## Data model

- Item chains: level, sprite, merge result.
- Board: cells holding item ids.
- Orders: required items and rewards.

## Technical notes

- Save after every move; mobile apps are closed anytime.
- Offline time calculation must handle clock changes.
- For physics merges, cap bodies and use continuous collision only where needed.

## Tests to write first

- Merging two equal items gives exactly the next level.
- Top-level items cannot merge.
- A full board still offers a way forward.

## First prototype

A 5 by 7 board with two chains and one order.

**Done when:** A player keeps merging after the first order is done.

## Playtest

- How often the board fills.
- Tier where interest drops.
- Session length.

## Art and audio

- Each tier clearly bigger or richer.
- Soft pops and chimes with rising pitch.
- Readable numbers or icons.

## Accessibility

- Tap-to-select as an alternative to dragging.
- Tier numbers on items.
- Undo last move.

## Cost and cut list

- Expensive: many item illustrations.
- Cut first: chain count.

## Station skills

`cgs-systems:ui`, `cgs-systems:feel`, `cgs-systems:physics`, `cgs-systems:saves`, `cgs-assets:sources`
