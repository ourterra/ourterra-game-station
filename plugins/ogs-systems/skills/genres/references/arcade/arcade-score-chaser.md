# Arcade score chaser

**Promise:** Easy to learn, and my high score keeps growing.  
**Study:** Pac-Man, Downwell  
**Common mixes:** roguelite, puzzle, twin-stick  
**Engine fit:** any 2D module (Godot, LÖVE, pygame, Defold, Ebitengine, Phaser or PixiJS)

## Core loop

- Moment: take a risk for points or play safe.
- Session: one run, a score and a place on the board.
- Long term: mastery of patterns, combos and daily challenges.

## Build in this order

1. One clear mechanic with a risk and reward choice.
2. Score with multipliers that reward skilful play.
3. Waves or rising speed to end every run.
4. High score table saved locally; online only with a privacy plan.
5. Quick restart and short tutorial on screen.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Run length for a beginner | 30 to 90 s | quick learning |
| Run length for an expert | 5 to 10 min | room for mastery |
| Multiplier decay | 2 to 4 s | keeps the player active |
| Lives | 1 to 3 | stakes without frustration |

## Design rules

- Scoring rewards the fun behaviour, not waiting.
- The goal is understood in five seconds.
- Show why the run ended.
- Daily seed gives everyone the same challenge.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Optimal play is boring | safe exploit scores most | reward risk, punish waiting |
| Scores are meaningless | huge random numbers | readable scoring and breakdown |
| Leaderboard cheating | client sends the score | server checks or local boards only |
| One strategy only | no variation | enemy types that force change |

## Data model

- Run: score, multiplier, lives, elapsed time.
- Difficulty table by elapsed time.
- High score table.

## Technical notes

- Fixed step and seeded randomness for fair daily runs.
- Store scores with version so rule changes reset boards.
- Children and personal data need care before adding accounts.

## Tests to write first

- A score event adds its table value times the multiplier.
- The multiplier resets on the defined failure.
- The high score survives a restart.

## First prototype

One screen, one mechanic, score and restart.

**Done when:** Two people compete for the best score on one device.

## Playtest

- First run length and whether they understood the goal.
- Which behaviour scores most and whether it is fun.
- Restart count.

## Art and audio

- Strong, simple shapes and a limited palette.
- Feedback for every point: pop, sound, number.
- Screen shake only for big moments.

## Accessibility

- Practice mode and slower speed.
- Remappable single button.
- Colour-independent warnings.

## Cost and cut list

- Cheap: a strong candidate for a first game.
- Cut first: online features.

## Station skills

`ogs-systems:feel`, `ogs-systems:ui`, `ogs-systems:audio`, `ogs-systems:saves`, `ogs-core:privacy`
