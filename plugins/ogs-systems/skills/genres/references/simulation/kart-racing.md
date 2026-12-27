# Kart racing

**Promise:** Chaotic, friendly races where anyone can win.  
**Study:** Mario Kart, Crash Team Racing  
**Common mixes:** party, racing, items  
**Engine fit:** Unity, Godot, Unreal or Roblox

## Core loop

- Moment: drift, boost, use an item.
- Session: a cup of a few short tracks.
- Long term: unlock tracks, characters and times.

## Build in this order

1. Arcade kart with drift and mini boost.
2. Item boxes with position-based odds.
3. Simple AI with racing line and items.
4. Split screen or network play.
5. Recovery when falling off.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Race length | 2 to 4 min | quick rematches |
| Drift boost charge | 1 to 2 s | risk and reward |
| Respawn after fall | under 2 s | stay in the race |

## Design rules

- Items help the back without deciding everything.
- Drifting is the main skill.
- Tracks have one memorable moment each.
- Readable even in chaos.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Items feel unfair | strong items too common | tune odds by position and distance |
| Split screen slow | full effects twice | scale quality per view |
| Network bumping | latency in collisions | tolerant collision rules |
| AI crowding | same line | several lines and variation |

## Data model

- Kart and driver stats.
- Item odds by race position.
- Track progress per racer.

## Technical notes

- Plan split screen from the start.
- Position ranking by track spline distance.
- Predict own kart online.

## Tests to write first

- The finish order is right when racers are a lap apart.
- Item odds match the table over many rolls.
- A respawn never puts a kart into a hazard.

## First prototype

One track, drift boost, two items and AI karts.

**Done when:** Friends race again immediately.

## Playtest

- Item complaints.
- Drift usage.
- Falls per track.

## Art and audio

- Bright tracks with strong silhouettes.
- Item icons and warnings.
- Energetic music.

## Accessibility

- Steering assist and auto-accelerate.
- Colour-independent item signals.
- Reduced camera motion.

## Cost and cut list

- Expensive: tracks and characters.
- Cut first: track count; keep three great ones.

## Station skills

`ogs-systems:physics`, `ogs-systems:input`, `ogs-systems:multiplayer`, `ogs-systems:ai`, `ogs-systems:feel`
