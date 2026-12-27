# Survivor-like

**Promise:** Grow from weak to unstoppable in one short run.  
**Study:** Vampire Survivors, Brotato  
**Common mixes:** roguelite, twin-stick, auto-battler  
**Engine fit:** Godot, Unity, Bevy, PixiJS or Ebitengine

## Core loop

- Moment: move to avoid, collect experience, pick an upgrade.
- Session: survive a timed run with escalating waves and a final boss.
- Long term: unlock characters, weapons and permanent upgrades.

## Build in this order

1. Movement only; weapons attack automatically.
2. Experience gems, level-up screen with three random choices.
3. Weapons and passives that combine into evolutions.
4. Spawner driven by a timeline of enemy types and density.
5. Object pooling and spatial hashing for hundreds of enemies.
6. Meta progression between runs.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Run length | 15 to 30 min | a clear arc with a climax |
| First level-up | within 20 to 30 s | early reward |
| Upgrade choices | 3 | decisions without overload |
| Enemies on screen late | 200 to 500 | power fantasy |

## Design rules

- Each pick visibly changes the run within seconds.
- Synergies beat plain number increases.
- Pressure comes in waves with short breathers.
- Failure still unlocks something.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Frame rate collapses late | one node and physics body per enemy | batched movement, spatial hash, simple collision |
| All builds play the same | upgrades are only percentages | behaviour-changing effects |
| Screen unreadable | effects cover the player | cap effects, keep the player outlined |
| Runs drag | no escalation | timeline with new enemy behaviours |

## Data model

- Enemy arrays: positions, health, type, updated in batches.
- Weapons and passives with levels and evolution rules.
- Spawn timeline by minute.

## Technical notes

- Data-driven weapons and enemies.
- Seeded randomness for bug reports.
- Test performance with the late-game enemy count from the first week.

## Tests to write first

- Evolutions trigger only with their required items.
- The level-up screen never offers a maxed item.
- Frame time stays in budget at the late-game enemy count.

## First prototype

One character, two weapons, two enemies, level-up picks, five-minute run.

**Done when:** Testers ask which upgrades they should try next.

## Playtest

- Which upgrades are always or never taken.
- Time of death distribution.
- Frame time late in the run.

## Art and audio

- Enemies in one value range, player and pickups stand out.
- Damage numbers optional.
- Sound limits so hundreds of hits do not clip.

## Accessibility

- Auto-pick option and pause during choices.
- Effect opacity and screen shake sliders.
- Game speed setting.

## Cost and cut list

- Expensive: balance across many combinations.
- Cut first: meta unlocks; keep run variety.

## Station skills

`ogs-systems:patterns`, `ogs-systems:physics`, `ogs-systems:ui`, `ogs-systems:vfx`, `ogs-core:balance`
