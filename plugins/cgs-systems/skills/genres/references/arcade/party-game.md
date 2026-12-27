# Party game

**Promise:** Everyone laughs, everyone can win, the rules fit in one sentence.  
**Study:** Mario Party, The Jackbox Party Pack  
**Common mixes:** minigames, trivia, social deduction  
**Engine fit:** Godot, Unity or Roblox

## Core loop

- Moment: react, guess or compete for a few seconds.
- Session: several short minigames with a running score.
- Long term: new minigames and custom content.

## Build in this order

1. Player joining screen for gamepads, keyboard split or phones as controllers.
2. Minigame framework: intro, play, results.
3. Scoring that keeps last place in the game.
4. Three very different minigames.
5. Pause and skip for anyone.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Minigame length | 20 to 90 s | energy stays high |
| Rules explanation | under 10 s | no reading fatigue |
| Players | 2 to 8 | plan the upper limit early |
| Comeback bonus | small | everyone stays involved |

## Design rules

- A new player understands within one round.
- Spectators enjoy watching.
- Mix skill, luck and social games.
- Waiting players have something to do.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Confused players | long rules | show controls on screen during play |
| Weak joiner flow | device detection late | lobby with press-to-join |
| One player dominates | pure skill games | variety and handicaps |
| Network chaos | phones as controllers without reconnect | rejoin codes and timeouts |

## Data model

- Minigame: rules, duration, controls, scoring.
- Players: name, colour, device.
- Tournament order and totals.

## Technical notes

- Keep each minigame a separate scene with a common interface.
- For phone controllers use a local server and short join codes; no accounts.
- Handle controller disconnects mid-round.

## Tests to write first

- Each minigame starts and ends with every allowed player count.
- A disconnected controller pauses or removes that player safely.
- Totals equal the sum of the rounds.

## First prototype

Lobby, two minigames, total score.

**Done when:** A group asks to play again.

## Playtest

- Laughs and groans: which games people ask for.
- Questions about rules.
- Time between games.

## Art and audio

- Big readable text for couch distance.
- Player colours plus symbols.
- Loud, cheerful sounds with volume control.

## Accessibility

- One-button modes.
- Symbols as well as colours.
- No rapid flashing.

## Cost and cut list

- Expensive: many small games.
- Cut first: minigame count; keep three great ones.

## Station skills

`cgs-systems:input`, `cgs-systems:multiplayer`, `cgs-systems:ui`, `cgs-systems:audio`, `cgs-core:playtest`
