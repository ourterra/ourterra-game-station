# Educational games

**Promise:** Learning happens because the game needs it.  
**Study:** DragonBox, Zoombinis  
**Common mixes:** puzzle, simulation, trivia  
**Engine fit:** a web engine, Godot, Unity or Defold; pygame or LÖVE for coding lessons

## Core loop

- Moment: use the concept to solve a problem in the game.
- Session: one learning objective, practised and checked.
- Long term: objectives build on each other; reflection connects to real life.

## Build in this order

1. A clear learning objective per level.
2. Mechanics that are the concept, not quizzes on top.
3. Immediate, explanatory feedback.
4. Teacher view or summary without personal data.
5. Offline capability for classrooms.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Session | 10 to 20 min | fits a lesson |
| New concept | one at a time | cognitive load |
| Success rate | about 70 to 85 percent | challenge with confidence |

## Design rules

- Write the objective before the mechanic.
- Test with learners and check they can explain it outside the game.
- No ads, no dark patterns, minimal data.
- Follow school data protection rules and involve the data protection officer.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Quiz with decoration | mechanics unrelated to the concept | make the rule itself playable |
| Skill transfer missing | only game tricks learned | varied contexts and reflection questions |
| Classroom friction | accounts and installs | browser or offline build, no login |
| Privacy problems | tracking learners | store nothing personal |

## Data model

- Level: learning objective, task, allowed actions, feedback texts.
- Local progress without personal data.

## Technical notes

- Browser builds run on school devices without installation.
- Export results locally if needed.
- Accessibility from the start: it is often a legal requirement for public bodies.

## Tests to write first

- Each level is solvable with the concepts taught so far.
- Each kind of wrong answer has explanatory feedback.
- The game works offline and sends no data.

## First prototype

One concept, five levels, a short reflection question.

**Done when:** A learner explains the concept in their own words afterwards.

## Playtest

- Where learners guess.
- Time to first success.
- What teachers ask for.

## Art and audio

- Calm, readable, age-appropriate.
- Feedback sounds that are optional.
- Consistent symbols.

## Accessibility

- Text to speech or narration.
- High contrast and large text.
- No time pressure by default.

## Cost and cut list

- Moderate; curriculum work and testing matter most.
- Cut first: meta rewards.

## Station skills

`ogs-systems:ui`, `ogs-systems:saves`, `ogs-core:accessibility`, `ogs-core:privacy`, `ogs-core:localize`
