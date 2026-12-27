---
name: setup
description: Start a Defold game from a playable starter and set up the command line builder (bob).
argument-hint: "[project name]"
---

# Start a Defold game

1. Install the Defold editor from https://defold.com/download/ (macOS, Windows, Linux).
2. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/defold-starter/." .
```

3. Set `title` and the package identifiers in `game.project` (replace `com.example.gemrun`).
4. Open the folder in the editor (Open From Disk, pick `game.project`) and press Build to play.
5. For command line builds, download `bob.jar` of the same version from https://github.com/defold/defold/releases, install Java 25 and set `BOB_JAR` to the file.
6. Run `/ogs-core:init --engine defold`, then `ogs-defold:test` once to see the baseline pass.
