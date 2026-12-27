# Point-and-click adventure

**Promise:** Explore strange places and solve them with wit.  
**Study:** The Secret of Monkey Island, Machinarium  
**Common mixes:** detective, escape room, narrative  
**Engine fit:** Godot, Unity or a web engine

## Core loop

- Moment: examine, pick up, combine and use items.
- Session: clear a chain of obstacles in a few locations.
- Long term: new chapters, returning characters and callbacks.

## Build in this order

1. Rooms with hotspots and walkable areas.
2. Inventory with combine and use.
3. Verbs simplified to look and interact.
4. Hotspot highlight option.
5. Puzzle dependency chart kept up to date.
6. Hint system that gives steps gradually.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Active goals | 2 to 3 | parallel paths avoid getting stuck |
| Inventory size | under 10 items | combinations stay manageable |
| Walk speed | fast, with double-click skip | no waiting |

## Design rules

- Every puzzle has a logic the player can reconstruct.
- Failed combinations get a helpful reaction.
- No pixel hunting: hotspots are findable.
- No unwinnable states.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Stuck players | single linear chain | parallel puzzle branches and hints |
| Random trial of every item | no logic cues | hints in dialogue and item text |
| Pixel hunting | tiny hotspots | highlight key and larger areas |
| Softlock | consumed item | items return or stay until used |

## Data model

- Rooms, hotspots and inventory items.
- Interaction table: item or verb on target, conditions, result.

## Technical notes

- Model puzzle dependencies as data and check reachability automatically.
- Save inventory and room states with identifiers.
- Test every item on every hotspot for a sensible response.

## Tests to write first

- A scripted walkthrough finishes the game.
- No required item can be lost.
- Every item on every hotspot gives at least a default response.

## First prototype

One room, five hotspots, three items, one two-step puzzle.

**Done when:** A tester solves it and laughs at one wrong-item reply.

## Playtest

- Where players get stuck over five minutes.
- Item combinations tried.
- Hint usage.

## Art and audio

- Painted backgrounds with clear focal points.
- Interactive objects slightly more saturated.
- Character voices or distinct text colours.

## Accessibility

- Hotspot reveal key.
- Text size and narration of descriptions.
- Speed up walking.

## Cost and cut list

- Expensive: background art and animation.
- Cut first: chapters; keep puzzle chains polished.

## Station skills

`cgs-systems:dialogue`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-core:narrative`
