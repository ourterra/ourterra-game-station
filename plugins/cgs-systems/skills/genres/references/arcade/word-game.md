# Word game

**Promise:** A clever word I found myself.  
**Study:** Wordle, Scrabble  
**Common mixes:** daily challenge, roguelite, puzzle  
**Engine fit:** a web engine, Godot, Unity or Defold

## Core loop

- Moment: form or guess a word from letters.
- Session: solve today's puzzle or a short round.
- Long term: streaks, statistics, sharing results without spoilers.

## Build in this order

1. Word list with a licence that allows use; separate answer and allowed lists.
2. Input with on-screen keyboard and hardware keyboard.
3. Feedback that shows progress clearly.
4. Daily puzzle by date seed, offline capable.
5. Statistics and spoiler-free share text.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Answer length | 4 to 7 letters | short and solvable |
| Attempts | 5 to 7 | tense but fair |
| Answer list | common words only | no obscure frustration |
| Reveal animation | under 1.5 s | suspense without waiting |

## Design rules

- Accept valid words generously, choose answers conservatively.
- Every language needs its own list and rules.
- Filter offensive words from answers.
- Never require an account to play.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Valid word rejected | incomplete allowed list | a large allowed list and reports |
| Obscure answers | list not curated | frequency filter and manual review |
| Non-English text breaks | accents and casing | Unicode normalisation and locale rules |
| List licence problem | scraped dictionary | use openly licensed lists and record them |

## Data model

- Word list per language, with its licence and version.
- Puzzle: letters or grid, accepted words.
- Streak and statistics.

## Technical notes

- Compare normalised strings; test accents and special letters.
- Date seeds must use one time rule everywhere.
- Keep lists compressed and loaded once.

## Tests to write first

- Every puzzle is solvable with the word list.
- Special letters work in every supported language.
- The daily puzzle is the same for everyone under the date rule.

## First prototype

One daily word, keyboard, feedback and statistics.

**Done when:** A player comes back the next day.

## Playtest

- Solve rate per day.
- Rejected inputs.
- Share button use.

## Art and audio

- Large readable letters, high contrast.
- Feedback by colour and symbol.
- Small celebratory sounds.

## Accessibility

- Colour-blind mode with symbols.
- Screen reader announcements for results.
- Adjustable text size.

## Cost and cut list

- Cheap; the word lists are the real work.
- Cut first: multiple modes.

## Station skills

`cgs-systems:ui`, `cgs-systems:input`, `cgs-systems:saves`, `cgs-core:localize`, `cgs-core:licenses`
