# Ourterra Game Station Unreal

Works next to Epic's Unreal MCP plugin (`unreal-engine-skills-for-claude-code` in
`claude-plugins-official`) and adds what it does not cover: an offline project checker,
conventions, command-line tests and packaging.

| Skill | For |
|---|---|
| `setup` | Epic's plugin, MCP safety, Git LFS |
| `check` | LFS, generated files, redirectors, asset names, missing sources |
| `conventions` | C++ and Blueprint split, garbage collection, content rules |
| `test` | automation tests from the command line |
| `build` | cook and package (only when you ask for it) |

The agent `unreal-specialist` handles implementation.

## Install

Add the marketplace once (see the repository README) and install `ogs-core` first, then:

```
/plugin install ogs-unreal@ourterra-game-station
```

## What is tested

The project checker runs in `tests/` against projects with planted problems. The C++ examples
are not compiled and nothing in this plugin was run in the Unreal editor.
