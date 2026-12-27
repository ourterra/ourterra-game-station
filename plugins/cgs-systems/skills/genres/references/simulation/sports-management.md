# Sports management

**Promise:** My scouting and tactics win the season.  
**Study:** Football Manager, Motorsport Manager  
**Common mixes:** tycoon, RPG, narrative  
**Engine fit:** a web engine, Godot or Unity

## Core loop

- Moment: choose lineup, train, negotiate.
- Session: a few matches and decisions.
- Long term: seasons, youth development, rivalries.

## Build in this order

1. Players with attributes, age and form.
2. Match simulation with readable highlights.
3. Calendar and league tables.
4. Transfers and finances.
5. Inbox of decisions.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Attributes | 5 to 10 | understandable |
| Season length | a few hours | complete arc |
| Match presentation | 1 to 3 min | skippable |

## Design rules

- Results follow decisions with some luck.
- Explain why a match was lost.
- Fictional players and teams by default.
- Menus are the game: make them fast.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Random feeling | hidden match logic | match report with causes |
| Spreadsheet overload | too many stats | filters and summaries |
| Money spirals | unbalanced income | economy simulation |
| Licensing risk | real names and data | fiction or licence |

## Data model

- Players, teams, fixtures, contracts, finances.
- Match event log.
- A versioned save.

## Technical notes

- Simulate many seasons automatically to balance.
- Database-like data model with versioned saves.
- Keep UI virtualised for long lists.

## Tests to write first

- League tables equal the match results.
- Many simulated seasons keep ratings and money in range.
- Every club can always field a team.

## First prototype

One small league, lineup choice and simulated matches.

**Done when:** A player changes tactics after a loss.

## Playtest

- Screens used.
- Skipped highlights.
- Seasons completed.

## Art and audio

- Clean tables and player cards.
- Team identities.
- Stadium ambience.

## Accessibility

- Text size and keyboard navigation.
- Screen reader friendly tables.
- Colour-independent form indicators.

## Cost and cut list

- Cheap art, deep simulation.
- Cut first: finances depth.

## Station skills

`cgs-systems:ui`, `cgs-systems:patterns`, `cgs-systems:saves`, `cgs-core:balance`, `cgs-core:ux`
