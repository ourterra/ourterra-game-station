---
name: start
description: "Start or resume a game: detects the project and picks the next step. Use when unsure where to begin."
argument-hint: "[idea or question]"
---

# Start

Input: $ARGUMENTS

1. Look at the current folder without changing anything. Detect the engine: `project.godot` (Godot), `ProjectSettings/ProjectVersion.txt` (Unity), `*.uproject` (Unreal), `game.project` (Defold), `main.lua` using `love.` (LÖVE), `default.project.json` with a `DataModel` tree (Roblox), `Cargo.toml` with `bevy` (Bevy), `pygame` in requirements (pygame), `go.mod` with `ebiten` (Ebitengine), `package.json` with `three`, `phaser` or `pixi.js` (web).
2. Pick the matching path and say which one you picked.

| Situation | Path |
|---|---|
| Empty folder, idea or no idea | `/cgs-core:brief`, then `/cgs-core:init`, then `/cgs-core:plan` |
| "Just make me a game" | `/cgs-core:loop` |
| Existing game without station files | `/cgs-core:adopt` |
| Station project with `design/brief.md` | `/cgs-core:status` and continue |
| A class or a learner | `/cgs-core:teach` |

3. Ask only what you cannot see, at most three questions, with concrete options:
   - Which engine? If undecided, recommend: Godot for 2D, small 3D and learning; web (three.js, Phaser or PixiJS) for instant sharing; Unity for broad mobile and asset ecosystem; Unreal for high-end 3D on desktop. Also covered: Roblox (multiplayer for young players), Defold (small mobile and web games), LÖVE (2D in Lua), pygame (learning Python), Ebitengine (2D in Go), Bevy (Rust).
   - Which platforms first?
   - Own game, teaching or open source release?
4. Check that the engine plugin is installed (`cgs-godot`, `cgs-unity`, `cgs-unreal`, `cgs-web`, `cgs-roblox`, `cgs-defold`, `cgs-love`, `cgs-bevy`, `cgs-pygame`, `cgs-ebitengine`). If not, give the command: `/plugin install cgs-<engine>@claude-game-station`. Install only the engine in use, because every installed skill takes room in the context. For looks add `cgs-graphics`, for mechanics `cgs-systems`, for own assets `cgs-assets`.
5. If tools may be missing, offer `/cgs-core:doctor`.

Keep the first answer short. Do not start building until the person has chosen.
