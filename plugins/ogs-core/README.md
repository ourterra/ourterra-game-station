# Ourterra Game Station Core (`ogs-core`)

The base plugin of Ourterra Game Station. Install it first, then add the plugin for your engine.

## Install

Add the marketplace once (see the repository README), then:

```
/plugin install ogs-core@ourterra-game-station
```

## What is inside

- **Workflow skills** from idea to release: brief, design, plan, implement, build-play-improve loop, test, review, performance, privacy, accessibility, localization, licenses, release, teaching.
- **Code reviewer** subagent with fresh eyes. The other studio roles are in the optional `ogs-team` plugin.
- **Safety hooks** that protect engine-generated files, binary assets and signing secrets, and check that edited JSON, Python, GDScript, Lua, Luau and Go files still parse.
- **Project templates** installed by `/ogs-core:init`: `CLAUDE.md`, path-scoped rules, permission deny list, engine `.gitignore`, Git LFS attributes, design templates and an asset ledger.

## Start

```
/ogs-core:start
```

## Requirements

`bash` and Python 3.9 or newer for hooks and scripts. On Windows install Git for Windows. Without Python the hooks do nothing and the skills still work.

## Limits

Permission deny rules and hooks prevent common mistakes. They are not a security boundary: a command written another way can get around them. Use Claude Code sandboxing when you need enforcement.

## Rules the studio follows

Question, options, your decision, draft, your approval. Subagents only when you ask. A check that did not run is reported as NOT CHECKED, never as passed.
