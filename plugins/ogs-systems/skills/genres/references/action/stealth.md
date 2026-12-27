# Stealth

**Promise:** I am unseen, and clever planning gets me through.  
**Study:** Metal Gear Solid, Mark of the Ninja  
**Common mixes:** action, puzzle, immersive sim  
**Engine fit:** Unity, Unreal or Godot

## Core loop

- Moment: watch patrols, move in shadow or cover, strike or slip past.
- Session: infiltrate an area and complete an objective.
- Long term: new tools and areas with alternative routes.

## Build in this order

1. Guard AI with states: patrol, suspicious, search, alarm, return.
2. Perception: vision cones with distance and light, hearing with noise events.
3. Visible feedback of detection (meter, icons, sounds).
4. Hiding places, distractions and non-lethal options.
5. Level with several routes and patrols to observe.
6. Quick retry or save system.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Vision cone | 60 to 110 degrees | readable and escapable |
| Time to full detection | 0.5 to 2 s depending on distance and light | chance to react |
| Search duration | 10 to 20 s | tension without endless waiting |
| Noise radius running | about 2 to 3 times walking | movement choice matters |

## Design rules

- The player can always tell why they were seen.
- Guards follow consistent rules; no teleporting knowledge.
- Failure leads to a new problem, not an immediate game over, when possible.
- Show patrol routes and danger before the player commits.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Guards feel psychic | instant detection or shared knowledge | gradual detection, only communicate by shouting or radio |
| Waiting is boring | long patrol loops | shorter loops and distractions |
| Unfair light and shadow | visuals differ from the logic | visible light probe or indicator |
| Alarm means restart | no escape option | hiding and cooldown states |

## Data model

- Guard: state, detection meter, last known position, patrol points.
- Stimulus: sight or sound event with strength and position.

## Technical notes

- Behaviour trees or state machines with a debug view of perception.
- Ray casts for line of sight, throttled per guard.
- Navigation mesh for patrol and search.

## Tests to write first

- Detection rises with closeness and light, and falls when hidden.
- A guard cannot see through walls.
- Search ends and patrol resumes after the set time.

## First prototype

One room, two guards with vision cones, one distraction and an exit.

**Done when:** A player plans a route aloud before moving.

## Playtest

- Detections the player disagrees with.
- How long players wait before acting.
- Which tools are ignored.

## Art and audio

- Light and shadow read clearly; safe zones look safe.
- Guard states visible by posture, icon and voice.
- Footsteps and alerts with direction.

## Accessibility

- Vision cone display option and longer detection time.
- Visual indicators for sounds.
- Save anywhere option.

## Cost and cut list

- Expensive: AI debugging and level design.
- Cut first: tool variety; keep guard behaviour believable.

## Station skills

`ogs-systems:ai`, `ogs-systems:navigation`, `ogs-systems:feel`, `ogs-systems:audio`, `ogs-core:level`
