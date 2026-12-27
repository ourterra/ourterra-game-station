# Real-time strategy

**Promise:** Command an army and outmanoeuvre the enemy live.  
**Study:** StarCraft II, Age of Empires II  
**Common mixes:** tower defence, colony simulation, co-op  
**Engine fit:** Unity or Unreal; Godot or Bevy with your own unit manager

## Core loop

- Moment: gather, build, scout, micro a fight.
- Session: a match from small base to final battle.
- Long term: learn factions, maps and strategies.

## Build in this order

1. Unit selection, move, attack and group commands.
2. Pathfinding with avoidance for many units.
3. Economy with one or two resources.
4. Buildings that produce units.
5. Fog of war.
6. Computer opponent with simple strategies.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Unit count | start with 100 total | performance and clarity |
| Simulation tick | 10 to 20 Hz | cheap and deterministic |
| Match length | 15 to 30 min | clear arc |
| Factions | 1 first | balance costs grow fast |

## Design rules

- Commands respond instantly, even before units move.
- Counters exist for every unit.
- Scouting is rewarded.
- Selection and feedback are unambiguous.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Units jam in chokes | no avoidance or formation | flow fields and group movement |
| Lag in multiplayer | state syncing everything | lockstep or command-based sync |
| Desync | floats or unordered iteration | deterministic math and order |
| AI trivial or cheating | no scouting logic | build orders and difficulty levers |

## Data model

- Units in compact arrays: position, order, target, health.
- Economy and production queues.
- Command log with tick numbers.

## Technical notes

- Data-oriented unit updates; avoid one heavy node per unit.
- Flow fields for large groups.
- Deterministic simulation enables replays.

## Tests to write first

- Replaying the command log gives the same final state.
- Units reach targets around obstacles.
- Each production cost is paid exactly once.

## First prototype

One resource, one worker, two combat units, one enemy wave.

**Done when:** A player splits forces on purpose.

## Playtest

- Idle workers and forgotten buildings.
- Pathfinding complaints.
- Frame time at max units.

## Art and audio

- Readable units from top view with team colours.
- Short unit acknowledgement sounds with limits.
- Minimap clarity.

## Accessibility

- Full remapping and control groups.
- Pause and slow speed in single player.
- Colour-blind team colours.

## Cost and cut list

- Very expensive: AI, pathfinding and balance.
- Cut first: multiplayer and second faction.

## Station skills

`cgs-systems:navigation`, `cgs-systems:ai`, `cgs-systems:multiplayer`, `cgs-systems:patterns`, `cgs-systems:ui`
