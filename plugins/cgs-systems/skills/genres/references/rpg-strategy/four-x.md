# 4X

**Promise:** Build a civilisation and see my long plan pay off.  
**Study:** Civilization VI, Endless Legend  
**Common mixes:** tactics, grand strategy, narrative  
**Engine fit:** Godot, Unity or Bevy

## Core loop

- Moment: choose what a city or unit does.
- Session: advance many turns toward a goal.
- Long term: different factions, victory paths and maps.

## Build in this order

1. Hex map with procedural generation.
2. Cities with production and yields.
3. Tech or culture tree.
4. Units and simple combat.
5. AI opponents with priorities.
6. Turn queue that highlights decisions.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Turns for a short game | 150 to 300 | a full arc |
| Decisions per turn early | 2 to 5 | no waiting |
| AI turn time | under 2 s on target hardware | flow |

## Design rules

- Each turn has at least one interesting choice.
- Explain yields with tooltips.
- Several ways to win.
- Automate the tedious late game.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Late-game slog | micromanagement grows | automation and earlier victory |
| Opaque systems | hidden formulas | breakdown tooltips |
| Weak AI | scripted only | utility scoring and difficulty bonuses disclosed |
| Long turns | full recompute | incremental updates |

## Data model

- Tiles with terrain and yields.
- Cities, units and technologies.
- A turn state that saves completely.

## Technical notes

- Turn processing as pure functions over game state.
- Seeded map generation with validation of start fairness.
- Autosave each turn; keep several.

## Tests to write first

- Each yield equals the sum of its shown parts.
- Every technology is reachable.
- An all-computer game runs many turns without errors.

## First prototype

One small map, two cities, three units, five technologies.

**Done when:** A player plans several turns ahead.

## Playtest

- Turn duration and skipped decisions.
- Which techs are never chosen.
- Where players stop a game.

## Art and audio

- Clear tile types and yields.
- Faction identity by colour and banner.
- Ambient music that evolves with eras.

## Accessibility

- Tooltips on everything, text size.
- Colour and icon for ownership.
- Notifications list.

## Cost and cut list

- Very expensive: balance and AI.
- Cut first: diplomacy depth.

## Station skills

`cgs-systems:procgen`, `cgs-systems:ai`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-core:balance`
