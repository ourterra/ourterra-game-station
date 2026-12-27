# Physics puzzle and sandbox

**Promise:** My contraption works, and it is ridiculous and mine.  
**Study:** World of Goo, Poly Bridge  
**Common mixes:** sandbox building, party, education  
**Engine fit:** Godot, Unity, or LÖVE with its Box2D physics

## Core loop

- Moment: place or connect parts and press go.
- Session: solve a challenge or experiment freely.
- Long term: new parts, budgets and creative solutions to share.

## Build in this order

1. Physics with stable joints and clear start and stop of the simulation.
2. Build mode separate from simulation mode.
3. Parts with cost or limits.
4. Instant reset to the build state.
5. Replay and share of solutions.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Solver iterations | raise for joints until stable | wobble ruins trust |
| Simulation step | fixed, 60 to 120 Hz | repeatable results |
| Budget | generous at first, tighter for stars | many solutions |

## Design rules

- Accept any solution that reaches the goal.
- Failures should be funny and informative.
- Same build gives the same result.
- Show stresses or forces when something breaks.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Explosions and jitter | mass ratios and overlapping bodies | limit mass ratios, prevent overlap on placement |
| Different result each time | variable step | fixed step and ordered updates |
| Building feels fiddly | free placement | snapping grid and undo |
| One dominant solution | cheap part too strong | costs and level constraints |

## Data model

- Level: fixed pieces, available parts, goal zone.
- Recorded solutions for validation and hints.

## Technical notes

- Keep body counts bounded and sleeping enabled.
- Engine choice matters: joint stability differs; prototype the hardest contraption first.
- Store builds as data for sharing and tests.

## Tests to write first

- The intended solution works with the fixed physics step on each target.
- The goal triggers only after its condition holds long enough.
- Objects that leave the level are removed.

## First prototype

A gap, three part types and a vehicle that must cross.

**Done when:** Two testers find two different solutions.

## Playtest

- Solutions tried and cost.
- Physics glitches.
- Time spent building versus testing.

## Art and audio

- Parts clearly show what connects to what.
- Creaks and snaps that warn before breaking.
- Backgrounds calm.

## Accessibility

- Undo, snapping and zoom.
- Slow motion replay.
- Larger grid option.

## Cost and cut list

- Cheap content, expensive physics tuning.
- Cut first: part variety.

## Station skills

`ogs-systems:physics`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-core:level`
