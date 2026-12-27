# Cooperative online game

**Promise:** We solve it together and remember the story of how.  
**Study:** It Takes Two, Deep Rock Galactic  
**Common mixes:** survival, puzzle, action  
**Engine fit:** Unity, Unreal, Godot or Roblox

## Core loop

- Moment: communicate, help, combine abilities.
- Session: complete a mission together.
- Long term: progression, harder missions, friends return.

## Build in this order

1. Invite or join codes with host or server.
2. Roles or abilities that complement each other.
3. Revive and help mechanics.
4. Ping and voice or emotes.
5. Drop-in, drop-out and reconnect.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Players | 2 to 4 | coordination without chaos |
| Session length | 20 to 40 min | fits an evening |
| Revive window | 20 to 30 s | help matters |

## Design rules

- Some goals require both or all players.
- Help is rewarded, failure is shared gently.
- One player leaving does not ruin it.
- Test with two real clients from the first week.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Desync and lag | late networking | design network authority first |
| One player does everything | roles overlap | tasks that need two |
| Host quits and all lose | no migration or saves | checkpoints saved by all or dedicated server |
| Toxic strangers | open chat | friend-only by default, mute and report |

## Data model

- Replicated state and the owner of each object.
- Player slots.
- Checkpoint save.

## Technical notes

- Host-authoritative peer hosting or dedicated server; decide early.
- Replicate only what matters and interpolate.
- Simulate latency and packet loss in tests.

## Tests to write first

- Two real clients finish the mission with added latency.
- Reconnecting restores the player's state.
- The mission survives one player leaving.

## First prototype

Two players, one door needing both, one shared objective.

**Done when:** Two players coordinate without being told how.

## Playtest

- Communication moments.
- Disconnects and rejoin success.
- Idle players.

## Art and audio

- Clear player identification.
- Ping markers and audio cues.
- Readable status of teammates.

## Accessibility

- Text chat or pings for players without voice.
- Subtitles for voice barks.
- Colour-independent player marks.

## Cost and cut list

- High: networking and testing multiply everything.
- Cut first: player count, strangers matchmaking.

## Station skills

`ogs-systems:multiplayer`, `ogs-systems:ui`, `ogs-systems:saves`, `ogs-systems:audio`, `ogs-core:privacy`
