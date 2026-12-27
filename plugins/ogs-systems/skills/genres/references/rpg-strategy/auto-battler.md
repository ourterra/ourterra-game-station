# Auto-battler

**Promise:** My team composition wins without my hands.  
**Study:** Super Auto Pets, Teamfight Tactics  
**Common mixes:** deckbuilder, roguelite, collecting  
**Engine fit:** any 2D module; keep the combat core free of engine code

## Core loop

- Moment: buy, place and combine units in the shop.
- Session: a run of rounds against other teams.
- Long term: learn synergies and new unit sets.

## Build in this order

1. Shop with rerolls and gold.
2. Bench and board placement.
3. Automatic combat with deterministic rules.
4. Synergy bonuses by traits.
5. Combining duplicates into stronger units.
6. Asynchronous opponents from saved teams.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Shop size | 3 to 5 units | quick decisions |
| Gold per turn | fixed early | comparable choices |
| Combat length | 10 to 30 s | watchable |
| Units in set | 20 to 40 | synergies without overload |

## Design rules

- Combat is readable enough to learn from.
- Luck shapes options, decisions win.
- No unit is useless.
- Show why the team lost.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Confusing combat | too much at once | slow key events, combat log |
| One composition wins | strong synergy | balance from win-rate data |
| Matchmaking needs players | live PvP | asynchronous ghost teams |
| Non-reproducible fights | randomness in combat | seeded deterministic combat |

## Data model

- Unit: cost, stats, traits, ability.
- Team snapshot.
- Combat log.

## Technical notes

- Combat as a pure simulation from two team descriptions and a seed.
- Simulate thousands of fights to balance.
- Server stores ghost teams without personal data.

## Tests to write first

- The same teams and seed give the same result.
- Every fight ends, stalemates included.
- Shop odds match the table over many rolls.

## First prototype

Eight units, two synergies, five rounds against preset teams.

**Done when:** A player builds toward a synergy on purpose.

## Playtest

- Units never bought.
- Win rate by composition.
- Run completion.

## Art and audio

- Distinct units and clear synergy icons.
- Short attack effects.
- Readable numbers.

## Accessibility

- Combat speed and pause.
- Tooltips and text size.
- Colour-independent traits.

## Cost and cut list

- Moderate: many small units.
- Cut first: live PvP.

## Station skills

`ogs-systems:patterns`, `ogs-systems:ui`, `ogs-systems:ai`, `ogs-systems:multiplayer`, `ogs-core:balance`
