# Simulation, sport, building and serious games

## Tycoon and management

- Loop: invest, operate, earn, expand.
- Needs: economy as data tables, tick-based simulation, clear numbers, save with history.
- Traps: inflation that makes numbers meaningless, waiting without choices.
- First prototype: a spreadsheet of the economy, then one business with two decisions.
- Art: isometric or top-down with readable states (busy, broken, idle); charts in the same palette.

## City builder

- Loop: place, connect, watch needs, expand.
- Needs: grid placement with preview, resource flows, population needs, overlays.
- Traps: simulation nobody can read, performance with many agents.
- First prototype: houses, one workplace, one need that limits growth.
- Art: modular building kit with growth levels; overlays readable without the 3D underneath.

## Automation and factory

- Loop: mine, move, process, optimise.
- Needs: deterministic tick simulation, belts and inserters or pipes, recipes as data, build tools.
- Traps: simulating every item as an object, ugly spaghetti with no tools to fix it.
- First prototype: one resource, one machine, one output chain.
- Art: flow direction visible on every part; items as small distinct icons.

## Farming and life sim

- Loop: plan the day, work, sell, improve, talk.
- Needs: calendar, growth timers, inventory, shop, relationships, saving.
- Traps: chores without choices, days too long or too short.
- First prototype: one crop, one shop, one villager, three in-game days.
- Art: warm palette with seasonal variants; growth stages clearly different.

## Survival and crafting

- Loop: gather, craft, build, survive the night.
- Needs: inventory, recipes as data, resource respawn, needs meters, building placement, world saving.
- Traps: chores without goals, menus that interrupt every action, saves that grow without end.
- First prototype: gather three resources, craft one tool that changes gathering.
- Art: gatherable things stand out from scenery; night changes light, not readability.

## Sandbox building

- Loop: collect blocks, build, share.
- Needs: placement and removal with preview, chunked world or object limits, undo, saving.
- Traps: unlimited memory growth, building tools that fight the player.
- First prototype: ten block types on a small world with save and load.
- Art: blocks that tile well; consistent scale; one clear selection highlight.

## Life and dating simulation

- Loop: spend time, build relationships and skills, see outcomes.
- Needs: schedule, stats, events with conditions, dialogue.
- Traps: stat grinding, characters without their own goals, content for adults shown to young players.
- First prototype: one week, two characters, five events.
- Art: expressive portraits; calendar and stats readable at a glance.

## Racing

- Loop: accelerate, take the line, overtake, finish.
- Needs: one vehicle model (arcade or simulation), track, checkpoints and laps, speed camera, opponents on racing lines.
- Traps: cars flipping on small bumps, camera lag that causes nausea, obvious rubber-banding.
- First prototype: one oval and a car that is fun to drift.
- Art: track edges and braking markers high in contrast; speed from roadside objects, lines and field of view.

## Kart racing

- Loop: race, drift, use items, recover.
- Needs: drift boost, items as data, wide forgiving tracks, position-based item odds, split screen if local.
- Traps: items that decide every race, unreadable hazards.
- First prototype: one track, drift boost and two items.
- Art: bright saturated palette, exaggerated effects for boost, items readable from behind.

## Vehicle and flight simulator

- Loop: prepare, operate, complete the mission.
- Needs: physics model with fixed step, instruments, controller and keyboard mapping, tutorials.
- Traps: realism without feedback, unlabelled controls, no rebinding.
- First prototype: take off, turn, land, with one instrument panel.
- Art: instruments legible at small size; horizon and runway readable in all weather.

## Sports

- Loop: position, act with timing, score.
- Needs: ball or puck physics, simple team AI, camera that shows the play.
- Traps: real team and player names without a licence.
- First prototype: one-on-one with one move that scores.
- Art: team colours distinct also for colour-blind players; ball always visible with a shadow.

## Sports management

- Loop: pick the squad, set tactics, watch or simulate, develop players.
- Needs: player data, match simulation, calendar, transfer rules.
- Traps: real names and logos without a licence, results that feel random.
- First prototype: one league of fictional teams with a text match report.
- Art: tables and cards with clear hierarchy; a simple pitch view for tactics.

## Fishing

- Loop: choose a spot, cast, hook, reel, sell or collect.
- Needs: fish table by place and time, tension mini game, collection log.
- Traps: pure waiting, identical catches.
- First prototype: one pond, five fish, one tension mechanic.
- Art: calm water with a readable bite signal by motion and sound.

## Cooking and time management

- Loop: take orders, prepare, serve, keep the queue.
- Needs: task queue, stations, timers, combo scoring, difficulty by level.
- Traps: too many taps per order, timers that only punish.
- First prototype: two dishes, three stations, one rush.
- Art: order cards as icons; station states visible from across the screen.

## Educational games

- Loop: meet a situation, decide, get an explanation, try again.
- Needs: learning goal per level, feedback that explains why, progress a teacher can see without collecting more data than needed.
- Traps: a quiz with a game painted over it; speed rewarded where understanding matters.
- First prototype: the learning goal as a mechanic, tested with two learners. See `/cgs-core:teach` and `/cgs-core:privacy` for school use.
- Art: clarity before decoration; diagrams and animation show the concept; avoid reading load in the key moment.

## Serious simulation and training

- Loop: perform a procedure, receive assessment, repeat.
- Needs: procedure steps as data, scoring the instructor can inspect, debrief with replay or log.
- Traps: unverified subject content, grading that rewards memorised clicks.
- First prototype: one procedure with a subject expert checking every step.
- Art: realistic where recognition matters, simple elsewhere; labels match the real equipment.

## Cooperative online game

- Loop: coordinate roles, overcome a shared problem, progress together.
- Needs: authority model, reconnect, pings or emotes, roles that need each other.
- Traps: one player can do everything, no solo or bot fallback.
- First prototype: two players, one puzzle that needs both, on a local network.
- Art: player identity by colour and shape; shared goals marked in world space.
