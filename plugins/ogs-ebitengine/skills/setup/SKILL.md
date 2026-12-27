---
name: setup
description: Start an Ebitengine (Go) game from a playable starter with tests and touch, keyboard and gamepad input.
argument-hint: "[project name]"
---

# Start an Ebitengine game

1. Install Go 1.25 or newer from https://go.dev/dl/ (macOS: `brew install go`; Windows: the MSI installer). Check with `go version`.
   - macOS and Windows need nothing else: Ebitengine 2.10 builds without a C compiler.
   - Debian and Ubuntu: `sudo apt install libx11-6 libgl1 libglx-mesa0 libxcursor1 libxi6 libxinerama1 libxrandr2 libxrender1 libxext6`
   - Fedora: `sudo dnf install libX11 libglvnd-glx mesa-libGL mesa-dri-drivers libXcursor libXi libXinerama libXrandr libXrender libXext alsa-lib`
   - Current list for other systems: https://ebitengine.org/en/documents/install.html
2. Copy the starter into an empty project folder (existing files are kept):

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/ebitengine-starter/." .
```

3. Download Ebitengine and write `go.sum`:

```bash
go mod tidy
```

4. Play: `go run .`
5. Self-test without playing: `go run . -autoplay -frames 600 -screenshot shot.png`
6. Run `/ogs-core:init --engine ebitengine`, then `ogs-ebitengine:test` once to see the baseline pass.

The module is called `gemrun`. To rename it, run `go mod edit -module <name>` and change the `gemrun/game` imports.
