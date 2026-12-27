# Top-down action

**Promise:** I move freely, read the room and strike at the right moment.  
**Study:** The Legend of Zelda: A Link to the Past, Hotline Miami  
**Common mixes:** dungeon crawling, puzzle rooms, roguelite  
**Engine fit:** Godot, Phaser, LÖVE, Defold or pygame

## Core loop

- Moment: position, attack, dodge, collect.
- Session: clear a set of rooms and open the next area.
- Long term: new weapons or tools that change both combat and puzzles.

## Build in this order

1. Eight-way or free movement with fast turning.
2. Attacks with hitboxes separate from hurtboxes, active only during the strike frames.
3. Health, knockback and invulnerability frames after damage.
4. Two enemy types with different timing and movement.
5. Room transitions, keys or switches, and a simple reward loop.
6. Camera that follows or snaps per room.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Attack startup | 0.05 to 0.15 s | responsive but readable |
| Invulnerability after hit | 0.6 to 1 s | prevents instant death chains |
| Dodge invulnerability | 0.2 to 0.35 s | rewards timing |
| Enemy telegraph | 0.4 to 0.6 s | players can react and learn |
| Knockback | 0.5 to 1 tile | creates space without losing control |

## Design rules

- Every enemy warns before it hits, with pose, colour flash or sound.
- Enemies differ by movement and timing, not just health.
- Rooms teach one enemy first, then mix types.
- Keep attack direction clear: aim with movement or a second stick.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Attacks hit where nothing is drawn | hitbox does not follow the animation | tie hitboxes to animation frames |
| Fights feel flat | no hit reaction | add hit pause, flash, knockback and sound |
| Enemies overlap into one blob | no separation steering | keep enemies apart and limit simultaneous attackers |
| Player dies off screen | enemies attack outside the view | no attacks from beyond the screen edge |

## Data model

- Actor: health, facing, state, invulnerability timer.
- Attack: hitbox shape, active frames, damage, knockback.
- Room: enemies, doors, switches, cleared flag.

## Technical notes

- Put damage through one system (source, target, amount, type) so feedback and balance stay consistent.
- Pool projectiles and effects.
- Use navigation or simple steering; full pathfinding only when rooms need it.

## Tests to write first

- One swing damages each target at most once.
- No damage during invulnerability.
- A cleared room stays cleared after loading.

## First prototype

One room, one weapon, two enemies with different timing.

**Done when:** A player dodges on purpose after their second death.

## Playtest

- Damage taken per enemy type and whether players saw it coming.
- Whether players use more than one approach.
- Rooms where players hide at the edge and wait.

## Art and audio

- Contact shadows anchor characters; floors calm, characters bright.
- Enemies differ by silhouette, not only colour.
- Short, distinct sounds for telegraph, hit and defeat.

## Accessibility

- Aim assist and hold-to-attack options.
- Screen shake and flash strength settings.
- Difficulty that changes damage and enemy timing separately.

## Cost and cut list

- Expensive: enemy animation sets in several directions.
- Cut first: extra weapon types; polish one until it feels great.

## Station skills

`ogs-systems:feel`, `ogs-systems:ai`, `ogs-systems:navigation`, `ogs-systems:animation`, `ogs-systems:vfx`
