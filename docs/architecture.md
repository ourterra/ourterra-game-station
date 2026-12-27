# Architecture

## Pieces

```
marketplace.json
 ├─ cgs-core      skills (workflow) · hooks · project templates · code-reviewer
 ├─ cgs-team      20 role agents · /cgs-team:team
 ├─ cgs-godot     ┐
 ├─ cgs-unity     ├ engine setup, conventions, tests, export/build, one specialist each
 ├─ cgs-unreal    │ Unity and Unreal work next to the official vendor plugins
 ├─ cgs-web       ┘
 ├─ cgs-graphics  rendering skills · rendering-engineer · forest showcase (three.js, Godot)
 ├─ cgs-systems   gameplay systems and genres
 └─ cgs-assets    generators · sources and licences · optimisation
```

The core works alone. Engine modules use the core's workflow. Graphics uses the asset generators
for its showcase.

## Decisions

| Decision | Reason |
|---|---|
| Plugins instead of a project template | install only what a project needs; updates reach existing projects |
| Short skills, details in `references/` | every listed description costs context in every request |
| A total description budget under 8000 characters, checked by a test | Claude Code lists skills within a budget and drops descriptions beyond it |
| Side effects behind typed commands | builds, project init and copies should never start by themselves |
| Roles in an optional plugin | subagents cost tokens; most solo work does not need 20 of them |
| Official Unity and Unreal plugins referenced, not copied | their licences and their maintenance stay with the vendors |
| Own asset generators | examples run without downloads or licence questions |

## Hooks

| Event | Script | Does |
|---|---|---|
| SessionStart | `session_start` | a short read-only snapshot: engine, version, brief, branch |
| PreToolUse (Write, Edit) | `guard_edit` | blocks secrets, binary assets and engine-generated files |
| PostToolUse (Write, Edit) | `check_data` | checks that edited JSON, Python and GDScript still parse |

Hooks run through `bash` and Python. Without Python they do nothing. They prevent mistakes; they
are not a security boundary.
