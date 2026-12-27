# Extraction shooter

**Promise:** Risk what I carry to bring home something better.  
**Study:** Escape from Tarkov, Hunt: Showdown  
**Common mixes:** survival, looter, PvE or PvP  
**Engine fit:** Unreal or Unity with dedicated servers

## Core loop

- Moment: move carefully, listen, loot, decide to fight or avoid.
- Session: enter a map, gather loot and reach an extraction point before time runs out.
- Long term: stash, gear progression, quests; losing gear is real.

## Build in this order

1. Raid flow: loadout, enter, loot, extract or die, results.
2. Persistent stash and inventory with server-side authority.
3. Loot tables by location and risk.
4. AI enemies first; player-versus-player later.
5. Extraction points with timers and signals.
6. Sound-rich movement and weapons.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Raid length | 15 to 30 min | tension that ends |
| Players per raid | start with 4 to 8 | small servers are affordable |
| Extraction wait | 7 to 10 s | a last moment of risk |
| Loot value curve | rare items in risky places | choices matter |

## Design rules

- Losing must feel earned; no invisible causes.
- There is always a low-risk way to rebuild.
- Information is power: sound, traces and flares.
- Start PvE; PvP multiplies cheating and netcode cost.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| New players quit after losing everything | no safety net | insurance, free basic kit |
| Cheaters ruin economy | client authority | server owns loot, inventory and hits |
| Duplication exploits | non-atomic saves | transactions and audits for inventory changes |
| Empty maps | too large for player count | smaller maps or AI density |

## Data model

- Stash, raid loadout and found loot with unique item ids.
- Raid result: extracted, died or timed out.

## Technical notes

- Authoritative dedicated servers and a database are required; plan hosting cost.
- Atomic inventory transactions and logs.
- Player accounts mean personal data: check privacy rules before launch.

## Tests to write first

- No action sequence duplicates an item, including disconnects.
- Dying removes exactly the raid loadout.
- The client cannot add items the server did not spawn.

## First prototype

Offline raid against AI with a stash saved between raids.

**Done when:** A player hesitates whether to loot one more building.

## Playtest

- Survival rate and average loot value.
- Deaths near extraction.
- Where players spend time.

## Art and audio

- Readable loot and extraction signals.
- Audio design is a core system: footsteps by surface and distance.
- Maps with landmarks for calling positions.

## Accessibility

- Sound direction indicators.
- Adjustable text size in inventory.
- PvE-only mode.

## Cost and cut list

- Very expensive: servers, anti-cheat, economy balance; a small team should stay PvE.
- Cut first: PvP and trading.

## Station skills

`cgs-systems:multiplayer`, `cgs-systems:saves`, `cgs-systems:ui`, `cgs-systems:audio`, `cgs-core:privacy`
