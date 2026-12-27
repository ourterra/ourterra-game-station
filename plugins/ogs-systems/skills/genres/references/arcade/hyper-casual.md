# Hyper-casual

**Promise:** One finger, instant fun, a smile in ten seconds.  
**Study:** Flappy Bird, Helix Jump  
**Common mixes:** endless runner, merge, idle  
**Engine fit:** Godot, Unity, Defold or a web engine

## Core loop

- Moment: tap, drag or hold at the right time.
- Session: levels of under a minute.
- Long term: many short levels, skins and light progression.

## Build in this order

1. One gesture, one goal, no menu before play.
2. Levels as data so they can be produced quickly.
3. Big satisfying feedback on success.
4. Restart and next level with one tap.
5. Analytics only with consent and a privacy notice.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Time to first action | under 3 s | no tutorial screens |
| Level length | 15 to 60 s | fits a short break |
| New twist | every 5 to 10 levels | keeps interest |
| Failure to retry | under 1 s | no frustration |

## Design rules

- The first level cannot be failed.
- Understandable without text.
- Portrait, one hand, sound optional.
- Test ideas fast and drop the weak ones.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Fun fades after five levels | one trick, no variation | add twists, combine |
| Looks like every other one | generic theme | one memorable visual idea |
| Ads drive users away | interruptions every level | respect pacing; children's apps have strict rules |
| Controls feel loose | drag without smoothing or too much | direct mapping with slight smoothing |

## Data model

- Level or run definition in a few fields.
- Progress and settings.

## Technical notes

- Keep build size small for quick installs.
- Test on several screen ratios and notches.
- Ads and analytics add privacy duties: check before adding any.

## Tests to write first

- A new run starts within the target time.
- One-finger input works on small screens.
- Progress survives closing the app.

## First prototype

Three levels of the core gesture with strong feedback.

**Done when:** Someone who never saw it completes level one without explanation.

## Playtest

- Where first-time players hesitate.
- Levels quit on.
- Whether they replay for fun.

## Art and audio

- Bright, clean shapes; high contrast.
- Juicy success: squash, particles, pitch rising sounds.
- Readable on a small phone outdoors.

## Accessibility

- Left and right handed play.
- Reduced motion.
- No reliance on sound.

## Cost and cut list

- Cheap per level, hard to stand out.
- Cut first: meta progression.

## Station skills

`ogs-systems:input`, `ogs-systems:feel`, `ogs-systems:ui`, `ogs-core:prototype`, `ogs-core:privacy`
