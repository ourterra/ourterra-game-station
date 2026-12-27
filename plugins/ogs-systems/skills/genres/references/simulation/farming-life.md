# Farming and life sim

**Promise:** A peaceful life where my care makes things grow.  
**Study:** Stardew Valley, Harvest Moon  
**Common mixes:** RPG, crafting, dating sim  
**Engine fit:** Godot, Defold or Unity

## Core loop

- Moment: till, water, harvest, chat.
- Session: one in-game day with small goals.
- Long term: farm expansion, relationships, seasons.

## Build in this order

1. Grid for soil and crops with growth stages.
2. Day and season cycle.
3. Inventory, tools, shop.
4. Characters with schedules and gifts.
5. Save at day end.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Day length | 10 to 20 min real time | a complete loop |
| First harvest | within 1 to 2 days | reward |
| Crops at start | 3 or 4 | decisions |
| Energy | enough for planned tasks plus exploring | gentle limits |

## Design rules

- Always several small goals at once.
- No punishment for taking it slow.
- Characters remember what you did.
- Automation arrives before tasks become chores.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Chore fatigue | repetitive watering at scale | sprinklers and tool upgrades |
| Stressful time limit | day too short | longer days or time setting |
| Flat characters | repeated lines | seasonal and relationship lines |
| Save loss | only end of day, crashes | safe writes |

## Data model

- Tile: tilled, watered, crop, growth day.
- Character schedules and affinity.
- Calendar, weather and inventory.

## Technical notes

- Crops as data updated per day, not per frame.
- Schedules as data.
- Versioned saves: content grows after launch.

## Tests to write first

- A crop ripens after exactly its stated watered days.
- A season change applies every crop rule.
- No schedule sends a character to an unreachable place.

## First prototype

A small field, three crops, shop and sleep.

**Done when:** A player plans what to plant tomorrow.

## Playtest

- How days are spent.
- Tasks that feel like work.
- Characters visited.

## Art and audio

- Cosy palette that shifts with seasons.
- Satisfying harvest sounds.
- Clear crop stages.

## Accessibility

- Adjustable day length or pause.
- Tool auto-select.
- Text size.

## Cost and cut list

- Expensive: content and characters.
- Cut first: romance, extra areas.

## Station skills

`ogs-systems:2d`, `ogs-systems:saves`, `ogs-systems:dialogue`, `ogs-systems:ui`, `ogs-core:narrative`
