# Soulslike

**Promise:** A tough enemy defeated feels like a real achievement.  
**Study:** Dark Souls, Lies of P  
**Common mixes:** metroidvania, action RPG, co-op summons  
**Engine fit:** Unreal, Unity or Godot

## Core loop

- Moment: observe, dodge or block, punish, manage stamina.
- Session: push from a rest point, unlock a shortcut, face a boss.
- Long term: builds, new areas, optional bosses and new game plus.

## Build in this order

1. Stamina for attacks, dodges and blocks.
2. Committed attacks with startup and recovery that cannot be cancelled freely.
3. Lock-on camera that handles large enemies.
4. Rest points, enemy respawn and recoverable resource on death.
5. A regular enemy, an elite and one boss with clear tells.
6. Level with a shortcut back to the rest point.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Dodge invulnerability | 0.2 to 0.4 s | skill without spamming |
| Heal animation | about 1 s and interruptible | healing is a decision |
| Boss attack windup | 0.5 to 1.2 s | learnable tells |
| Run back to boss | under 1 to 2 min | retries stay motivating |

## Design rules

- Every hit on the player was telegraphed.
- Player death teaches something; keep retries fast.
- Difficulty comes from patterns and positioning, not hidden numbers.
- Each boss tests something the area taught.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Unfair difficulty | long delayed attacks without tells or camera issues | consistent tells and a camera that frames bosses |
| Frustrating runback | checkpoint far away | shortcut or closer rest point |
| Stamina feels punishing | regeneration too slow | tune regeneration and costs |
| Lock-on flicks | many targets | sticky targeting and manual switching |

## Data model

- Actor: health, stamina, poise, state.
- Boss: attacks with windup, active, recovery and phase conditions.
- Save: rest point, dropped resources, defeated bosses.

## Technical notes

- Animation events drive hit windows.
- Save on important events; recovery of dropped resources must survive reload.
- Frame data tools help balancing boss patterns.

## Tests to write first

- Actions without enough stamina do not start.
- Dropped resources survive reload and can be recovered once.
- Each boss phase triggers once.

## First prototype

One enemy, one boss with three attacks, one shortcut.

**Done when:** A player dies to the boss several times, then wins and cheers.

## Playtest

- Which attack kills most and whether its tell was noticed.
- Where players give up.
- Healing and stamina use.

## Art and audio

- Enemy silhouettes and weapons clearly show reach.
- Boss audio tells that differ per attack.
- Environment storytelling instead of long text.

## Accessibility

- Optional assist: slower enemies or reduced damage.
- Camera settings and lock-on assistance.
- Visual cues for audio tells.

## Cost and cut list

- Expensive: enemy and boss animation.
- Cut first: build variety and side areas.

## Station skills

`cgs-systems:animation`, `cgs-systems:ai`, `cgs-systems:feel`, `cgs-systems:saves`, `cgs-core:balance`
