# Visual novel

**Promise:** Get close to characters and see where my choices lead.  
**Study:** Steins;Gate, Doki Doki Literature Club  
**Common mixes:** dating sim, mystery, management  
**Engine fit:** Godot, Unity or a web build; Ren'Py (outside the Station) is built for this

## Core loop

- Moment: read a line, sometimes choose.
- Session: a few scenes with a branch point.
- Long term: several routes and endings with a flowchart.

## Build in this order

1. Script engine (Ren'Py, or Ink in a custom scene).
2. Character sprites with expressions and backgrounds.
3. Save and load anywhere, rollback, text log, skip seen text.
4. Choice and flag system.
5. Gallery and flowchart of unlocked routes.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Text speed | adjustable, instant option | reading speeds differ |
| Choices | every 5 to 10 min | agency without breaking flow |
| Endings | 3 to 6 for a short game | replay reason |

## Design rules

- Distinct voices for each character.
- Routes reveal different sides of the story.
- Save and rollback are essential.
- Pace with music and silence.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Replay tedium | no skip for seen text | skip and jump to choices |
| Confusing branches | hidden flags | flowchart and clear consequences |
| Lifeless scenes | static sprites | expressions, small movements, sound |
| Text overflow | long lines in other languages | layout for long text |

## Data model

- Script lines with stable ids, speaker, expression, background.
- Choices, flags and endings.
- Save slots and a text log.

## Technical notes

- Check every branch reaches an ending.
- Stable IDs per line for translation and voice.
- Saves survive script updates.

## Tests to write first

- Every branch reaches an ending.
- Skip and rollback restore the correct state.
- No line id is missing in any language.

## First prototype

Three scenes, two characters, one branch to two short endings.

**Done when:** A reader wants to see the other ending.

## Playtest

- Where readers stop.
- Choice distribution.
- Skipped lines.

## Art and audio

- Consistent character art with a set of expressions.
- Music themes per character or mood.
- UI that never covers faces.

## Accessibility

- Text size, contrast, dyslexia-friendly font option.
- Screen reader or voice support where possible.
- Content warnings and toggles.

## Cost and cut list

- Expensive: writing and character art.
- Cut first: number of routes.

## Station skills

`ogs-systems:dialogue`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-core:narrative`, `ogs-core:localize`
