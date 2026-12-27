# Vehicle and flight simulator

**Promise:** Operating a complex machine feels believable and rewarding.  
**Study:** Euro Truck Simulator 2, Microsoft Flight Simulator  
**Common mixes:** management, exploration, training  
**Engine fit:** Unreal or Unity; Godot for a smaller scope

## Core loop

- Moment: manage controls, watch instruments, react.
- Session: a delivery, route or flight.
- Long term: new vehicles, routes, ratings and difficult conditions.

## Build in this order

1. Physics model at a level you can explain and test.
2. Instrument panel that reads at a glance.
3. Procedures as checklists.
4. Route or mission system with scoring.
5. Weather and time later.
6. Controller, wheel or joystick support.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Physics rate | 100 Hz or more | stable and responsive |
| Tutorial | one procedure per lesson | no information flood |
| Pause and fast-forward | available | long routes stay practical |

## Design rules

- Be honest about what is simulated and what is simplified.
- Errors are explained, not only punished.
- Instruments agree with the physics.
- Depth is optional: assists for newcomers.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Unstable physics | large forces and small masses | smaller step and tuned damping |
| Huge world cost | full detail everywhere | streaming and level of detail |
| Boring long trips | nothing happens | events, radio and fast travel |
| Device chaos | unmapped controllers | full mapping screen with dead zones |

## Data model

- Vehicle tables: mass, inertia, forces, limits.
- Instrument and system states.
- Procedure checklists.

## Technical notes

- Floating origin for large distances.
- Data tables for vehicle properties.
- Check physics against reference values where you have them.

## Tests to write first

- Reference manoeuvres stay within your documented tolerances.
- Instruments show the simulated values.
- A long frame hitch does not destabilise the physics.

## First prototype

One vehicle, one short route and a basic panel.

**Done when:** A player completes the route and wants a better score.

## Playtest

- Where players struggle with controls.
- Assist usage.
- Motion discomfort.

## Art and audio

- Cockpit readability first.
- Engine and warning audio with meaning.
- Horizon and landmarks for orientation.

## Accessibility

- Assists and simplified mode.
- Instrument zoom.
- Full remapping.

## Cost and cut list

- Very expensive: models, physics and world.
- Cut first: vehicle count.

## Station skills

`cgs-systems:physics`, `cgs-systems:input`, `cgs-systems:terrain`, `cgs-systems:ui`, `cgs-systems:audio`
