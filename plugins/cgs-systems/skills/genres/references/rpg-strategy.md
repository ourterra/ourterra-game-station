# RPG, strategy and card genres

## Role-playing

- Loop: explore, fight or talk, gain, grow.
- Needs: stats and formulas as data, inventory, quests with flags, one combat system, save anywhere.
- Traps: content volume far beyond a small team, numbers that grow without new choices.
- First prototype: one village, one quest, one fight that needs a decision.
- Art: a coherent modular kit (buildings, props, characters) beats unique assets; regions differ by palette.

## Action RPG

- Loop: fight, loot, equip, push further.
- Needs: real-time combat with feedback, item generation from affixes, skill choices, enemy variety.
- Traps: loot noise, builds that all play the same, damage numbers covering the fight.
- First prototype: one dungeon, three item slots, two skills that change tactics.
- Art: loot rarity by shape, colour and sound; effects layered so enemy tells stay visible.

## Party RPG, turn-based

- Loop: explore, choose actions for the party, grow the team.
- Needs: turn order, skills with synergies, status effects as data, encounter tables, animation skip.
- Traps: long animations, random encounters without purpose, one dominant strategy.
- First prototype: three heroes, two enemy groups, three status effects.
- Art: clear turn indicator; strong idle and attack poses; status icons with shapes, not only colours.

## Turn-based tactics

- Loop: read the grid, move units, resolve, enemy turn.
- Needs: grid and pathfinding, turn order, visible attack preview, undo for movement.
- Traps: hidden numbers, long enemy turns, AI that only rushes.
- First prototype: two units per side on a small grid with cover.
- Art: isometric or top-down with cover height readable; range overlays in patterns that work in greyscale.

## Real-time strategy

- Loop: gather, build, command, expand.
- Needs: unit selection and orders, group pathfinding, fog of war, economy.
- Traps: very large scope, units that jam, unreadable battles.
- First prototype: one resource, one building, one unit type that moves and attacks as a group.
- Art: unit silhouettes by role; team colour on a large flat area; terrain muted.

## 4X

- Loop: explore, expand, exploit, fight or trade.
- Needs: hex or tile map, turn processing, tech tree as data, AI with goals, strong tooltips.
- Traps: late game of repetitive clicks, AI that cannot use its own units.
- First prototype: one small map, three resources, one tech branch, one opponent.
- Art: map readable at full zoom; icons as a system; borders and ownership by pattern and colour.

## Grand strategy

- Loop: watch the world, adjust policy, react to events.
- Needs: simulation ticks, events as data, map modes, pause and speed control.
- Traps: opaque causes, information overload, historical or political content without care.
- First prototype: a few provinces, one resource, ten events.
- Art: map modes are the main visuals; consistent legend and labels.

## Tower defence

- Loop: place, watch the wave, upgrade.
- Needs: grid or path placement, wave data, targeting rules, pooling for projectiles.
- Traps: one dominant tower, waves that are only longer, unreadable screen late in a level.
- First prototype: one path, two towers with different jobs, five waves.
- Art: towers differ by silhouette; range shown on placement; enemies colour-coded by weakness and shape.

## Auto-battler

- Loop: buy, place, watch, adjust.
- Needs: shop with random offers, unit data tables, deterministic combat simulation.
- Traps: results the player cannot explain, one dominant build.
- First prototype: five units, one synergy, three rounds.
- Art: synergies visible as icons and links; fights readable at low speed.

## Card and board games

- Loop: draw, choose, play, resolve.
- Needs: cards as data, turn state machine, effect queue, seeded draws.
- Traps: rules hard-coded per card, hidden information sent to the other client.
- First prototype: paper cards or plain rectangles with text.
- Art: card layout with cost, type and effect always in the same place; art supports, never carries, the rules.

## Deckbuilder

- Loop: fight, pick a card, shape the deck, die or win.
- Needs: card effects as composable actions, visible enemy intent, relics, run map.
- Traps: keyword overload, picks without trade-offs, long animations.
- First prototype: starter deck, ten rewards, three enemies that show their intent.
- Art: intent icons above enemies; one visual motif per card family.

## Roguelike and roguelite

- Loop: run, choose an upgrade, die, start stronger or wiser.
- Needs: seeded generation, run state, item pool with synergies, difficulty curve, meta progress kept separate.
- Traps: too much content before the run is fun, upgrades that only add percentages, unfair seeds.
- First prototype: one biome, five items that change how you play.
- Art: tile sets that recombine cleanly; item effects visible on the character.

## Monster collecting

- Loop: find, catch, train, battle.
- Needs: creature data, type chart, capture rule, team management, encounter places.
- Traps: designs that copy known franchises, hundreds of creatures before the loop works.
- First prototype: six original creatures, three types, one area.
- Art: original silhouettes that evolve recognisably; one rig shared by body types.

## Colony simulation

- Loop: give priorities, watch settlers, handle crises.
- Needs: job system, needs and moods, pathfinding, event director, readable logs.
- Traps: micromanagement, settlers stuck without explanation, performance with many agents.
- First prototype: three settlers, two jobs, one crisis.
- Art: small figures with colour roles; icons over heads for needs; calm ground textures.
