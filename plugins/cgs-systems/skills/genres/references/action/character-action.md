# Character action (hack and slash)

**Promise:** I control a skilled fighter who can turn any crowd into a stylish dance.  
**Study:** Devil May Cry, Bayonetta  
**Common mixes:** platforming sections, boss fights, scoring and ranks  
**Engine fit:** Unreal, Unity or Godot

## Core loop

- Moment: attack, cancel into the next move, dodge, launch, finish.
- Session: clear arenas and get a rank for variety and safety.
- Long term: unlock moves and weapons, replay stages for higher ranks and difficulties.

## Build in this order

1. Move state machine with startup, active and recovery frames and clear cancel windows.
2. Input buffering so strings come out reliably.
3. Lock-on and a camera that keeps threats in view.
4. Enemy attack tokens: only a few enemies attack at once, others circle.
5. Hit reactions: stagger, launch, knockdown, with hit pause and camera shake.
6. Style meter or rank that rewards variety and avoiding damage.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Input buffer | 0.15 to 0.25 s | strings survive early presses |
| Hit pause light hit | 0.03 to 0.06 s | weight without sluggishness |
| Hit pause heavy hit | 0.08 to 0.15 s | finishers feel strong |
| Attack tokens | 2 to 3 | crowds look busy but stay fair |
| Dodge window | 0.2 s invulnerable | rewards reading attacks |

## Design rules

- Every move has a purpose: fast, wide, launcher, gap closer or guard breaker.
- Reward mixing moves; repeating one string gives less style.
- Dodging can cancel most recoveries, so the player is never stuck.
- Enemies telegraph clearly even in crowds.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Button mashing wins | enemies never punish | guarding or armoured enemies that demand specific moves |
| Camera loses the threat behind | no off-screen warning | indicators and audio cues, limit attacks from behind |
| Combos drop randomly | timing windows too strict or frame-rate dependent | fixed step, buffering, visible windows in debug |
| Fights blur together | same enemies every arena | introduce one new enemy behaviour per chapter |

## Data model

- Move: startup, active, recovery, cancel list, hitboxes, hit reaction.
- Combat director: attack tokens and waiting enemies.

## Technical notes

- Define moves as data (frames, hitboxes, cancel targets) so designers tune without code.
- Run combat at a fixed step independent of rendering.
- Profile particle and light counts in the busiest fight.

## Tests to write first

- Cancels happen only inside their windows.
- Never more attacking enemies than tokens.
- A buffered input fires on the first legal frame.

## First prototype

One fighter, a three-hit string, a launcher, a dodge and two enemy types.

**Done when:** A player invents a sequence you did not plan and repeats it on purpose.

## Playtest

- Which moves are never used.
- Damage from off screen or during recovery that felt unfair.
- How fast players learn the launcher and follow-up.

## Art and audio

- Strong anticipation poses and readable weapon trails.
- Effects that vanish fast so the next enemy stays visible.
- Layered hit sounds that change with strength.

## Accessibility

- Auto-combo and auto-dodge options.
- Reduced flashes, shake and camera motion.
- Slow-motion assist for timing.

## Cost and cut list

- Expensive: animation is the game; budget it first.
- Cut first: extra weapons and stages; keep move quality.

## Station skills

`cgs-systems:feel`, `cgs-systems:animation`, `cgs-systems:ai`, `cgs-systems:input`, `cgs-systems:vfx`
