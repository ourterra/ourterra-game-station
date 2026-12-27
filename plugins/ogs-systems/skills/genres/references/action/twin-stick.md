# Twin-stick shooter

**Promise:** Move with one hand, aim with the other, and survive the storm.  
**Study:** Geometry Wars, Enter the Gungeon  
**Common mixes:** roguelite, survivor-like, co-op  
**Engine fit:** Godot, Unity, Phaser, Bevy or Ebitengine

## Core loop

- Moment: kite enemies, aim, dodge through gaps.
- Session: clear rooms or survive waves for a score.
- Long term: new weapons, upgrades and harder waves.

## Build in this order

1. Independent movement and aim; mouse and gamepad both first-class.
2. Projectile system with pooling.
3. Enemy types that chase, shoot, surround and charge.
4. Dash or dodge with short invulnerability.
5. Wave or room spawner with telegraphed spawn points.
6. Score multiplier or upgrades.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Player hitbox | 30 to 50 percent of the sprite | near misses feel skilful |
| Spawn warning | 0.5 to 1 s | no enemy appears on the player |
| Enemy projectile speed | slower than the dash | dodging stays possible |
| Dash cooldown | 0.6 to 1.2 s | a resource, not a shield |

## Design rules

- Player bullets and enemy bullets never share a colour.
- Enemies push a change of position, not just more shooting.
- Arena size fits the screen or the camera shows threats early.
- Aim assist on gamepad, none needed for mouse.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Screen noise | everything flashes | dim background, limit particles, outline enemy bullets |
| Camera hides attackers | zoomed too close | wider view or off-screen indicators |
| Frame drops with many bullets | per-object updates | pooling and simple collision |
| Gamepad feels worse | no dead zone or assist | radial dead zone and soft aim assist |

## Data model

- Bullet pool: position, velocity, team, lifetime.
- Wave: spawn points, enemy types, delays.

## Technical notes

- Spatial hashing for hundreds of bullets.
- Fixed step for hit detection.
- Separate collision layers for player and enemy projectiles.

## Tests to write first

- A bullet hits at most once and returns to the pool.
- No enemy spawns within the safe radius of the player.
- A radial dead zone removes stick drift.

## First prototype

One arena, one weapon, two enemy types and a dash.

**Done when:** A player immediately starts another run after dying.

## Playtest

- What kills players and whether they saw it.
- Use of the dash.
- Run length and restarts.

## Art and audio

- Bright bullets with dark outlines.
- Calm floors and clear spawn warnings.
- Short shot sounds with volume limits.

## Accessibility

- Auto-fire and aim assist options.
- Reduced effects mode.
- Colourblind-safe bullet colours.

## Cost and cut list

- Expensive: enemy variety and tuning.
- Cut first: weapon count and bosses.

## Station skills

`ogs-systems:input`, `ogs-systems:patterns`, `ogs-systems:feel`, `ogs-systems:vfx`, `ogs-systems:ai`
