# Survival and crafting

**Promise:** From nothing to a safe home against a hostile world.  
**Study:** Don't Starve, Valheim  
**Common mixes:** sandbox, horror, co-op  
**Engine fit:** Unity, Unreal, Godot or Roblox

## Core loop

- Moment: gather, craft, eat, watch for danger.
- Session: survive a night, expand the base.
- Long term: new biomes, bosses, tiers of gear.

## Build in this order

1. Gathering and inventory.
2. Crafting recipes unlocked by discovery.
3. Needs (hunger, warmth) with clear feedback.
4. Day and night with threats.
5. Base building with simple snapping.
6. World persistence.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| First tool | within 1 min | agency |
| Night danger | after first shelter is possible | learnable |
| Needs tracked | 2 or 3 | not a chore |

## Design rules

- Needs create decisions, not busywork.
- Each tier opens a new biome or activity.
- Death costs something but not everything.
- The world tells where to go next.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Grind | linear recipes with high costs | reduce costs, add new verbs |
| Early confusion | no guidance | visible goals and journal |
| Save bloat | storing every object | chunk deltas |
| Co-op desync | client authority | host or server authority |

## Data model

- Items, recipes and stations.
- Player needs.
- World changes per chunk.

## Technical notes

- Chunked world with streaming.
- Recipes and items as data.
- Seeded generation plus saved changes.

## Tests to write first

- Every recipe is obtainable from world resources.
- Crafting consumes ingredients once, even with lag.
- A changed chunk reloads as it was left.

## First prototype

Trees, stone, axe, campfire, one night threat.

**Done when:** A player prepares for the night on purpose.

## Playtest

- Time to first craft.
- Death causes.
- Materials hoarded or ignored.

## Art and audio

- Threats visible and audible in the dark.
- Biomes with distinct palettes.
- Crafting sounds that satisfy.

## Accessibility

- Peaceful or relaxed mode.
- Needs rate setting.
- Readable inventory icons and text.

## Cost and cut list

- Expensive: world content and persistence.
- Cut first: multiplayer and bosses.

## Station skills

`cgs-systems:terrain`, `cgs-systems:procgen`, `cgs-systems:saves`, `cgs-systems:ai`, `cgs-systems:ui`
