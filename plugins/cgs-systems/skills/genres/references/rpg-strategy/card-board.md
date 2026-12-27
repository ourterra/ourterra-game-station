# Card and board games

**Promise:** A familiar table game, clear and fair on screen.  
**Study:** Carcassonne, Hearthstone  
**Common mixes:** deckbuilder, party, educational  
**Engine fit:** a web engine, Godot or Unity

## Core loop

- Moment: pick a card or piece and place it.
- Session: one game with friends or computer.
- Long term: statistics, variants and ranked play.

## Build in this order

1. Rules engine as pure logic with legal move generation.
2. Drag or tap interface with valid targets highlighted.
3. Computer opponents with difficulty levels.
4. Undo where rules allow.
5. Online play with server authority if needed.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Turn time online | 30 to 90 s | respectful pace |
| Animation per action | under 0.5 s | no waiting |
| AI difficulty levels | 3 | beginner to strong |

## Design rules

- The rules engine is tested against the rulebook.
- Hidden information stays on the server.
- Show what changed since the player's turn.
- Teach rules inside the game.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Rules bugs | logic mixed with UI | tested rules core |
| Cheating | hidden cards sent to clients | server holds hidden state |
| Small touch targets | many cards | zoom on hold |
| Legal problems | copied names and art | original names, art and rulebook text, or a licence |

## Data model

- Game state: zones, cards or pieces, active player, phase.
- Move list and legal move generator.

## Technical notes

- Deterministic shuffle with seeds.
- Monte Carlo tree search works for many board games.
- Reconnect support for online matches.

## Tests to write first

- Rulebook example positions give the expected legal moves.
- A saved state restores the same game.
- A player's view never contains hidden cards.

## First prototype

Rules engine plus one screen with hot-seat play.

**Done when:** Two people play a full game without asking the rules.

## Playtest

- Illegal move attempts.
- Turn time.
- Abandoned games.

## Art and audio

- Large readable cards and pieces.
- Tactile sounds.
- Colour and symbol for suits or teams.

## Accessibility

- Text size and zoom.
- Screen reader for cards where possible.
- No time limit option offline.

## Cost and cut list

- Cheap to prototype; online adds servers.
- Cut first: animations and variants.

## Station skills

`cgs-systems:ui`, `cgs-systems:patterns`, `cgs-systems:ai`, `cgs-systems:multiplayer`, `cgs-core:licenses`
