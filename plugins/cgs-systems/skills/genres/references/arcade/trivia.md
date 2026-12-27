# Trivia and quiz

**Promise:** Show what I know and learn something surprising.  
**Study:** Trivial Pursuit, Kahoot!  
**Common mixes:** party game, educational, team modes  
**Engine fit:** a web engine, Godot or Unity; Roblox for social rounds

## Core loop

- Moment: read a question and choose an answer under light pressure.
- Session: a round of ten questions with a score.
- Long term: new question packs, categories and challenges.

## Build in this order

1. Question data with answer options, correct answer, explanation and source.
2. Round flow with timer option, reveal and explanation.
3. Local multiplayer with buzzers or turns.
4. Import format so teachers or friends add packs.
5. Review of wrong answers at the end.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Round length | 8 to 12 questions | quick and complete |
| Answer time | 15 to 30 s or off | thinking without stress |
| Options | 3 or 4 | plausible but clear |
| Difficulty mix | mostly medium, a few hard | success and challenge |

## Design rules

- Every answer is checked against a source and dated.
- Explanations teach, not only score.
- Questions that age are reviewed regularly.
- Speed bonuses are optional in learning settings.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Wrong answers in the data | unchecked content | review and report button |
| Guessable by wording | longest option is always right | similar length options |
| Repeats | small pool | shuffle without repetition per player |
| Copyright or privacy problems | copied questions, stored names | own content, no personal data |

## Data model

- Question: text, options, correct answer, explanation, source, review date.
- Round settings and scores.

## Technical notes

- Store packs as JSON or CSV with validation on load.
- For live rooms, the server holds the correct answer.
- Keep localisation keys separate from logic.

## Tests to write first

- Every question has exactly one correct option.
- Scoring still matches after shuffling options.
- Online clients do not receive the answer before the timer ends.

## First prototype

Ten questions from a file, one player, score and review.

**Done when:** Players ask for another round.

## Playtest

- Questions most often wrong or skipped.
- Time used per question.
- Whether explanations are read.

## Art and audio

- Large text and clear selected state.
- Calm timer visuals.
- Distinct sounds for right and wrong, muted option.

## Accessibility

- Timer off mode.
- Screen reader support.
- Not colour-only right and wrong marks.

## Cost and cut list

- Cheap code, content work dominates.
- Cut first: online multiplayer.

## Station skills

`cgs-systems:ui`, `cgs-systems:dialogue`, `cgs-systems:saves`, `cgs-core:localize`, `cgs-core:privacy`
