# City builder

**Promise:** A living city emerges from my plan.  
**Study:** SimCity, Cities: Skylines  
**Common mixes:** tycoon, survival, puzzle  
**Engine fit:** Unity, Godot or Unreal

## Core loop

- Moment: zone or place, watch growth and problems.
- Session: solve a shortage, expand a district.
- Long term: bigger city, new services, disasters.

## Build in this order

1. Grid or road-based placement.
2. Zones or buildings that grow with demand.
3. Resources: power, water, jobs, taxes.
4. Coverage of services with overlays.
5. Simple traffic or walking distance.
6. Save and load large maps.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Demand indicators | 3 bars | clear next action |
| Update rate | a few times per second | smooth and cheap |
| First crisis | after 10 to 15 min | learning first |

## Design rules

- Each service problem is visible where it happens.
- Placement shows its effect before building.
- The city rewards good layouts.
- No soft lock through debt.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Traffic simulation cost | per-citizen agents | aggregate flow or sample agents |
| Unclear demand | hidden formulas | indicators and tooltips |
| Fixed optimal grid | one layout wins | terrain and distance matter |
| Huge saves | store everything | store seeds and changes |

## Data model

- Cells: zone, building, services.
- Resource networks.
- City statistics over time.

## Technical notes

- Chunked updates and instancing.
- Flood fill for coverage, updated incrementally.
- Test with a maximum-size city early.

## Tests to write first

- Coverage updates after building and removing.
- Supply and demand totals add up.
- Saving and loading keep every building.

## First prototype

Roads, houses, a power plant and demand bars.

**Done when:** A player fixes a shortage they noticed themselves.

## Playtest

- Time to understand demand.
- Unused overlays.
- Frame time in a large city.

## Art and audio

- Buildings readable from distance by function.
- Day cycle and small life.
- Calm music.

## Accessibility

- Scalable UI.
- Colour-blind overlays with patterns.
- Undo and bulldoze refunds.

## Cost and cut list

- Expensive: simulation and art variety.
- Cut first: disasters and traffic detail.

## Station skills

`ogs-systems:procgen`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:terrain`, `ogs-core:perf`
