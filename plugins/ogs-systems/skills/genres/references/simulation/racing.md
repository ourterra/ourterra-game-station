# Racing

**Promise:** Speed, control and the perfect line.  
**Study:** Forza Horizon, Gran Turismo  
**Common mixes:** arcade, open world, management  
**Engine fit:** Unreal, Unity or Godot; three.js for arcade web racers

## Core loop

- Moment: brake, turn, accelerate at the right point.
- Session: a few races or time trials.
- Long term: faster cars, championships, ghosts.

## Build in this order

1. Vehicle controller (arcade or simulation: decide first).
2. Camera with speed feel.
3. Track with checkpoints and lap timing.
4. Time trial with ghost.
5. Opponents following a racing line.
6. Force and sound feedback.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Physics rate | 100 Hz or more for simulation | stable tyres |
| Camera field of view at speed | rises slightly | sense of speed |
| Restart time | under 3 s | time trial flow |

## Design rules

- Handling is consistent and learnable.
- The track reads ahead: markers before turns.
- Mistakes cost time, not the whole race.
- Ghosts make solo play compelling.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Car feels like ice or a brick | tyre and steering curves | speed-sensitive steering and grip tuning |
| Flips and jumps | centre of mass too high | lower it, add anti-roll |
| Unfair AI | rubber banding visible | subtle catch-up with limits |
| Shortcuts exploits | checkpoints missing | ordered checkpoints |

## Data model

- Vehicle: mass, grip, power curve, gearing.
- Track spline and checkpoints.
- Ghost recording and lap times.

## Technical notes

- Raycast wheels or engine vehicle components; simulation needs a tyre model.
- Deterministic replays or recorded transforms for ghosts.
- Track as spline for AI and progress.

## Tests to write first

- A lap counts only with all checkpoints in order.
- Lap timing does not depend on frame rate.
- Ghost playback matches its recorded time.

## First prototype

One car, one loop track, lap timer and ghost.

**Done when:** A player improves their lap time and tries again.

## Playtest

- Off-track spots.
- Restarts.
- Device input differences.

## Art and audio

- Braking markers and clear kerbs.
- Engine and tyre audio that informs grip.
- Motion detail near the road.

## Accessibility

- Steering assists, auto-brake and speed reduction.
- Full remapping, gamepad and keyboard.
- Camera shake off.

## Cost and cut list

- Expensive: tracks and vehicle models; licensed cars cost money.
- Cut first: car count.

## Station skills

`ogs-systems:physics`, `ogs-systems:input`, `ogs-systems:audio`, `ogs-systems:saves`, `ogs-systems:ai`
