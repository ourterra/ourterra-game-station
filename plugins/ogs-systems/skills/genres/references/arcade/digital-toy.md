# Digital toy

**Promise:** A playful thing I can poke forever without goals.  
**Study:** Townscaper, sandbox drawing apps  
**Common mixes:** creative tools, education, relaxation  
**Engine fit:** a web engine, Godot or Unity

## Core loop

- Moment: touch something and something delightful happens.
- Session: build or play until satisfied, then save or share.
- Long term: new materials, sounds and surprises.

## Build in this order

1. One rich interaction with immediate response.
2. Undo, reset and save.
3. Screenshot or export to share the creation.
4. Hidden surprises that reward exploration.
5. No fail state and no timer.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Response time | within one frame | toys must feel alive |
| Undo depth | at least 50 steps | fearless experimenting |
| Onboarding | zero text | discovery is the point |

## Design rules

- Every input produces something pleasant.
- Systems combine in surprising ways.
- The result always looks good: constrain choices to guarantee it.
- Respect quiet play.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Novelty fades fast | one reaction only | combine systems and add variety |
| Creations lost | no save | autosave and export |
| Performance drops as the creation grows | no limits or batching | instancing and caps |
| Feels aimless to testers | no invitation | gentle visual cues |

## Data model

- Objects with states and reactions.
- Optional save of an arrangement or creation.

## Technical notes

- Instancing and pooled effects for many objects.
- Deterministic generation from placed elements keeps saves small.
- Exports should work without accounts.

## Tests to write first

- Any object can be used at any time without breaking others.
- Rapid repeated input stays stable.
- Reset returns to a clean start.

## First prototype

One material, one rule-based reaction, save and screenshot.

**Done when:** Someone plays longer than five minutes without instructions.

## Playtest

- Which interactions get repeated.
- When people stop.
- What they show others.

## Art and audio

- Soft, cohesive palette and lovely lighting.
- Sound that harmonises when many things happen.
- Animation on every change.

## Accessibility

- Single-input operation.
- Calm mode without flashes.
- Scalable interface.

## Cost and cut list

- Cheap to prototype, polish is the value.
- Cut first: extra tools.

## Station skills

`ogs-systems:procgen`, `ogs-systems:feel`, `ogs-systems:audio`, `ogs-systems:saves`, `ogs-graphics:materials`
