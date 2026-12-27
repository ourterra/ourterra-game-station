# Horror

**Promise:** Dread builds, and I push on anyway.  
**Study:** Amnesia: The Dark Descent, Resident Evil  
**Common mixes:** survival, puzzle, co-op  
**Engine fit:** Godot, Unity or Unreal

## Core loop

- Moment: listen, decide to hide, run or look.
- Session: explore toward an objective under rising tension.
- Long term: the threat is understood, then changes.

## Build in this order

1. Atmosphere first: light, sound, space.
2. A threat with senses and unpredictable but fair behaviour.
3. Limited resources or no weapons.
4. Safe moments between scares.
5. Hiding, chase and recovery mechanics.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Tension cycle | quiet, rising, peak, release over 2 to 5 min | fear needs contrast |
| Monster speed in chase | slightly slower than a player who knows the route | escape is possible |
| Jump scares | rare | they lose power fast |

## Design rules

- What is not shown frightens more than what is.
- The player needs a little control to feel fear, not frustration.
- Sound leads: distant, then near.
- Respect limits: warn about intense content.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Scare fatigue | constant loud events | pacing curve with silence |
| Monster becomes annoying | repeated deaths in one spot | relocate after failure |
| Too dark to play | gamma ignored | brightness calibration screen |
| Predictable patrols | fixed loops | director that moves the threat |

## Data model

- Threat: state, awareness, position, rules.
- Resources and safe rooms.
- Story flags and pacing triggers.

## Technical notes

- Occlusion and reverb make sound believable.
- AI director tracks tension and places events.
- Keep frame time stable: stutter breaks immersion.

## Tests to write first

- The threat cannot enter safe rooms.
- A required item can never be used up without replacement.
- Death and reload restore a winnable state.

## First prototype

One corridor, one sound-based threat, a hiding spot.

**Done when:** A tester hesitates before opening a door.

## Playtest

- Where tension drops.
- Deaths that felt unfair.
- Whether players use headphones.

## Art and audio

- Strong contrast between light and shadow.
- Audio layers: breathing, ambience, sting.
- Imperfect, readable spaces.

## Accessibility

- Content warnings and a reduced intensity mode.
- Visual sound indicators.
- Photosensitivity-safe flicker.

## Cost and cut list

- Expensive: audio and environment polish.
- Cut first: monster variety.

## Station skills

`cgs-systems:audio`, `cgs-systems:ai`, `cgs-graphics:fog`, `cgs-graphics:lighting`, `cgs-core:accessibility`
