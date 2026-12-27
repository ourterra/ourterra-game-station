# Tycoon and management

**Promise:** My business grows because of my decisions.  
**Study:** RollerCoaster Tycoon, Two Point Hospital  
**Common mixes:** city builder, idle, automation  
**Engine fit:** Godot, Unity, Roblox or a web engine

## Core loop

- Moment: build, hire or set prices, watch customers react.
- Session: reach a goal for a level or expand a park or shop.
- Long term: new locations, challenges and efficiency mastery.

## Build in this order

1. Grid or free placement with validation.
2. Customers or agents with needs and satisfaction.
3. Money flow: income, costs, loans.
4. Staff with tasks.
5. Feedback overlays (satisfaction, traffic).
6. Scenario goals.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| First profit | within 3 to 5 min | early success |
| Need types | 3 to 5 | readable causes |
| Pause and speeds | 3 levels | player control |

## Design rules

- Cause and effect are visible on screen.
- Every problem has at least two solutions.
- Show thoughts of customers.
- Failing is recoverable.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Money printing | unbalanced prices | simulate the economy |
| Invisible problems | no overlays | heatmaps and complaints list |
| Agent lag | pathfinding for every visitor | cached routes and crowd limits |
| Boring late game | no new pressure | scenarios and events |

## Data model

- Buildings and products: cost, capacity, upkeep.
- Visitors with needs and patience.
- Ledger of every money movement.

## Technical notes

- Economy in one model, testable without graphics.
- Agent updates spread over frames.
- Instanced rendering for crowds.

## Tests to write first

- Money equals the start value plus the ledger.
- Demolishing refunds the stated share.
- No visitor stays stuck without a path.

## First prototype

One shop, three products, customers with one need, money.

**Done when:** A player changes something because of customer feedback.

## Playtest

- Time to first expansion.
- Panels never opened.
- Bankruptcy causes.

## Art and audio

- Clear isometric or top view.
- Mood icons above agents.
- Cheerful ambient crowd sound.

## Accessibility

- Pause and build.
- Text size and colour-blind overlays.
- Undo placement.

## Cost and cut list

- Moderate to high: many buildings.
- Cut first: building variety.

## Station skills

`ogs-systems:ai`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:patterns`, `ogs-core:balance`
