# Retro first-person shooter

**Promise:** Fast, aggressive movement through maze-like levels full of secrets.  
**Study:** Dusk, Amid Evil  
**Common mixes:** horror, arena fights, roguelite  
**Engine fit:** Godot or Unity; three.js for the web

## Core loop

- Moment: circle enemies, dodge slow projectiles, switch weapons.
- Session: clear a level, find keys and secrets, reach the exit.
- Long term: full arsenal, harder episodes, speedruns and secret hunting.

## Build in this order

1. Fast movement with near-instant acceleration and optional bunny hopping.
2. Hitscan and visible projectile weapons with no reloading or very quick reloads.
3. Enemies with simple, readable behaviours and dodgeable projectiles.
4. Keys, doors, switches, secrets and an automap.
5. Level-end statistics: kills, items, secrets, time.
6. Palette and resolution options for the retro look.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Run speed | 8 to 12 m/s | speed is part of the fun |
| Projectile speed | 15 to 25 m/s | dodgeable by strafing |
| Secrets per level | 3 to 6 | rewards exploring without requiring it |
| Enemy pain chance | per type, 10 to 60 percent | weapons feel different |

## Design rules

- Enemies are puzzles: each pairs with a weapon or movement answer.
- Levels loop back to known rooms so players stay oriented.
- Ambushes are fair when sound warns first.
- Health and ammo placement sets the pacing.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Players get lost | monotone textures | landmarks, colour keys and automap |
| Fights feel slow | low movement speed or long reloads | raise speed, shorten weapon switching |
| Weak weapons | little sound and no knockback | layered audio and enemy reactions |
| Retro look hurts readability | low contrast and dithering everywhere | enemy brightness rule |

## Data model

- Level: sectors or meshes, keys, doors, secrets, exit.
- Stats: kills, items, secrets, time against level totals.

## Technical notes

- Keep collision simple and the frame rate high; this genre exposes stutter.
- Billboard sprites or very low-poly models keep content cheap.
- Level editor workflow (Godot, TrenchBroom or ProBuilder) before art.

## Tests to write first

- The exit is reachable with the keys available in the level.
- Level statistics match the placed objects.
- Projectiles never pass through walls at top speed.

## First prototype

One small level with a key, a locked door, two enemy types and two weapons.

**Done when:** A player finishes it, then replays to find the secret.

## Playtest

- Deaths by enemy type and ammo running out.
- Time players spend lost.
- Whether they switch weapons or keep one.

## Art and audio

- Chunky textures with a limited palette per episode.
- Enemy silhouettes and attack sounds distinct at a distance.
- Loud, punchy weapon audio and a driving soundtrack.

## Accessibility

- Field of view, head bob, flash and shake options.
- Auto-aim option and difficulty levels that change enemy count.
- Brightness and high-contrast enemy mode.

## Cost and cut list

- Expensive: level design.
- Cut first: episode count; keep one excellent episode.

## Station skills

`ogs-systems:input`, `ogs-systems:ai`, `ogs-systems:feel`, `ogs-systems:audio`, `ogs-core:level`
