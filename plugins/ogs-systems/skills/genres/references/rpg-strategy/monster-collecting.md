# Monster collecting

**Promise:** Find, raise and battle my own team of creatures.  
**Study:** Pokémon, Monster Sanctuary  
**Common mixes:** party RPG, farming, metroidvania  
**Engine fit:** Godot, Unity or Defold

## Core loop

- Moment: encounter, fight or catch.
- Session: explore an area, grow the team.
- Long term: complete the collection, breeding or evolutions, challenges.

## Build in this order

1. Creature data: stats, types, moves, evolution.
2. Turn-based or real-time battle.
3. Capture mechanic with visible odds or clear rules.
4. Team and storage management.
5. World areas with habitats.
6. Creature journal.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Team size | 3 to 6 | attachment and tactics |
| Types | 6 to 10 | readable strengths |
| Catch chance early | high | confidence |
| Creatures first build | 12 to 20 | variety that can be finished |

## Design rules

- Every creature has a role and personality.
- Type chart is learnable.
- Avoid forced grinding.
- Own creature designs, not look-alikes.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Too many creatures to finish | scope | small roster with depth |
| Only one team works | power differences | balance by role |
| Tedious encounters | random battles | visible creatures and repel option |
| Infringement | copying famous designs | original art and names |

## Data model

- Species: stats, types, moves, growth.
- Creatures with unique ids.
- Habitats and encounter tables.

## Technical notes

- Data-driven creatures and moves.
- Save format versioned for new creatures.
- Simulate battles for balance.

## Tests to write first

- The type chart covers every pair.
- Every species is obtainable.
- Catching never duplicates or loses a creature.

## First prototype

Six creatures, three types, one area, catching and battle.

**Done when:** A player names a favourite creature.

## Playtest

- Creatures never used.
- Catch frustration.
- Grind complaints.

## Art and audio

- Distinct silhouettes per creature.
- Cries or sounds that differ.
- Type colours plus icons.

## Accessibility

- Type effectiveness shown.
- Battle speed.
- Text and icon for status.

## Cost and cut list

- Expensive: creature art and animation.
- Cut first: creature count.

## Station skills

`ogs-systems:animation`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:patterns`, `ogs-assets:meshes`
