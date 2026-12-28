---
name: setup
description: Start a Roblox game from a Rojo starter with server logic, saved scores and tests.
argument-hint: "[project name]"
---

# Start a Roblox game

1. What the person needs:
   - **Roblox Studio** (free, Windows or macOS only). On Linux you can write and check code, but not run the game.
   - **The official Roblox Studio plugin** for live building and playtesting: run `/plugin`, search for "Roblox Studio", install. In Studio turn on **Assistant > … > Manage MCP Servers > Enable Studio as MCP server**. Ask before installing; it lets the assistant change the open place.
   - **Rokit**, which installs the pinned tools: download the release for their system from https://github.com/rojo-rbx/rokit/releases, unpack it (Git Bash on Windows has no `unzip`: use `Expand-Archive` in PowerShell), then run `./rokit self-install` (Windows: `.\rokit.exe self-install`). A Claude session that is already open does not find new programs: restart it, or call them from `~/.rokit/bin`.
2. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/roblox-starter/." .
```

3. Install the tools and the Roblox type definitions. `rokit install` stops at tools that are not trusted yet, and Claude cannot answer its question. Name the three tools to the person, then trust them first:

```bash
rokit trust rojo-rbx/rojo JohnnyMorganz/luau-lsp lune-org/lune
rokit install
curl -L -o globalTypes.d.luau https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/1.71.0/scripts/globalTypes.None.d.luau
```

In Windows PowerShell write `curl.exe` instead of `curl`.

4. Change `name` in `default.project.json`.
5. Run `/ogs-core:init --engine roblox`, then `ogs-roblox:test` once to see the baseline pass.
6. Into Studio, one of two ways:
   - Once: `rojo build -o build.rbxlx`, then open `build.rbxlx` in Studio.
   - Live: `rojo plugin install` once, `rojo serve`, then connect from the Rojo plugin in Studio.
7. Saved scores work only in a published place with **Game Settings > Security > Enable Studio Access to API Services** turned on.
