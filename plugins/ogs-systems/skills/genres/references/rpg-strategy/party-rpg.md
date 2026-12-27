# Party RPG, turn-based

**Promise:** My team, my plan, my combination wins the fight.  
**Study:** Final Fantasy, Persona 5  
**Common mixes:** monster collecting, narrative, tactics  
**Engine fit:** Godot, Unity, Defold or a web engine

## Core loop

- Moment: choose each character's action knowing the turn order.
- Session: fight encounters, advance story, manage party.
- Long term: characters grow, new combinations, bosses that demand strategy.

## Build in this order

1. Turn system with visible order.
2. Skills, elements and status effects as data.
3. Party management and equipment.
4. Enemy AI with patterns that telegraph big moves.
5. Fast animations and skip option.
6. Auto-battle for trivial fights.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Party size | 3 or 4 | synergy without overload |
| Normal fight | 1 to 3 min | frequent fights stay light |
| Boss fight | 8 to 15 min | a memorable puzzle |
| Status types | 4 to 6 | readable combos |

## Design rules

- Every character has a role the others lack.
- Weakness systems reward scouting.
- Bosses telegraph dangerous turns.
- Make grinding optional.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Repetitive fights | same attack wins | weaknesses and enemy synergies |
| Slow combat | long animations | speed up and skip |
| Unused skills | weak status effects | make statuses matter against bosses |
| Difficulty walls | required level too high | tune XP and offer strategies |

## Data model

- Combatant: stats, statuses, resistances, skills.
- Turn queue.
- Encounter tables.

## Technical notes

- Combat logic without animation, testable and simulatable.
- Data for skills and enemies.
- Replay combat log for bug reports.

## Tests to write first

- Turn order follows the speed rule, ties included.
- Statuses expire on the stated turn.
- A fight simulates without graphics and always ends.

## First prototype

Three heroes, four skills each, two enemy types and one boss.

**Done when:** A player wins the boss by changing strategy.

## Playtest

- Skill use frequency.
- Fight duration.
- Boss retries.

## Art and audio

- Turn order and status icons visible.
- Character poses that show state.
- Victory and danger music cues.

## Accessibility

- Battle speed setting.
- Text and icons for statuses.
- Difficulty switching anytime.

## Cost and cut list

- Expensive: enemy and skill art.
- Cut first: party size and summons.

## Station skills

`ogs-systems:ui`, `ogs-systems:patterns`, `ogs-systems:saves`, `ogs-systems:animation`, `ogs-core:balance`
