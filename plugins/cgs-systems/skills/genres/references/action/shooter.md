# Shooter (first or third person)

**Promise:** I aim, move and feel every weapon hit.  
**Study:** Half-Life 2, Doom (2016)  
**Common mixes:** exploration, puzzle, arena fights, narrative  
**Engine fit:** Unreal, Unity or Godot; three.js for small web shooters

## Core loop

- Moment: find a target, aim, fire, move to cover or reposition.
- Session: clear an encounter space, collect ammo and health, push on.
- Long term: new weapons, enemy types and spaces that combine them.

## Build in this order

1. Movement and camera with adjustable sensitivity, field of view and inversion.
2. One weapon with full feedback: recoil, muzzle flash, sound, hit marker, impact effect, damage reaction.
3. Hit detection: ray casts for hitscan, swept shapes for projectiles.
4. One enemy that moves, takes cover or charges, and telegraphs attacks.
5. Health, ammo and pickups.
6. An encounter space with cover, sight lines and a second route.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Field of view (first person, PC) | 90 to 100 degrees horizontal | comfort and awareness |
| Time to kill basic enemy | 0.3 to 1 s | fast feedback |
| Enemy reaction before shooting | 0.3 to 0.8 s | players get a chance |
| Enemies active at once | 3 to 6 | readable pressure |
| Aim assist (gamepad) | gentle slow-down near targets | sticks are less precise than a mouse |

## Design rules

- Each weapon has a role; new weapons change tactics, not only numbers.
- Enemies differ by behaviour and silhouette.
- Encounter design beats enemy count: flanks, height and cover.
- Show damage direction clearly.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Guns feel weak | little feedback | recoil, sound layers, reactions and impact marks |
| Unfair deaths | enemies shoot instantly from far away | reaction delay, tracers, audio cues |
| Motion sickness | narrow field of view, head bob, low frame rate | sliders and a stable frame rate |
| Players get lost | identical rooms | lighting and landmarks that lead forward |

## Data model

- Weapon: damage, fire rate, spread, recoil curve, ammo.
- Enemy: health, senses, behaviour state, telegraph time.

## Technical notes

- Lag compensation and server authority if multiplayer; decide before writing combat.
- Pool decals, projectiles and particles with limits.
- Budget draw calls for the target hardware and measure in the busiest fight.

## Tests to write first

- Fire rate is the same at 30 and 144 frames per second.
- Damage falls to zero health exactly once.
- Ammo never goes below zero.

## First prototype

One room, one gun, three enemies of one type, with full hit feedback.

**Done when:** Firing the gun at a wall is fun on its own and players replay the room.

## Playtest

- Accuracy and time to kill by weapon.
- Where players die and whether they saw the attacker.
- Comments about feel: weak, floaty, sticky.

## Art and audio

- Enemies stand out from the environment at a glance.
- Muzzle flash and hit effects short enough to keep aiming.
- Layered weapon audio with tail and variation; directional enemy sounds.

## Accessibility

- Full remapping, sensitivity curves, aim assist and toggle aim.
- Field of view, head bob and camera shake settings.
- Subtitles with direction indicators for important sounds.

## Cost and cut list

- Expensive: environments, weapon and enemy animation.
- Cut first: weapon count; keep the core three excellent.

## Station skills

`cgs-systems:input`, `cgs-systems:feel`, `cgs-systems:ai`, `cgs-systems:audio`, `cgs-systems:physics`, `cgs-systems:multiplayer`
