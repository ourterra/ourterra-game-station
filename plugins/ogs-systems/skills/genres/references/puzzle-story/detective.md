# Detective and deduction

**Promise:** I reasoned it out and can prove it.  
**Study:** Return of the Obra Dinn, The Case of the Golden Idol  
**Common mixes:** narrative, puzzle, horror  
**Engine fit:** a web engine, Godot or Unity

## Core loop

- Moment: examine evidence and form a hypothesis.
- Session: solve one case or fill in several facts.
- Long term: cases connect into a larger truth.

## Build in this order

1. Evidence collection with searchable notes.
2. Deduction board: assign names, causes or order.
3. Confirmation in groups to prevent guessing.
4. Testimony and timeline views.
5. Case data with solution checks.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Confirmation group size | 3 correct facts at once | stops brute force |
| Clues per conclusion | at least 2 | fair and redundant |
| Case length | 20 to 60 min | one satisfying arc |

## Design rules

- Every solution is provable from shown evidence.
- Players write conclusions, not pick the only option.
- Red herrings have explanations.
- Let players revisit everything.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Guessing | instant confirmation per fact | confirm in batches |
| Leaps of logic | missing clue | second clue path |
| Overwhelming notes | no organisation | tags, links, summaries |
| Forgotten facts | no recall tool | searchable journal |

## Data model

- Case: facts, sources, suspects, true solution.
- Notebook entries and deductions.

## Technical notes

- Represent facts and their required evidence as data; test that each is derivable.
- Save the player's board state.
- Localisation affects puzzles with wordplay: design for it.

## Tests to write first

- The solution follows from discoverable facts only.
- No required clue can be missed for good.
- A wrong accusation does not reveal the answer.

## First prototype

One scene, five clues, one three-part conclusion.

**Done when:** A tester explains their reasoning correctly.

## Playtest

- Wrong deductions and why.
- Clues never opened.
- Time stuck.

## Art and audio

- Clear, readable evidence close-ups.
- Portraits distinct at small size.
- Quiet, tense audio.

## Accessibility

- Text transcripts for all clues.
- Zoom and font size.
- No colour-only identification of suspects.

## Cost and cut list

- Expensive: writing and consistency checking.
- Cut first: case count.

## Station skills

`ogs-systems:ui`, `ogs-systems:dialogue`, `ogs-systems:saves`, `ogs-core:narrative`
