# Interactive fiction

**Promise:** Words alone create a world I can act in.  
**Study:** Zork, 80 Days  
**Common mixes:** management, mystery, education  
**Engine fit:** a web build; Ink or Twine (outside the Station) for writing

## Core loop

- Moment: read and choose or type.
- Session: a journey with a goal and resources.
- Long term: many paths and replays that reveal new content.

## Build in this order

1. Ink or Twine story with variables.
2. Compact stats that change options.
3. Autosave and several save slots.
4. Story map for testing.
5. Readable responsive layout for web and mobile.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Passage length | 50 to 150 words | keeps momentum |
| Choices | 2 to 4 | real differences |
| Stats | 3 to 5 | visible consequences |

## Design rules

- Every passage ends with something to decide or discover.
- Conditions change text, not just doors.
- Failure continues the story in a new way.
- Respect the reader: no forced repetition.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Dead ends | untested conditions | automated random playthroughs |
| Meaningless stats | rarely checked | use them often and show it |
| Overwhelming start | too much lore | begin with action |
| Lost progress on web | storage cleared | export save option |

## Data model

- Passages with links, conditions and variables.
- State: variables, visited passages, history.

## Technical notes

- Simulate thousands of random runs to find dead ends and unreachable text.
- Separate content from presentation.
- Count words per branch to balance routes.

## Tests to write first

- No link points to a missing passage.
- No variable is read before it is set.
- Automated playthroughs reach every ending.

## First prototype

One short journey with two stats and three endings.

**Done when:** A reader replays to take another path.

## Playtest

- Branches never taken.
- Where readers close the page.
- Which endings are reached.

## Art and audio

- Typography, spacing and a few images carry the mood.
- Optional ambient sound.
- Choices styled clearly as buttons.

## Accessibility

- Screen reader friendly markup.
- Font size and contrast options.
- No timed choices by default.

## Cost and cut list

- Cheap technology, writing is everything.
- Cut first: branches that do not change anything.

## Station skills

`cgs-systems:dialogue`, `cgs-systems:saves`, `cgs-systems:ui`, `cgs-core:narrative`
