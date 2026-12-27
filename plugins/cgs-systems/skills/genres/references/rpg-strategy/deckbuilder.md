# Deckbuilder

**Promise:** My deck becomes an engine that does amazing things.  
**Study:** Slay the Spire, Monster Train  
**Common mixes:** roguelite, tactics, narrative  
**Engine fit:** Godot, Unity or a web engine

## Core loop

- Moment: spend energy on cards in the right order.
- Session: a run through a map of fights, shops and events.
- Long term: new characters, cards and difficulty levels.

## Build in this order

1. Card effects as composable data.
2. Draw, discard and exhaust piles.
3. Enemy intent display.
4. Map with branching paths.
5. Rewards: add, remove and upgrade cards; relics.
6. Run save and seed.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Energy per turn | 3 | constraint that creates choices |
| Cards drawn per turn | 5 | options without overload |
| Card reward choice | 3 | pick or skip |
| Run length | 30 to 60 min | complete arc |

## Design rules

- Removing cards is as important as adding.
- Enemy intent makes defence a decision.
- Every card has at least one deck that wants it.
- Synergies beat raw numbers.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Infinite loops | unchecked combos | loop detection or limits |
| Unreadable card text | long effects | keywords with tooltips |
| Runs feel same | small pool | more events and relics that change rules |
| Balance guesses | no data | log card picks and wins |

## Data model

- Card: cost, type, effects, upgrade.
- Run: deck, relics, map, seed.
- Enemy intent patterns.

## Technical notes

- Effect queue resolves in a defined order.
- Seeded randomness per run.
- Simulate fights to catch broken cards.

## Tests to write first

- Each card effect also works across a reshuffle.
- The same seed gives the same map and rewards.
- No combination can loop for ever.

## First prototype

One character, 20 cards, three enemies and a mini map.

**Done when:** A player builds around a synergy and wants another run.

## Playtest

- Pick and win rate per card.
- Run death points.
- Turns per fight.

## Art and audio

- Consistent card frames; type by shape.
- Crisp card sounds.
- Enemy intent icons readable at a glance.

## Accessibility

- Text size, keyword tooltips.
- Colour-independent card types.
- Speed setting.

## Cost and cut list

- Moderate: card art and balance.
- Cut first: characters; one deep character first.

## Station skills

`cgs-systems:patterns`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-systems:procgen`, `cgs-core:balance`
