# Battle royale

**Promise:** Drop in with nothing and be the last one standing.  
**Study:** PUBG, Fortnite  
**Common mixes:** squads, building, hero abilities  
**Engine fit:** Unreal or Unity; not a first project

## Core loop

- Moment: loot, rotate with the zone, fight or hide.
- Session: one match of shrinking play area until one team remains.
- Long term: ranks, cosmetics, seasons.

## Build in this order

1. Start small: 12 to 24 players, small map, bots fill the rest.
2. Drop, loot, shrinking zone with damage.
3. Server-authoritative movement and hits.
4. Spectate after death and fast requeue.
5. Minimap, zone timer and team pings.
6. Bot players for testing and low population.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| First prototype player count | 8 to 16 with bots | netcode cost grows with players |
| Match length | 10 to 20 min | waiting stays acceptable |
| Zone phases | 4 to 6 | escalating pressure |
| Time to first fight | 1 to 2 min | no long empty opening |

## Design rules

- The zone forces encounters; do not let players hide forever.
- Loot must give options quickly; bad luck should not decide the match.
- Death returns the player to a new match quickly.
- Honest scope: this genre needs constant population and operations.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Empty matches | not enough players | smaller matches and bots |
| Lag and cheating | peer to peer or client authority | dedicated servers with validation |
| Boring middle game | map too large | smaller map, more interest points |
| Unaffordable hosting | no capacity plan | measure server cost per match early |

## Data model

- Match: players alive, zone centre and radius per phase.
- Loot tables by area and rarity.

## Technical notes

- Interest management: send each client only what is nearby.
- Replication budget per player; test with simulated clients.
- Matchmaking, accounts and moderation are part of the product.

## Tests to write first

- The next zone is always inside the current one.
- Clients receive only nearby players.
- A full bot match ends with one winner.

## First prototype

8 players and bots on one small island with a shrinking circle.

**Done when:** Players immediately queue again after dying.

## Playtest

- Time alive distribution and where people die.
- Server frame time with full lobbies.
- Queue waiting time.

## Art and audio

- Players stay visible against terrain.
- Zone edge clearly visible and audible.
- Readable loot by rarity.

## Accessibility

- Visual sound indicators and ping system.
- Colour options for zone and teammates.
- Remapping and toggle options.

## Cost and cut list

- Extremely expensive: netcode, servers, content and live operations; not a first project.
- Cut first: map size, player count, vehicles.

## Station skills

`ogs-systems:multiplayer`, `ogs-systems:terrain`, `ogs-systems:ai`, `ogs-systems:ui`, `ogs-core:privacy`
