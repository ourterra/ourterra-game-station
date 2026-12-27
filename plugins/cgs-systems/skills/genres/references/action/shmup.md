# Shoot 'em up and bullet hell

**Promise:** I dance through patterns of light that look impossible.  
**Study:** Ikaruga, Touhou Project  
**Common mixes:** roguelite upgrades, score attack  
**Engine fit:** LÖVE, pygame, Ebitengine, Godot or PixiJS

## Core loop

- Moment: weave through bullets while keeping enemies under fire.
- Session: clear a stage with a boss.
- Long term: score chasing, one-credit clears, harder difficulties.

## Build in this order

1. Ship movement with a focus mode that slows for precision.
2. Tiny visible hitbox, shown in focus mode.
3. Bullet patterns as data: angle, speed, count, timing.
4. Stage timeline of enemy waves and a boss with phases.
5. Lives, bombs and a score system with risk rewards.
6. Practice mode per stage and boss.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Hitbox radius | 2 to 4 pixels at 480p | patterns stay fair |
| Bullet speed | slow and dense rather than fast and sparse | readability |
| Boss phase length | 20 to 40 s | clear stages of the fight |
| Bombs per life | 2 to 3 | panic button that costs score |

## Design rules

- Every pattern has a visible solution.
- Bullets are the brightest thing on screen.
- Reward closeness (grazing) for experienced players.
- Difficulty changes pattern density, not reaction time.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Deaths feel random | bullets hidden by effects or background | draw order with bullets on top |
| Players cannot see their hitbox | only the sprite shown | show the point in focus mode |
| Slowdown changes difficulty | frame drops | fixed step and bullet limits |
| Unreadable patterns | too many colours | one or two bullet colours per pattern |

## Data model

- Pattern: emitter, angles, speeds, timing, as data.
- Stage: timeline of spawns and boss phases.

## Technical notes

- Bullets as lightweight arrays, not full objects.
- Deterministic patterns for replays and leaderboards.
- Vertical games need a layout for wide screens (side panels).

## Tests to write first

- A pattern produces the same bullets for the same frame.
- Collision uses the small hitbox, not the sprite.
- Bombs clear bullets and cannot go negative.

## First prototype

One stage, three patterns and one boss with two phases.

**Done when:** A player learns a pattern and passes it on purpose.

## Playtest

- Where hits cluster in each pattern.
- Bomb usage and unused bombs at death.
- Whether players find the focus mode.

## Art and audio

- Dark, calm backgrounds.
- Hit and graze sounds that are short and quiet enough for many repeats.
- Boss phases marked by change in colour and music.

## Accessibility

- Slow mode and auto-bomb.
- Bullet colour and size options.
- Reduced flash and background motion.

## Cost and cut list

- Expensive: boss patterns and tuning.
- Cut first: ship variety and stages.

## Station skills

`cgs-systems:patterns`, `cgs-systems:feel`, `cgs-systems:vfx`, `cgs-systems:audio`, `cgs-core:balance`
