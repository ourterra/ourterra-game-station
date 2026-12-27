# Puzzle

**Promise:** I understood the rule and found the elegant solution myself.  
**Study:** Baba Is You, The Witness  
**Common mixes:** puzzle platformer, narrative, level editor  
**Engine fit:** Godot, Defold, Phaser, PixiJS or pygame

## Core loop

- Moment: try an idea, watch the result, revise.
- Session: solve several puzzles that build on one rule.
- Long term: rules combine; a late puzzle reframes what the player thought they knew.

## Build in this order

1. Puzzle state as pure data with a clear set of moves.
2. Undo (unlimited) and reset.
3. Win detection separated from animation.
4. Level format as text or data, plus a quick level editor.
5. Solver or move recorder to verify every level.
6. Level select that allows skipping ahead.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Puzzles per new rule | 4 to 8 | learn, apply, twist |
| First puzzle | solved within 30 s | confidence |
| Undo depth | unlimited | experiments are free |
| Skip allowance | 1 or 2 per group | nobody stays stuck |

## Design rules

- One new idea per group of levels.
- Remove every element that is not part of the idea.
- The rule is shown by play, not by text.
- Order levels by testing, not by your own feeling.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Players solve by accident | too many shortcuts | tighten the level so the idea is required |
| Difficulty wall | two ideas introduced together | split and add a teaching level |
| Unclear feedback | state not visible | show why a move failed |
| Designer blindness | untested order | watch new players silently |

## Data model

- Level: grid, objects, goal, known solution.
- Move history for undo.
- Progress per level.

## Technical notes

- Deterministic logic with unit tests for each rule.
- Automatic check that every level is solvable after code changes.
- Store moves to replay reported bugs.

## Tests to write first

- A solver or recorded solution completes every level.
- Undo returns the exact previous state.
- Restart equals a fresh load.

## First prototype

One rule, ten levels in a text file, undo and reset.

**Done when:** A new player solves level ten and explains the rule.

## Playtest

- Time and resets per level.
- Levels solved without understanding.
- Where players quit.

## Art and audio

- Calm, readable pieces with one look per function.
- Satisfying but quiet solve sound.
- No decoration that looks interactive.

## Accessibility

- No time limits.
- Symbols in addition to colour.
- Keyboard, touch and gamepad.

## Cost and cut list

- Cheap art, expensive level design and testing.
- Cut first: theme extras.

## Station skills

`ogs-systems:patterns`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-core:level`, `ogs-core:playtest`
