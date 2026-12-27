# Automation and factory

**Promise:** My machine grows and runs itself beautifully.  
**Study:** Factorio, Satisfactory  
**Common mixes:** puzzle, survival, tower defence  
**Engine fit:** Bevy, Unity, Godot or a web engine with instancing

## Core loop

- Moment: place a belt or machine and watch items flow.
- Session: automate a new product.
- Long term: bigger chains, optimisation, logistics.

## Build in this order

1. Grid placement with rotation and ghost preview.
2. Machines with recipes.
3. Belts or pipes as efficient simulation, not physics.
4. Research unlocking recipes.
5. Production statistics.
6. Blueprint or copy tool later.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Recipe inputs early | 1 or 2 | clear chains |
| Belt speed tiers | 2 or 3 | upgrades feel useful |
| Ratios | simple integers | satisfying to solve |

## Design rules

- Bottlenecks are visible at a glance.
- Rebuilding is free or cheap.
- Each new product reuses old ones.
- Numbers are exact and inspectable.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frame rate dies with many items | one node per item | belt data structures, batch rendering |
| Tedious rebuilding | no refunds or tools | full refunds, copy and paste |
| Overwhelming tree | too much shown | reveal step by step |
| Deadlocks confuse | full outputs | status icons and explanations |

## Data model

- Machines with recipe, input and output buffers.
- Belt segments with item positions.
- Research state.

## Technical notes

- Fixed-tick deterministic simulation.
- Store items on belts as segment positions.
- Instanced rendering for items.

## Tests to write first

- Items are only created or destroyed by recipes, sources and sinks.
- Throughput matches the stated rates.
- The same number of ticks gives the same state.

## First prototype

Miner, belt, furnace, one recipe and storage.

**Done when:** A player redesigns a line to remove a bottleneck.

## Playtest

- Where players get stuck on ratios.
- Rebuild frequency.
- Tick time at scale.

## Art and audio

- Clear machine states: working, starved, blocked.
- Rhythmic ambient machine sound.
- Muted terrain, bright items.

## Accessibility

- Colour and icon for item types.
- Zoom and pause.
- Statistics panel with text.

## Cost and cut list

- Moderate art, heavy engineering.
- Cut first: fluids, trains.

## Station skills

`cgs-systems:patterns`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-systems:procgen`, `cgs-core:perf`
