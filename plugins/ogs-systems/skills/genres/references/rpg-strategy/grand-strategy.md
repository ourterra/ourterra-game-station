# Grand strategy

**Promise:** Shape history through politics, economy and war.  
**Study:** Crusader Kings III, Europa Universalis IV  
**Common mixes:** 4X, management, narrative events  
**Engine fit:** Godot, Unity or Bevy

## Core loop

- Moment: react to an event, adjust policy, move armies.
- Session: play through a period with pause and speed control.
- Long term: emergent stories across generations.

## Build in this order

1. Map of provinces with data.
2. Time with pause and speeds.
3. One core system (diplomacy, dynasty or economy) done well.
4. Event system with choices.
5. AI states with goals.
6. Readable ledger screens.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Speed levels | 3 to 5 | player controls pace |
| Events per year of game time | a few | story without spam |
| Starting country options | 3 first | focused balance |

## Design rules

- One deep system beats five shallow ones.
- Every number can be inspected.
- Alerts guide new players.
- Failure creates new stories.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Overwhelming start | everything visible | guided first hour and advisors |
| Performance late | all entities updated daily | stagger updates |
| Snowballing | no counterweights | coalitions and upkeep |
| Historical sensitivity | real peoples and conflicts | careful research and tone |

## Data model

- Provinces, states and characters as records.
- Modifiers with source and duration.
- Events with conditions, options and effects.

## Technical notes

- Event scripting as data with conditions and effects.
- Update different systems on different schedules.
- Save format must survive large histories.

## Tests to write first

- Every breakdown sums to the shown total.
- No event refers to a missing target.
- A long unattended run keeps values within bounds.

## First prototype

Ten provinces, one economy loop, three events, two AI states.

**Done when:** A player tells a story about what happened.

## Playtest

- Events that repeat.
- Screens never opened.
- Simulation time per year.

## Art and audio

- Map readability at every zoom.
- Consistent icons.
- Event illustrations and ambient music.

## Accessibility

- Pause anytime, adjustable speed.
- Scalable UI and tooltips.
- Colour-blind map modes.

## Cost and cut list

- Very expensive: research and balance.
- Cut first: map size.

## Station skills

`ogs-systems:ai`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:patterns`, `ogs-core:balance`
