# Action genres

Each entry: core loop, what the first version needs, where these games usually fail, a first
prototype and the art direction.

## 2D platformer

- Loop: run, jump, avoid, reach the exit.
- Needs: character controller with coyote time and jump buffer, camera with look-ahead, tile levels, hazards, checkpoints, instant respawn.
- Traps: floaty jump, camera that hides the landing spot, hazards that look like decoration.
- First prototype: one grey level where moving and jumping alone are fun for a minute.
- Art: one colour family reserved for anything that hurts; background lower in contrast and saturation than the play layer; a few key poses with squash and stretch read better than many frames.

## Precision platformer

- Loop: try a hard room, die, try again, master it.
- Needs: very tight controller, one-screen rooms, respawn in under a second, death counter, assist options.
- Traps: inconsistent jump heights, long walks back, difficulty from hidden hazards.
- First prototype: ten rooms teaching one move, then combining it.
- Art: flat shapes with crisp edges; collision shape matches the drawing exactly; no particles over the landing spot.

## 3D platformer

- Loop: see a goal, plan a route, jump, collect.
- Needs: camera that follows and can be turned, blob shadow under the player, ledge forgiveness, collectibles that draw the eye.
- Traps: depth that cannot be judged, camera inside walls, slippery edges.
- First prototype: one floating island with three routes to one high point.
- Art: strong silhouettes against sky; consistent materials mean climbable or not; the drop shadow is always visible.

## Metroidvania

- Loop: explore, hit a gate, gain an ability, return.
- Needs: connected map, abilities as gates, map screen, save rooms, shortcuts.
- Traps: backtracking without shortcuts, abilities used only once, players lost with no landmark.
- First prototype: three rooms, one gate, one ability that opens it.
- Art: each region has its own palette and one landmark; gates share a visual language so players remember them.

## Top-down action

- Loop: move, fight, collect, open the next area.
- Needs: 8-way or free movement, hitboxes and hurtboxes, health, two enemy types, knockback.
- Traps: attacks that hit where the sprite is not, enemies that all behave the same.
- First prototype: one room, one weapon, two enemies with different timing.
- Art: contact shadows fix the player in space; enemies differ by silhouette, not only colour; floors calm, characters bright.

## Character action (hack and slash)

- Loop: engage a group, chain moves, dodge, finish with style.
- Needs: combo system with cancel windows, lock-on, hit pause and camera shake, enemy attack tokens so few attack at once.
- Traps: button mashing wins, camera loses the threat behind, attacks without recovery.
- First prototype: one character, three-hit string, dodge, two enemies.
- Art: exaggerated anticipation poses; weapon trails show reach; effects clear fast so the next enemy stays visible.

## Beat 'em up

- Loop: walk, surround, punch, move on.
- Needs: movement on a flat plane with depth, grab and throw, enemy spacing rules, waves that lock the screen.
- Traps: hits missing because of depth, identical enemies, long walks between fights.
- First prototype: one street, two enemy types, one throw.
- Art: shadows show depth position; enemy tiers by size and colour; big readable hit effects.

## Fighting

- Loop: space, attack, block or punish.
- Needs: frame data, hitboxes and hurtboxes, block and throw, input buffer, training mode.
- Traps: online play without rollback, too many characters, hidden frame advantage.
- First prototype: one character against a dummy with three attacks and block.
- Art: startup, active and recovery frames visibly different; backgrounds never share colours with fighters.

## Platform fighter

- Loop: hit, raise damage, launch off the stage, guard the edge.
- Needs: knockback that grows with damage, recovery moves, ledge rules, local multiplayer camera that zooms.
- Traps: unclear blast zones, recovery too strong or too weak, camera that loses a player.
- First prototype: one stage, two characters, two attacks and a double jump.
- Art: off-screen indicators; damage shown by number and tint; simple characters that read when tiny.

## Shooter (first or third person)

- Loop: find, aim, shoot, reposition.
- Needs: camera and aim, weapon with recoil and reload, ray or projectile hits, damage feedback, cover, enemy navigation.
- Traps: weak feedback on hits, enemies with perfect aim, gamepad without aim assist.
- First prototype: a grey arena, one weapon that feels good against dummies.
- Art: enemies contrast with every background in the level; hit flash, sound and marker confirm damage; muzzle flash short and below flashing limits.

## Retro first-person shooter

- Loop: run fast, find keys, clear rooms, find secrets.
- Needs: very fast movement, readable projectiles, health and armour pickups, keyed doors, secrets.
- Traps: mazes without landmarks, enemies that only differ in health.
- First prototype: one level with two weapons, three enemy types, one key.
- Art: low-resolution textures with nearest filtering; strong light colour per area; sprite or low-poly enemies with clear attack poses.

## Arena shooter

- Loop: move, control pickups, duel.
- Needs: precise movement with momentum, item timers, spawn rules, netcode if online.
- Traps: unfair spawns, one weapon that wins at every range.
- First prototype: one small map, two weapons, one power item on a timer.
- Art: clean surfaces, bright player colours, item spots visible from far away.

## Twin-stick shooter

- Loop: move with one stick, aim with the other, survive waves.
- Needs: pooled projectiles, enemy spawner, pickups, mouse and keyboard equivalent.
- Traps: screen clutter, enemies spawning on the player, aim that needs more precision than a stick gives.
- First prototype: one arena, two enemy types, one upgrade.
- Art: dark floor, glowing bullets; enemy and friendly fire in clearly separate colours and shapes.

## Shoot 'em up and bullet hell

- Loop: dodge patterns, shoot, collect power.
- Needs: bullet pooling, small visible hitbox, patterns as data, boss phases.
- Traps: unreadable bullets on busy backgrounds, garbage collection stutter.
- First prototype: one ship, two patterns, one mini boss.
- Art: bullets have bright core and dark rim; backgrounds dim and slow; the hitbox is drawn.

## Survivor-like

- Loop: move, auto-attack, collect, pick an upgrade.
- Needs: many enemies with pooling, simple steering, experience and upgrades, run timer.
- Traps: frame drops with hundreds of enemies, upgrades that feel identical.
- First prototype: one weapon, one enemy type, three upgrades, 300 enemies at full frame rate.
- Art: tiny simple enemies with one walk cycle; effects semi-transparent so pickups and player stay visible.

## Stealth

- Loop: observe, plan, move unseen, recover when spotted.
- Needs: view cones and hearing, readable alert states, light and cover, restart.
- Traps: unfair detection, guards that forget instantly or never.
- First prototype: one guard with a patrol, a visible cone and three alert states.
- Art: light and shadow are gameplay, so contrast them strongly; alert state shown by icon, colour and sound.

## Soulslike

- Loop: explore, fight carefully, lose progress on death, recover it.
- Needs: stamina, deliberate attacks with commitment, checkpoints that reset enemies, lock-on camera, boss with phases.
- Traps: hitboxes larger than the weapon, camera in tight corners, difficulty from input lag.
- First prototype: one checkpoint, three enemies, one mini boss with three clear tells.
- Art: enemy wind-ups readable by pose alone; muted world, warm light marks safety.

## Extraction shooter

- Loop: enter, loot, decide when to leave, keep or lose.
- Needs: inventory with risk, extraction points, server authority, persistent stash.
- Traps: very large online scope, cheating with client-side loot, no onboarding.
- First prototype: one small map with loot, one extraction point, bots only.
- Art: loot rarity by shape and colour; extraction visible from distance; sound cues for other players.

## Battle royale

- Loop: land, gear up, survive the shrinking zone.
- Needs: large map streaming, shrinking zone, dedicated servers, spectating.
- Traps: needs many players to work, huge server and anti-cheat cost.
- First prototype: a small offline version with bots and the zone.
- Art: distinct landmarks for calling positions; players readable at long range.
