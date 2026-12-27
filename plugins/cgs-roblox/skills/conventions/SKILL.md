---
name: conventions
description: Roblox and Luau conventions, client-server security and Rojo layout. Use when writing or reviewing Roblox code.
---

# Roblox conventions

Project conventions win over these.

## Where code goes (Rojo starter)

- `src/shared` to ReplicatedStorage: modules both sides use. Keep rules free of Roblox APIs for tests.
- `src/server` to ServerScriptService: `*.server.luau`. Clients cannot read it.
- `src/client` to StarterPlayerScripts: `*.client.luau`, input and interface.
- `*.luau` without a suffix is a ModuleScript. Keep `.luaurc` with `"languageMode": "strict"`: only strict files are checked for wrong API names.

## Security: the client is not trusted

- The server owns money, score, health, inventory and unlocks. Clients ask; the server decides.
- In every `OnServerEvent` handler check the type and range of each argument, that the player may do it now, and limit how often.
- Never send the server a price, damage number or target position it could compute itself.
- Never call `RemoteFunction:InvokeClient` from the server.
- A player's client controls their own character, so positions can be faked. Check speed and distance for anything that matters.

## Data

- `DataStoreService` only on the server. Wrap every call in `pcall`; write with `UpdateAsync`.
- Save on `PlayerRemoving` and in `game:BindToClose`. A failed load must never overwrite a save.
- Store only what the game needs; no personal data.

## Performance and phones

- Most players use phones: test on one. Keep interface sizes in scale with a text size limit.
- Anchor what does not move. Do per-frame work only for what is near or visible.
- Events and attributes instead of polling loops. Destroy what is gone and disconnect connections.
- `StreamingEnabled` means parts may not exist on the client yet: use `WaitForChild`.

## Rojo and Studio together

The files are the source of truth. Use the Studio tools to playtest, read output, inspect and build things Rojo does not manage (maps, models). Do not edit synced scripts in Studio: the next sync overwrites them.
