---
name: start
description: "Start or resume a game: detects the project and picks the next step. Use when unsure where to begin."
argument-hint: "[idea or question]"
---

# Start

Input: $ARGUMENTS

1. Look at the current folder without changing anything. Detect the engine: `project.godot` (Godot), `ProjectSettings/ProjectVersion.txt` (Unity), `*.uproject` (Unreal), `package.json` with `three` or `phaser` (web).
2. Pick the matching path and say which one you picked.

| Situation | Path |
|---|---|
| Empty folder, idea or no idea | `/cgs-core:brief`, then `/cgs-core:init`, then `/cgs-core:plan` |
| "Just make me a game" | `/cgs-core:loop` |
| Existing game without station files | `/cgs-core:adopt` |
| Station project with `design/brief.md` | `/cgs-core:status` and continue |
| A class or a learner | `/cgs-core:teach` |

3. Ask only what you cannot see, at most three questions, with concrete options:
   - Which engine? If undecided, recommend: Godot for 2D, small 3D and learning; web (three.js or Phaser) for instant sharing; Unity for broad mobile and asset ecosystem; Unreal for high-end 3D on desktop.
   - Which platforms first?
   - Own game, teaching or open source release?
4. Check that the engine plugin is installed (`cgs-godot`, `cgs-unity`, `cgs-unreal`, `cgs-web`). If not, give the command: `/plugin install cgs-<engine>@claude-game-station`. For looks add `cgs-graphics`, for mechanics `cgs-systems`, for own assets `cgs-assets`.
5. If tools may be missing, offer `/cgs-core:doctor`.

Keep the first answer short. Do not start building until the person has chosen.
