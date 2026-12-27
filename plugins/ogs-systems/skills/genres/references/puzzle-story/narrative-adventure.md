# Narrative and adventure

**Promise:** My choices and curiosity shape a story that stays with me.  
**Study:** Firewatch, Life is Strange  
**Common mixes:** walking simulator, puzzle, visual novel  
**Engine fit:** Godot, Unity or Unreal; a web build for text-heavy stories

## Core loop

- Moment: explore, talk, choose.
- Session: a chapter with a question and a turn.
- Long term: characters change; consequences come back later.

## Build in this order

1. Dialogue system with choices and variables (Ink or Yarn).
2. Interaction system with clear prompts.
3. Story state saved at any point.
4. Journal or recap for returning players.
5. Camera and staging for conversations.
6. Branch testing tool that jumps to any node.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Choice options | 2 to 4 | meaningful and readable |
| Line length | under 2 lines on screen | comfortable reading |
| Autosave | at each scene change | no lost progress |
| Chapter length | 20 to 40 min | a natural break |

## Design rules

- Every choice says something about the character.
- Consequences are visible, even small ones.
- Branches merge to keep scope finite.
- Show, then tell.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Exploding content | too many branches | branch and merge, state flags |
| Choices feel fake | no visible effect | callbacks in later lines |
| Broken states | untested branches | automated traversal of all paths |
| Text walls | no pacing | short lines and interaction between them |

## Data model

- Scenes, interactables and conditions.
- Story flags and relationship values.
- Dialogue files with stable line ids.

## Technical notes

- Keep script files separate from code, with stable line identifiers for translation.
- Automated test walks every branch and reports dead ends.
- Version saves when script changes.

## Tests to write first

- Every ending is reachable.
- No flag combination leaves the story without a next step.
- Every dialogue id exists in every language.

## First prototype

One scene, two characters, two choices with a visible consequence.

**Done when:** A tester asks what happens if they choose differently.

## Playtest

- Where players skip text.
- Choices most taken and regretted.
- Confusion about goals.

## Art and audio

- Expressive character poses or portraits.
- Ambient sound sells places.
- Readable subtitles with speaker names.

## Accessibility

- Text size, speed and dialogue log.
- Full subtitles with sound descriptions.
- Content warnings for heavy themes.

## Cost and cut list

- Expensive: writing, voice and unique art.
- Cut first: voice acting, side branches.

## Station skills

`ogs-systems:dialogue`, `ogs-systems:saves`, `ogs-systems:ui`, `ogs-core:narrative`, `ogs-core:localize`
