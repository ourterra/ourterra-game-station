# Puzzle, adventure and story genres

## Puzzle

- Loop: read the board, try a move, see the result, undo.
- Needs: board state as data, rules separate from drawing, undo, level format, level select.
- Traps: rules taught by text instead of levels, difficulty spikes, no undo.
- First prototype: the core rule on paper or a grid, ten hand-made levels.
- Art: every state visible at a glance; decoration never looks interactive.

## Puzzle platformer

- Loop: see the exit, work out the trick, execute it.
- Needs: forgiving controller, resettable rooms, one mechanic explored in depth.
- Traps: solutions that need precision more than thought, soft locks.
- First prototype: one mechanic in eight rooms.
- Art: interactive objects share one accent colour; cause and effect connected by visible lines or lights.

## Physics puzzle and sandbox

- Loop: build or aim, release, watch, adjust.
- Needs: stable fixed-step physics, undo and reset, goal detection.
- Traps: results that differ between runs, solutions by exploiting jitter.
- First prototype: one level with two objects and one goal.
- Art: materials read by look (wood, metal, rubber); trajectory hints where useful.

## Narrative and adventure

- Loop: explore, talk, choose, see consequences.
- Needs: dialogue data format, choice flags, inventory or journal, save anywhere.
- Traps: writing inside code, choices without consequences, walls of text.
- First prototype: one scene with one choice that matters.
- Art: light and framing lead the eye; a strong portrait expression set does more than many backgrounds.

## Point-and-click adventure

- Loop: look, collect, combine, open the next part.
- Needs: hotspots with hover or highlight, inventory combinations, dialogue, hint system.
- Traps: pixel hunting, combinations without logic.
- First prototype: one room with three items and one chain of two puzzles.
- Art: painted or vector backgrounds with clear value separation of hotspots; touch targets large enough on phones.

## Visual novel

- Loop: read, choose, see where it leads.
- Needs: dialogue tool (`cgs-systems:dialogue`), backgrounds and portraits, save slots, log, skip for seen text.
- Traps: branching that grows exponentially, choices that do not matter.
- First prototype: one scene, two characters, one choice with two outcomes.
- Art: consistent portrait style and light direction; text box readable over every background.

## Interactive fiction

- Loop: read, type or pick, the world responds.
- Needs: story script format, state tracking, readable typography, adjustable text size.
- Traps: parser that rejects natural words, dead ends without warning.
- First prototype: five locations and one puzzle in text.
- Art: typography is the art: line length, spacing, contrast and pacing of reveals.

## Exploration (walking simulator)

- Loop: walk, notice, piece the story together.
- Needs: strong level layout, environmental storytelling, audio layers, comfortable movement.
- Traps: empty distance, no sense of direction, motion sickness.
- First prototype: one small place that tells one event without text.
- Art: composition from the player's eye height; landmarks and light pull the player; mood over detail.

## Escape room

- Loop: search, find a clue, solve a lock, get out.
- Needs: inspect view, inventory, lock types, hint timer.
- Traps: solutions that need outside knowledge, objects that can be missed forever.
- First prototype: one room, three locks, one twist.
- Art: clue objects slightly cleaner or brighter than props; consistent symbols across puzzles.

## Detective and deduction

- Loop: gather evidence, question, connect facts, accuse.
- Needs: evidence database, statements that can be checked, a board to connect facts, wrong answers handled.
- Traps: guessing by trying every option, one clue that solves everything.
- First prototype: one case with four suspects and three contradictions.
- Art: documents and faces designed to be compared; highlights optional.

## Hidden object

- Loop: read the list, search the scene, find, move on.
- Needs: scenes with object placement data, zoom, hint with cooldown.
- Traps: objects too small on phones, identical-looking items.
- First prototype: one scene with fifteen objects and two layouts.
- Art: dense but organised scenes; consistent lighting so objects belong.

## Horror

- Loop: explore, hear the threat, hide or flee, learn a piece of the story.
- Needs: lighting and audio first, one pursuer or set of events, safe places, comfort options.
- Traps: scares that repeat, darkness that hides the goal, no motion comfort option.
- First prototype: one corridor where sound alone creates tension.
- Art: few light sources with intent; fog and silhouettes suggest more than they show; keep the goal readable.
