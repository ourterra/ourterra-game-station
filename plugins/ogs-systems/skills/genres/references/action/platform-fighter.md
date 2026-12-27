# Platform fighter

**Promise:** Easy to pick up, deep to master: knock friends off the stage.  
**Study:** Super Smash Bros., Brawlhalla  
**Common mixes:** party game, items, team modes  
**Engine fit:** Unity, Godot or Roblox

## Core loop

- Moment: move freely, hit, chase, recover to the stage.
- Session: a few short matches among friends.
- Long term: unlock characters and stages; learn recovery and edge play.

## Build in this order

1. Movement with double jump, fast fall, drop through platforms.
2. Knockback that grows with accumulated damage, not a health bar.
3. Ledge grab and recovery moves with limited uses until landing.
4. Blast zones around the stage and respawn with invulnerability.
5. Camera that frames all living fighters.
6. Shield, dodge and grab.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Respawn invulnerability | 2 to 3 s | prevents instant revenge |
| Hit stun scaling | grows with knockback | combos end naturally |
| Camera zoom range | fit all fighters with margin | nobody leaves the view while alive |
| Match length | 2 to 5 minutes | quick rematches |

## Design rules

- Recovery is part of the fun; off-stage play must be possible.
- Simple inputs: one button plus direction instead of motion inputs.
- Characters differ by weight, speed and recovery.
- Stages are symmetric enough to be fair and varied enough to be fun.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Matches drag on | knockback too weak | raise knockback growth |
| Players lose track of their character | zoom too far or similar colours | outlines, player colours and indicators |
| One character dominates | strong recovery plus strong kill moves | trade-offs per character |
| Items decide matches | unbalanced pickups | item toggle and rarity |

## Data model

- Fighter: damage percent, stocks, jumps left, recovery available.
- Stage: platforms, ledges, blast zones.

## Technical notes

- Knockback formula in one place, fed by move data.
- Camera that smooths target bounds.
- Test with four gamepads and check input devices joining mid-game.

## Tests to write first

- Knockback grows with damage percent.
- Recovery refills only on landing or grabbing a ledge.
- Crossing a blast zone removes exactly one stock.

## First prototype

Two characters, one stage, damage percentage and blast zones.

**Done when:** Friends play three rematches in a row and laugh at near misses.

## Playtest

- How matches end: mistakes or unexplained deaths.
- Whether new players recover to the stage.
- Character pick rates.

## Art and audio

- Strong player colours and silhouettes.
- Effects that scale with knockback strength.
- Announcer-style cues for respawn and win.

## Accessibility

- Remapping and simplified recovery option.
- Camera shake and flash settings.
- Player indicators that do not rely on colour only.

## Cost and cut list

- Expensive: characters and their animations.
- Cut first: stages and items; keep movement excellent.

## Station skills

`ogs-systems:feel`, `ogs-systems:input`, `ogs-systems:multiplayer`, `ogs-systems:2d`
