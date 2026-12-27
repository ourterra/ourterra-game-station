# Colony simulation

**Promise:** My settlers live their own stories in the place I built.  
**Study:** RimWorld, Dwarf Fortress  
**Common mixes:** survival, management, roguelite  
**Engine fit:** Bevy, Unity or Godot

## Core loop

- Moment: give orders, set priorities, handle an event.
- Session: grow the colony through a crisis.
- Long term: emergent stories and different biomes.

## Build in this order

1. Tile world with building and digging.
2. Settlers with needs, skills and moods.
3. Job system with priorities.
4. Pathfinding with reachability caching.
5. Resources and crafting.
6. Event director for raids, weather, illness.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Starting settlers | 3 to 5 | attachment |
| Needs tracked | 3 to 5 | understandable behaviour |
| Speed levels | pause plus 3 | control |
| Events early | rare and mild | learning |

## Design rules

- Settlers' decisions are explainable on inspection.
- Player sets priorities, not every step.
- Crises are warned and survivable.
- Stories come from systems interacting.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Settlers idle or stuck | job or path logic | debug job view and reachability |
| Performance collapses | every agent searches every frame | task boards and staggered updates |
| Unfair deaths | sudden events | warnings and counterplay |
| Overwhelming UI | all data at once | summaries with drill-down |

## Data model

- Map tiles and connected regions.
- Settlers: needs, skills, current job.
- Job board with reservations.

## Technical notes

- Job queue instead of per-agent global search.
- Connected regions for fast reachability checks.
- Large saves: compress and version.

## Tests to write first

- Two settlers never reserve the same job or item.
- Unreachable jobs are released.
- A loaded colony continues the same way as before saving.

## First prototype

Five settlers, wood and food, one building, one raid.

**Done when:** A player talks about a settler by name.

## Playtest

- Idle time per settler.
- Causes of death.
- Tick time as population grows.

## Art and audio

- Readable tiles and settlers with clear activity icons.
- Ambient day and night.
- Alerts with sound and text.

## Accessibility

- Pause and command while paused.
- Scalable UI and text.
- Colour-blind resource icons.

## Cost and cut list

- Expensive: AI debugging.
- Cut first: biomes and complex moods.

## Station skills

`cgs-systems:ai`, `cgs-systems:navigation`, `cgs-systems:saves`, `cgs-systems:patterns`, `cgs-systems:procgen`
