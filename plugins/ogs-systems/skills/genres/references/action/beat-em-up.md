# Beat 'em up

**Promise:** Walk down the street, fight a crowd and feel tough together with a friend.  
**Study:** Streets of Rage 4, Final Fight  
**Common mixes:** co-op, scoring, light RPG progression  
**Engine fit:** Godot, Unity, Phaser, LÖVE or Ebitengine

## Core loop

- Moment: line up with an enemy in depth, combo, grab, throw into others.
- Session: clear a stage of waves and a boss.
- Long term: unlock characters, replay for score, try harder difficulties.

## Build in this order

1. Movement on a flat plane with width and depth, drawn in order of depth.
2. Hit checks that require both horizontal overlap and depth tolerance.
3. Combo string, jump attack, grab and throw.
4. Enemy spacing: a few approach, others wait in position.
5. Waves that lock the screen until cleared, then a move-forward prompt.
6. Food or health pickups and local co-op.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Depth tolerance | about half a character width | hits land when they look like they should |
| Active attackers | 2 per player | crowds stay readable |
| Wake-up invulnerability | 0.5 to 1 s | no trap on the ground |
| Continues | generous at first | learning beats punishment |

## Design rules

- Each enemy type has one habit the player can learn.
- Throwing enemies into others is always worth it.
- Waves mix types; bosses break the usual rhythm once.
- Co-op must not let players hurt each other by accident unless chosen.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Hits miss although they look aligned | no depth tolerance | widen it and draw shadows |
| Long walks with nothing to do | sparse waves | tighten stages |
| Enemies juggle the player helplessly | no wake-up protection | invulnerability on stand-up |
| Every fight plays the same | only one attack matters | enemies that block, dodge or grab |

## Data model

- Actor: x position, depth position, height, state, team.
- Wave: enemy list, spawn side, lock bounds.

## Technical notes

- Sort sprites by depth position every frame.
- Keep local co-op input per device; test two gamepads.
- Object pool for enemies and effects in large waves.

## Tests to write first

- A hit needs both horizontal overlap and depth tolerance.
- The screen unlocks only when the wave is cleared.
- Drawing order follows depth every frame.

## First prototype

One street, two enemy types, one throw, one wave that locks the screen.

**Done when:** Two players finish the wave and ask for the next one.

## Playtest

- Misses caused by depth confusion.
- Whether players use the throw without being told.
- Time players spend walking between fights.

## Art and audio

- Shadows show depth position clearly.
- Enemy tiers by size and colour.
- Big, readable hit effects and voice grunts with variation.

## Accessibility

- Larger depth tolerance and damage reduction options.
- Drop-in, drop-out co-op.
- Flash and shake settings.

## Cost and cut list

- Expensive: enemy animation variety.
- Cut first: the number of stages; keep enemy behaviours distinct.

## Station skills

`ogs-systems:2d`, `ogs-systems:feel`, `ogs-systems:ai`, `ogs-systems:multiplayer`, `ogs-systems:audio`
