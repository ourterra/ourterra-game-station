# Action RPG

**Promise:** Fight with skill and watch my build become devastating.  
**Study:** Diablo II, Path of Exile  
**Common mixes:** roguelite, soulslike, looter  
**Engine fit:** Unreal, Unity or Godot

## Core loop

- Moment: move, attack, use abilities, pick up loot.
- Session: clear a zone or dungeon and upgrade gear.
- Long term: builds, endgame challenges, new characters.

## Build in this order

1. Responsive combat with basic attack and cooldown abilities.
2. Stats and modifiers system that stacks predictably.
3. Loot drops with rarity and affixes.
4. Skill tree with meaningful choices.
5. Enemy packs and a boss.
6. Inventory management that is quick.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Ability cooldowns | 3 to 20 s | rhythm of decisions |
| Pack size | 5 to 15 | power without chaos |
| Upgrade found | every few minutes early | constant reason to continue |
| Time to kill normal enemy | 1 to 3 s | satisfying pace |

## Design rules

- Modifiers add or multiply by a single documented rule.
- Skills change how you fight, not only numbers.
- Loot the player cannot use is rare or convertible.
- Show build strength clearly.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Inventory chore | too many weak drops | filters and auto-pickup of currency |
| One best build | unbalanced multipliers | simulate damage per second |
| Numbers explode | multiplicative stacking | caps and additive groups |
| Performance drops | many effects and damage numbers | pooling and limits |

## Data model

- Stats with base, added and multiplied parts.
- Items with rarity and affix lists.
- Skills and unlocks.

## Technical notes

- One stat calculation pipeline with unit tests.
- Seeded loot for reproducing bugs.
- Server authority if trading or online.

## Tests to write first

- Stat results match worked examples.
- Equipping and removing an item returns the original stats.
- Drop rates over many rolls match the tables.

## First prototype

One class, two abilities, ten items with affixes, one boss.

**Done when:** A player compares two items and chooses with a reason.

## Playtest

- Skills never used.
- Time spent in menus.
- Difficulty spikes.

## Art and audio

- Rarity colour plus shape or icon.
- Weighty hit effects with limits.
- Distinct drop sound for rare items.

## Accessibility

- Loot filter and auto-loot.
- Text size in item tooltips.
- Reduced flashing effects.

## Cost and cut list

- Expensive: items, skills and balance.
- Cut first: extra classes.

## Station skills

`ogs-systems:patterns`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:vfx`, `ogs-core:balance`
