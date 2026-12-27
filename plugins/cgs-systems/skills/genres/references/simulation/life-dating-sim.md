# Life and dating simulation

**Promise:** Relationships and daily choices tell my story.  
**Study:** The Sims, Monster Prom  
**Common mixes:** visual novel, management, RPG  
**Engine fit:** Godot, Unity or a web build; Ren'Py (outside the Station) for story-heavy games

## Core loop

- Moment: choose how to spend time and what to say.
- Session: a week or month of choices.
- Long term: relationships deepen, different outcomes.

## Build in this order

1. Calendar with time slots.
2. Character affinity and memory.
3. Activities that raise stats.
4. Dialogue with conditions.
5. Endings determined by state.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Actions per day | 2 or 3 | meaningful choices |
| Characters | 3 to 6 | depth over number |
| Run length | 2 to 6 h | replayable |

## Design rules

- Characters have their own goals and boundaries.
- Consent and respect in every romantic path.
- Show how choices affect relationships.
- Adult characters only in romantic content.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Stat grinding | activities as numbers only | scenes tied to activities |
| Predictable affinity | gifts maximise everything | preferences and contexts |
| Shallow characters | single trait | arcs and conflicts |
| Sensitive content | unclear audience | content ratings and warnings |

## Data model

- Characters: age, traits, affinity, memories.
- Calendar and activities.
- Events with conditions and priority.

## Technical notes

- State-driven dialogue selection with priorities.
- Test reachability of every event.
- Saves at every day start.

## Tests to write first

- Every event and ending is reachable.
- Affinity changes match the action table.
- Every character on a romantic path is marked as an adult.

## First prototype

Two characters, one week, three activities, two endings.

**Done when:** A player wants to see another character's path.

## Playtest

- Which characters are chosen.
- Repeated events.
- Ending distribution.

## Art and audio

- Expressive portraits.
- Calendar UI that is clear at a glance.
- Music per character.

## Accessibility

- Text speed and log.
- Content toggles.
- Skip seen scenes.

## Cost and cut list

- Expensive: writing.
- Cut first: character count.

## Station skills

`cgs-systems:dialogue`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-core:narrative`
