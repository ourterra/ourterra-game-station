# Architecture

## Pieces

```
marketplace.json
 ├─ ogs-core      skills (workflow) · hooks · project templates · code-reviewer
 ├─ ogs-team      20 role agents · /ogs-team:team
 ├─ ogs-godot     ┐
 ├─ ogs-web       │
 ├─ ogs-unity     │ engine setup, conventions, tests, export/build, one specialist each
 ├─ ogs-unreal    │
 ├─ ogs-roblox    ├ Unity, Unreal and Roblox work next to the official vendor plugins
 ├─ ogs-defold    │ Godot, web, Roblox, Defold, LÖVE, Bevy, pygame and Ebitengine come with a starter and a checker
 ├─ ogs-love      │
 ├─ ogs-bevy      │
 ├─ ogs-pygame    │
 ├─ ogs-ebitengine┘
 ├─ ogs-graphics  rendering skills · rendering-engineer · forest showcase (three.js, Godot)
 ├─ ogs-systems   gameplay systems and genres
 └─ ogs-assets    generators · local AI (ComfyUI) · sources and licences · optimisation
```

The core works alone. Engine modules use the core's workflow. Graphics uses the asset generators
for its showcase.

## Decisions

| Decision | Reason |
|---|---|
| Plugins instead of a project template | install only what a project needs; updates reach existing projects |
| Short skills, details in `references/` | every listed description costs context in every request |
| The general plugins plus any three engines stay under 8000 description characters (test) | Claude Code lists skills within a budget and drops descriptions beyond it; all 15 together exceed it |
| Side effects behind typed commands | builds, project init and copies should never start by themselves |
| Roles in an optional plugin | subagents cost tokens; most solo work does not need 20 of them |
| Official Unity, Unreal, Roblox, Phaser and PixiJS skills referenced, not copied | their licences and their maintenance stay with the vendors |
| Own asset generators | examples run without downloads or licence questions |
| Local AI through ComfyUI's HTTP API, models downloaded only after a yes | one client for Windows, macOS and Linux; no cloud account; licences are shown first |
| A checker per code engine, run for real in CI | a starter that stops working is noticed |

## Hooks

| Event | Script | Does |
|---|---|---|
| SessionStart | `session_start` | a short read-only snapshot: engine, version, brief, branch |
| PreToolUse (Write, Edit) | `guard_edit` | blocks secrets, binary assets and engine-generated files |
| PostToolUse (Write, Edit) | `check_data` | checks that edited JSON, Python, GDScript, Lua, Luau and Go still parse |

Hooks run through `bash` and Python. Without Python they do nothing. They prevent mistakes; they
are not a security boundary.
