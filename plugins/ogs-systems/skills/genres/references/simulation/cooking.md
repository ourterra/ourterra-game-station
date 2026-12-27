# Cooking and time management

**Promise:** A busy kitchen that I keep under control.  
**Study:** Overcooked, Diner Dash  
**Common mixes:** co-op, tycoon, party  
**Engine fit:** Godot, Unity, Defold or Roblox

## Core loop

- Moment: take an order, prepare, serve.
- Session: a shift with a rising rush.
- Long term: new recipes, kitchens and upgrades.

## Build in this order

1. Orders queue with timers.
2. Stations: chop, cook, plate, wash.
3. Carry and combine items.
4. Scoring with stars.
5. Local co-op.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Shift length | 3 to 5 min | intense and short |
| Order timer | generous early, tight later | learning curve |
| Active orders | 2 to 5 | pressure without chaos |

## Design rules

- Each kitchen adds one new twist.
- Communication in co-op is the fun.
- Mistakes are recoverable.
- Recipes are visible at all times.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frustrating chaos | too many orders | tune by playtesting with new players |
| Fiddly interaction | small targets | snapping and highlight of nearest station |
| Solo mode boring or impossible | designed for two | scale orders by players |
| Unreadable orders | tiny icons | large clear tickets |

## Data model

- Recipes: steps and times.
- Station and item states.
- Order queue and score.

## Technical notes

- Items as state machines (raw, chopped, cooked, burnt).
- Recipes as data.
- Local co-op input per device.

## Tests to write first

- Orders only use recipes available in that level.
- Two players grabbing at once never duplicate an item.
- Stars follow the score thresholds.

## First prototype

One kitchen, two recipes, three stations.

**Done when:** Two players start shouting instructions at each other.

## Playtest

- Failed orders and reasons.
- Station traffic jams.
- Replay requests.

## Art and audio

- Bright, clear stations.
- Sizzle and timer sounds that warn.
- Order icons readable across a room.

## Accessibility

- Relaxed mode without timers.
- Colour plus shape for ingredients.
- One-handed controls option.

## Cost and cut list

- Moderate: kitchens and animation.
- Cut first: online co-op.

## Station skills

`ogs-systems:ui`, `ogs-systems:input`, `ogs-systems:patterns`, `ogs-systems:multiplayer`, `ogs-core:balance`
