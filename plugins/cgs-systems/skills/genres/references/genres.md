# Genre checklists

Each entry: core loop, systems the first version needs, common traps, first prototype.

## 2D platformer

- Loop: move, jump, avoid, reach the exit.
- Needs: character controller with coyote time and jump buffer, camera with look-ahead,
  tile levels, hazards, checkpoints, instant respawn.
- Traps: floaty jump, camera that hides the landing spot, pixel-perfect jumps without feedback.
- First prototype: one grey level where moving and jumping alone are fun for a minute.

## Top-down action

- Loop: move, fight, collect, open the next area.
- Needs: 8-way movement, hitboxes and hurtboxes, health, two enemy types, knockback.
- Traps: attacks that hit where the sprite is not, enemies that all behave the same.
- First prototype: one room, one weapon, two enemies with different timing.

## Shooter (first or third person)

- Loop: find, aim, shoot, reposition.
- Needs: camera and aim, weapon with recoil and reload, hit detection (ray or projectile),
  damage feedback, cover, navigation for enemies.
- Traps: weak feedback on hits, enemies with perfect aim, gamepad without aim assist.
- First prototype: a grey arena, one weapon that feels good against dummies.

## Puzzle

- Loop: read the board, try a move, see the result, undo.
- Needs: board state as data, rules separate from drawing, undo, level format, level select.
- Traps: rules taught by text instead of levels, difficulty spikes, no undo.
- First prototype: the core rule on paper or a grid, ten hand-made levels.

## Roguelike or roguelite

- Loop: run, choose an upgrade, die, start stronger or wiser.
- Needs: seeded generation, run state, item pool with synergies, difficulty curve, meta
  progression kept separate.
- Traps: too much content before the run is fun, upgrades that only add percentages,
  unfair seeds.
- First prototype: one biome, five items that change how you play.

## Tycoon, management, idle

- Loop: invest, wait or act, earn, expand.
- Needs: economy as data tables, tick-based simulation, clear numbers in the UI, save with
  offline progress.
- Traps: inflation that makes numbers meaningless, waiting without choices, tying the
  simulation to the frame rate.
- First prototype: a spreadsheet of the economy, then one production chain.

## Card and board games

- Loop: draw, choose, play, resolve.
- Needs: cards as data, turn state machine, effect queue, deterministic random draws.
- Traps: rules hard-coded per card, hidden information sent to the other client.
- First prototype: paper cards or plain rectangles with text.

## Racing

- Loop: accelerate, take the line, overtake, finish.
- Needs: arcade or simulation vehicle model (choose one), track, checkpoints and laps,
  camera with speed feel, opponents on racing lines.
- Traps: physics that flips the car at small bumps, camera lag that causes nausea,
  rubber-banding players notice.
- First prototype: one oval and a car that is fun to drift.

## Tower defence

- Loop: place, watch the wave, upgrade.
- Needs: grid or path placement, wave data, targeting rules, pooling for projectiles.
- Traps: one dominant tower, waves that are only longer, unreadable screen late in a level.
- First prototype: one path, two towers with different jobs, five waves.

## Narrative and adventure

- Loop: explore, talk, choose, see consequences.
- Needs: dialogue data format, choice flags, inventory or journal, save anywhere.
- Traps: writing inside code, choices without consequences, walls of text.
- First prototype: one scene with one choice that matters.

## Educational games

- Loop: meet a situation, decide, get an explanation, try again.
- Needs: learning goal per level, feedback that explains the why, progress a teacher can see
  without collecting more data than needed.
- Traps: a quiz with a game painted over it; rewards for speed where understanding matters.
- First prototype: the learning goal as a mechanic, tested with two learners.
  See `/cgs-core:teach` and `/cgs-core:privacy` for school use.

## Role-playing

- Loop: explore, fight or talk, gain, grow.
- Needs: stats and formulas as data, inventory, quests with flags, combat (one system), save
  anywhere.
- Traps: content volume far beyond a small team, numbers that grow without new choices.
- First prototype: one village, one quest, one fight that needs a decision.

## Survival and crafting

- Loop: gather, craft, build, survive the night.
- Needs: inventory, recipes as data, resource respawn, needs meters, building placement,
  world saving.
- Traps: chores without goals, menus that interrupt every action, saves that grow without end.
- First prototype: gather three resources, craft one tool that changes gathering.

## Visual novel

- Loop: read, choose, see where it leads.
- Needs: dialogue tool (`cgs-systems:dialogue`), backgrounds and portraits, save slots,
  rollback or log, skip for seen text.
- Traps: branching that grows exponentially, choices that do not matter.
- First prototype: one scene, two characters, one choice with two outcomes.

## Metroidvania

- Loop: explore, hit a gate, gain an ability, return.
- Needs: connected map, abilities as gates, map screen, save rooms, respawn.
- Traps: backtracking without shortcuts, abilities used only once.
- First prototype: three rooms, one gate, one ability that opens it.

## Survivor-like

- Loop: move, auto-attack, collect, pick an upgrade.
- Needs: many enemies with pooling, simple steering, experience and upgrades, run timer.
- Traps: frame drops with hundreds of enemies, upgrades that feel identical.
- First prototype: one weapon, one enemy type, three upgrades, 300 enemies at full frame rate.

## Turn-based tactics

- Loop: read the grid, move units, resolve, enemy turn.
- Needs: grid and pathfinding, turn order, visible attack preview, undo for movement.
- Traps: hidden numbers, long enemy turns, AI that only rushes.
- First prototype: two units per side on a small grid with cover.

## Real-time strategy

- Loop: gather, build, command, expand.
- Needs: unit selection and orders, pathfinding for groups, fog of war, economy.
- Traps: very large scope, unit pathing that jams, unreadable battles.
- First prototype: one resource, one building, one unit type that moves and attacks as a group.

## Farming and life sim

- Loop: plan the day, work, sell, improve, talk.
- Needs: calendar, growth timers, inventory, shop, relationships, saving.
- Traps: chores without choices, days that are too long or too short.
- First prototype: one crop, one shop, one villager, three in-game days.

## City builder

- Loop: place, connect, watch needs, expand.
- Needs: grid placement with preview, resource flows, population needs, overlays.
- Traps: simulation nobody can read, performance with many agents.
- First prototype: houses, one workplace, one need that limits growth.

## Stealth

- Loop: observe, plan, move unseen, recover when spotted.
- Needs: view cones and hearing, readable alert states, light or cover, restart.
- Traps: unfair detection, guards that forget instantly or never.
- First prototype: one guard with a patrol, a visible cone and three alert states.

## Horror

- Loop: explore, hear the threat, hide or flee, learn a piece of the story.
- Needs: lighting and audio first, one pursuer or a set of scares, safe places.
- Traps: scares that repeat, darkness that hides the goal, no option for motion comfort.
- First prototype: one corridor where sound alone creates tension.

## Fighting

- Loop: space, attack, block or punish.
- Needs: frame data, hitboxes, block and throw, input buffer, training mode.
- Traps: online play without rollback, too many characters.
- First prototype: one character against a dummy with three attacks and block.

## Rhythm

- Loop: hear, press on the beat, see the judgement.
- Needs: audio-clock timing, latency calibration, note chart format, clear windows.
- Traps: timing by frames instead of the audio clock, licensed music.
- First prototype: one original track, two lanes, calibration screen.

## Sports

- Loop: position, act with timing, score.
- Needs: ball or puck physics, simple team AI, camera that shows the play.
- Traps: real team and player names without a licence.
- First prototype: one-on-one with one move that scores.

## Match-3 and casual puzzle

- Loop: swap, clear, cascade, reach the goal.
- Needs: board logic as pure data, no-moves detection, goals per level, juice.
- Traps: unsolvable boards, dark patterns in monetisation.
- First prototype: an 8x8 board with matching, gravity and reshuffle.

## Endless runner

- Loop: run, dodge, collect, restart faster.
- Needs: chunk spawning from a seed, two or three inputs, difficulty curve, best score.
- Traps: impossible chunk combinations, slow restart.
- First prototype: three lanes or one jump, five chunks, instant restart.

## Shoot 'em up and bullet hell

- Loop: dodge patterns, shoot, collect power.
- Needs: bullet pooling, small visible hitbox, patterns as data, boss phases.
- Traps: unreadable bullets on busy backgrounds, garbage collection stutter.
- First prototype: one ship, two patterns, one mini boss.

## Auto-battler

- Loop: buy, place, watch, adjust.
- Needs: shop with random offers, unit data tables, deterministic combat simulation.
- Traps: results the player cannot explain, one dominant build.
- First prototype: five units, one synergy, three rounds.

## Party game

- Loop: short round, shared laugh, next round.
- Needs: local or hosted multiplayer, rules readable in seconds, quick rematch.
- Traps: controls that need a tutorial, waiting players with nothing to do.
- First prototype: one mini game for two players on one screen.

## Physics puzzle and sandbox

- Loop: build or aim, release, watch, adjust.
- Needs: stable fixed-step physics, undo and reset, goal detection.
- Traps: results that differ between runs, solutions by exploiting jitter.
- First prototype: one level with two objects and one goal.
