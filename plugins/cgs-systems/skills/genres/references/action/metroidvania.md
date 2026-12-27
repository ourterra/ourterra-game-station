# Metroidvania

**Promise:** The world was closed to me, and now I can open it.  
**Study:** Super Metroid, Hollow Knight  
**Common mixes:** action platformer, soulslike combat, exploration  
**Engine fit:** Godot, Unity, Defold or LÖVE

## Core loop

- Moment: move, fight and read the room for hidden openings.
- Session: explore a region, hit a gate, find something that changes where you can go.
- Long term: gain abilities, return to old areas, finish the map and the story.

## Build in this order

1. Platform controller with room to grow: abilities as separate states that can be switched on.
2. Rooms connected into one map with doors that load quickly.
3. Ability gates that are readable long before they can be opened.
4. Map screen that records visited rooms and marks of interest.
5. Save points and fast travel, unlocked through play.
6. Combat with a few enemy types per region.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Abilities | 5 to 8 | each changes movement or access in a clear way |
| Region size | 15 to 30 rooms | large enough to get lost, small enough to learn |
| Time between gates | 20 to 40 minutes | a steady feeling of progress |
| Save point spacing | 5 to 10 minutes of play | losing progress stays tolerable |

## Design rules

- Plan the gate graph on paper before building rooms.
- Every new ability opens something the player already saw.
- Abilities keep mattering after their gate: use them in combat and traversal.
- Each region has one landmark the player can navigate by.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Players do not know where to go | no hints and no map marks | visible gates, map markers, one optional hint |
| Tedious backtracking | no shortcuts | open loops and fast travel as the world grows |
| Sequence breaks crash the story | scripted events assume an order | test with abilities granted in odd orders |
| Rooms feel like corridors | no secrets | one optional reward per few rooms |

## Data model

- World graph: rooms, connections, gate requirements by ability.
- Save: abilities, collected items, opened shortcuts, visited rooms.

## Technical notes

- Store the world as data: rooms, links, gates and collected items by stable identifiers.
- Version the save file; new rooms must not break old saves.
- Add a debug teleport and ability toggles for testing.

## Tests to write first

- A graph search reaches every room and ability in a legal order.
- No ability order leaves the player in a room without an exit.
- Old saves load after adding rooms.

## First prototype

Five rooms, one gate and the one ability that opens it, with a return path.

**Done when:** A player notices the gate, finds the ability and goes back without being told.

## Playtest

- How long players wander after getting a new ability.
- Which gates they remember and which they forget.
- Whether the map screen answers their questions.

## Art and audio

- A distinct palette, music and landmark per region.
- Gates share a visual symbol per ability, so players remember them.
- Background detail stays quieter than platforms and enemies.

## Accessibility

- Map with custom markers and an optional objective hint.
- Difficulty or damage options that do not affect exploration.
- Readable gates by shape, not colour only.

## Cost and cut list

- Expensive: interconnected level design and testing every order.
- Cut first: side regions; keep the main gate chain tight.

## Station skills

`cgs-systems:2d`, `cgs-systems:saves`, `cgs-systems:ai`, `cgs-systems:feel`, `cgs-core:level`
