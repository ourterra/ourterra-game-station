# Role-playing

**Promise:** I become someone, grow, and my choices matter to a world.  
**Study:** Chrono Trigger, The Elder Scrolls V: Skyrim  
**Common mixes:** action combat, turn-based combat, narrative  
**Engine fit:** Godot, Unity or Unreal

## Core loop

- Moment: explore, talk, fight or solve.
- Session: complete a quest step and improve a character.
- Long term: a main story, side quests and a build that is my own.

## Build in this order

1. Character stats, levels and equipment as data.
2. Quest system with states and journal.
3. Dialogue with flags and conditions.
4. One combat system, chosen before content.
5. Inventory, shops and saves.
6. One town, one dungeon and one quest line end to end.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| First level-up | within 10 to 15 min | early growth |
| Quests active at once | 3 to 5 | focus without aimlessness |
| Stat count | 4 to 6 | choices stay understandable |
| Side quest reward | something visible | worth the detour |

## Design rules

- Numbers must change what the player can do, not only damage.
- Every quest has a clear hook and payoff.
- Choices are remembered by the world.
- Vertical slice before content scale.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Endless development | content before systems | finish one region completely |
| Level grind | enemy scaling or pacing off | XP curve planned in a spreadsheet |
| Broken quests | ordering assumptions | quest states tested with debug tools |
| Save corruption after updates | unversioned data | versioned saves and migrations |

## Data model

- Characters, items, quests and dialogue as records with stable ids.
- World flags.
- A save with a version number.

## Technical notes

- Data-driven items, quests and dialogue.
- Stable identifiers for everything saved.
- Debug commands: give item, set quest stage, teleport.

## Tests to write first

- A scripted run starts and finishes every quest.
- Every item a quest refers to exists.
- Saves from the previous version load.

## First prototype

One village, one quest with a choice, five enemies and one item upgrade.

**Done when:** A player finishes the quest and remembers the character's name.

## Playtest

- Time to first combat and first reward.
- Where players lose the goal.
- Equipment they ignore.

## Art and audio

- A world with recognisable regions.
- Clear icons for items and stats.
- Music themes for places.

## Accessibility

- Difficulty options.
- Readable text and journal.
- Save anywhere or frequent autosave.

## Cost and cut list

- Very expensive: content volume. Scope one region first.
- Cut first: side quests and extra systems.

## Station skills

`cgs-systems:saves`, `cgs-systems:dialogue`, `cgs-systems:ui`, `cgs-systems:ai`, `cgs-core:narrative`
