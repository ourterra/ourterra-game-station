# Match-3 and casual puzzle

**Promise:** Satisfying clears and clever setups at my own pace.  
**Study:** Bejeweled, Candy Crush Saga  
**Common mixes:** puzzle, RPG battles, decoration meta  
**Engine fit:** Defold, Godot, Unity, Phaser or PixiJS

## Core loop

- Moment: swap two pieces to line up three or more.
- Session: complete a level goal within limited moves.
- Long term: hundreds of levels, boosters, a light meta story.

## Build in this order

1. Grid model separate from visuals: swap, match detection, removal, gravity, refill.
2. Special pieces from four or five matches and their combinations.
3. Level goals (collect, clear, reach) and a move limit.
4. Detect dead boards and reshuffle.
5. Hint after idle time.
6. Level editor or data files and a solver for balancing.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Board | 7 to 9 columns | fits a phone |
| Piece colours | 5 or 6 | difficulty lever |
| Hint delay | 4 to 6 s | helps without nagging |
| Cascade speed | fast enough to not wait, slow enough to read | satisfying chains |

## Design rules

- Game logic is pure data and unit tested; animation only shows it.
- Input during cascades is queued or clearly locked.
- Each level teaches or tests one blocker.
- Losing should feel close.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Wrong clears after fast swaps | logic updates during animation | resolve the model first, then animate |
| Unwinnable levels | random refill | solver simulation and win-rate tuning |
| Boring mid game | same goals | new blockers in small steps |
| Predatory monetisation | paywalled difficulty | fair difficulty; check the legal rules on children and loot boxes |

## Data model

- Board: grid of tile types and special states.
- Level: move limit, goals, blockers, allowed colours.
- A seeded random stream for refills.

## Technical notes

- Seeded random for reproducible levels and bug reports.
- Simulate thousands of plays to tune difficulty.
- Animations driven by a queue of events from the model.

## Tests to write first

- A new board has no ready matches and at least one legal move.
- A board without legal moves reshuffles.
- Cascades always end, and goals count every cleared tile once.

## First prototype

One 8 by 8 board, five colours, move limit and a score goal.

**Done when:** A player plans a move to create a special piece.

## Playtest

- Win rate and moves left per level.
- Hint use.
- Where players quit.

## Art and audio

- Pieces differ by shape and colour.
- Escalating sounds for cascades.
- Calm background behind a clear grid.

## Accessibility

- Shape symbols for colour-blind players.
- No time pressure mode.
- Large touch targets.

## Cost and cut list

- Expensive: level production and balancing.
- Cut first: meta story; keep level quality.

## Station skills

`cgs-systems:patterns`, `cgs-systems:ui`, `cgs-systems:audio`, `cgs-systems:saves`, `cgs-core:balance`
