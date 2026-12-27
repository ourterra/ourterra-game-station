# Escape room

**Promise:** Find, connect and solve before time runs out.  
**Study:** The Room, Escape Simulator  
**Common mixes:** co-op, horror, education  
**Engine fit:** Godot, Unity or a web engine

## Core loop

- Moment: search, manipulate, try a code or combination.
- Session: escape one themed room.
- Long term: more rooms, community content, speed times.

## Build in this order

1. Inspect and manipulate objects (rotate, open, combine).
2. Locks with codes, keys and mechanisms.
3. Clue chain as data with a dependency graph.
4. Hint system and optional timer.
5. Co-op with shared state if multiplayer.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Room length | 15 to 45 min | one focused session |
| Parallel clue chains | 2 to 4 | groups can split up |
| Hint cooldown | 2 to 3 min | help without spoiling |

## Design rules

- Every clue is used once and leads somewhere.
- Red herrings are few and clearly dismissable.
- Codes are discoverable from the room, never guessed.
- Teachers can change codes and content.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Players stuck silently | no hint escalation | tiered hints |
| Guessing codes | short codes without cost | lock delay or longer codes |
| Fiddly interaction | precise 3D manipulation | snapping and zoom views |
| Desync in co-op | client state | authoritative state |

## Data model

- Puzzle graph: inputs, outputs, locks.
- Inventory and hint progress.
- Timer and results.

## Technical notes

- Validate that the clue graph is solvable.
- Save mid-room progress.
- Keep content editable for classroom use.

## Tests to write first

- The puzzle graph has no circular dependency.
- Every code or key is obtainable before its lock.
- Hints advance in order and do not start with the solution.

## First prototype

One room, three locks, five clues and a hint button.

**Done when:** Two players solve it talking to each other.

## Playtest

- Time to first solved lock.
- Clues ignored.
- Hint requests.

## Art and audio

- Interactable objects visually distinct.
- Satisfying mechanical sounds.
- Theme consistency.

## Accessibility

- Timer optional.
- Text versions of audio and visual clues.
- Colour-independent codes.

## Cost and cut list

- Expensive: unique props and interactions.
- Cut first: number of rooms.

## Station skills

`ogs-systems:ui`, `ogs-systems:patterns`, `ogs-systems:multiplayer`, `ogs-systems:saves`, `ogs-core:design`
