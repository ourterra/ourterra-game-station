# Puzzle platformer

**Promise:** My body is a tool: I solve spaces by moving through them.  
**Study:** Braid, Limbo  
**Common mixes:** narrative, time mechanics, co-op  
**Engine fit:** Godot, Defold, LÖVE or Unity

## Core loop

- Moment: observe the room, try a movement or object interaction.
- Session: solve a sequence of rooms around a gimmick.
- Long term: the gimmick deepens, then combines with a second one.

## Build in this order

1. Forgiving platform controller: the challenge is thinking, not precision.
2. Interactable objects with consistent rules (push, carry, switch).
3. Room reset that keeps the player near the start.
4. One central mechanic (time, gravity, clones, light).
5. Checkpoints after each solved room.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Jump forgiveness | generous coyote time and buffer | fails come from ideas, not timing |
| Room size | one screen or clear camera frame | the whole puzzle is visible |
| Reset time | under 1 s | retrying ideas is cheap |

## Design rules

- Show the goal before the path.
- A mechanic behaves the same everywhere.
- Avoid solutions that need pixel-exact execution.
- Soft locks must be impossible or instantly resettable.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Physics objects get stuck | unconstrained bodies | snap points or reset |
| Solution found but execution fails | tight timing | widen windows |
| Players miss the mechanic | taught with text only | a safe demonstration room |
| Soft lock | irreversible action | room reset button |

## Data model

- Level: tiles, interactive objects, switches, exit.
- Initial object states for reset.

## Technical notes

- For rewind or clones, record state per fixed step.
- Deterministic simulation keeps replays stable.
- Test sequences out of order.

## Tests to write first

- Each level has a recorded solution that still completes it.
- Reset restores every object.
- No state leaves the player stuck without access to reset.

## First prototype

Five rooms for one mechanic with room reset.

**Done when:** A player finds a solution and says it aloud before doing it.

## Playtest

- Attempts per room and ideas tried.
- Whether failures are about thinking or controls.
- Soft lock reports.

## Art and audio

- Interactive objects share one visual style.
- Background tells the story quietly.
- Sounds confirm each state change.

## Accessibility

- Skip room option.
- Slow motion for timed parts.
- No essential information by sound only.

## Cost and cut list

- Expensive: level design.
- Cut first: second mechanic.

## Station skills

`cgs-systems:2d`, `cgs-systems:physics`, `cgs-systems:feel`, `cgs-systems:saves`, `cgs-core:level`
