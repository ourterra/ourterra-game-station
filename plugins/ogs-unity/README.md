# Ourterra Game Station Unity

Works next to Unity's official plugin (`Unity-Technologies/unity-agent-plugin`) and adds what
it does not cover: an offline project checker, team Git settings, code conventions and
command-line tests and builds.

| Skill | For |
|---|---|
| `setup` | official plugin, URP, Git LFS, smart merge |
| `check` | missing or orphaned `.meta`, duplicate GUIDs, editor code in players, Git problems |
| `conventions` | C# and project conventions for Unity 6 |
| `test` | Edit and Play mode tests from the command line |
| `build` | command-line builds (only when you ask for it) |

The agent `unity-specialist` handles implementation.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-unity@ourterra-game-station
```

## What is tested

The project checker runs in `tests/` against projects with planted problems. C# examples are
syntax-checked only; no part of this plugin was run in a Unity editor.
