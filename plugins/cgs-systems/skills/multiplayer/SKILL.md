---
name: multiplayer
description: "Multiplayer: models, server authority, prediction, interpolation, cheating, testing."
argument-hint: "[mode]"
---

# Multiplayer

Arguments: $ARGUMENTS

Decide before writing gameplay code; retrofitting is a rewrite.

| Model | Cost | Fits |
|---|---|---|
| Local or hot seat | none | couch games, classrooms |
| Asynchronous turns | a small backend | puzzle, card, strategy |
| Player hosts (listen server) | relay or port trouble | co-op |
| Dedicated server | hosting and operations | competitive |

| Engine | Tools |
|---|---|
| Godot 4 | `MultiplayerSpawner`, `MultiplayerSynchronizer`, `@rpc`; ENet, or WebSocket and WebRTC (browsers have no ENet) |
| Unity 6 | Netcode for GameObjects (or Netcode for Entities) |
| Unreal 5 | built-in replication and RPCs |
| Web | WebSocket server, for example Colyseus (MIT) |

Rules:

- The server decides; clients send inputs, never results. Validate every message and limit its
  rate.
- Interpolate other players; predict your own and reconcile with the server state.
- Send what changed, at a fixed rate (10-30 per second), quantised.
- No secrets in the client; no personal data beyond what play needs.
- Accounts, chat and children bring legal duties: `cgs-core:privacy` before building them.

Test with two or more instances and simulated latency and packet loss (Unreal net emulation,
Unity Network Simulator, `tc netem` on Linux). Check reconnect and host quit.
