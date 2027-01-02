# Changelog

## 0.6.3 (2027-01-02)

### Fixed

- Godot starter: the points and "Squash!" appeared small and white instead of in the golden style of the
  interface, hard to read on a phone.

## 0.6.2 (2026-12-28)

### Fixed

- `ogs-roblox:setup`: `rokit install` stopped at a question that Claude cannot answer. The skill now trusts
  the three pinned tools first, after the person's yes.

### Added

- How to install the station in the desktop app and from a terminal.
- The manual workflow installs the station from GitHub with Claude Code on Windows and macOS and sets up a
  Roblox game with the commands of the skill, with nobody at the keyboard.

## 0.6.1 (2026-12-28)

### Added

- First measurements on a phone, in `docs/compatibility.md`.
- An ignore file in the web, Roblox and Ebitengine starters, so installed packages and builds stay out
  of the Git history of a new game.

### Fixed

- The Godot starter and the Godot forest open without script warnings in the editor.
- Sentences in the plugin READMEs that no longer matched what was checked.

### Changed

- The tests refuse leftovers: system, log and backup files, spaces at the end of lines and starters
  without an ignore file. The engine check treats the Godot editor's script warnings as errors.

## 0.6.0 (2026-12-28)

### Added

- **Godot starter** (`ogs-godot`): a small complete 3D game with forgiving jumps, a third-person
  camera, keyboard, mouse, gamepad and touch input, title, pause, settings, saves with a backup,
  sound buses and synthesized sound, and tests that play the game.
- **Measuring on the device**: a panel in the browser and Godot starters and in both forest demos
  records frame times, resolution, draw calls and memory and makes a report to send back
  (`perf.js`, `perf_overlay.gd`). `playtest.mjs --measure` records the same report.
- The Godot checker plays the main scene (`--run`) and runs the project's tests (`--test`).
- **Surfaces for buildings** (`gen_textures.py buildings`): brick, stone, plaster, slate, cobble, painted
  planks, bare wood, painted rusty metal and iron, each 2 m x 2 m, with a colour option.
- **Effects** (`gen_flipbooks.py`): smoke, a fire that repeats without a jump, explosion, dust and
  sparks as sheets of 64 frames from a small fluid simulation, with code that plays them in Godot
  and three.js and the settings for other engines (`ogs-systems:vfx`).
- **Props** (`gen_meshes.py props`): barrel, crate, pipe, lamp, fence and bench with a second, lighter
  version, metre-true texture coordinates and vertex shading. No Blender needed.
- `templates/godot-street` in `ogs-assets`: a Godot scene made only of generated assets.
- Tests for all asset generators. The engine checks run the generator commands from the READMEs of
  the forest and street demos and play the scenes with the result, the three.js forest included.

### Fixed

- The interface of the Godot starter is readable on an upright phone.
- The README promised playable starters for Godot, Unity and Unreal. None existed.
- The automated tests on macOS moved to the workflow that is started by hand. GitHub often has no free
  macOS machine, and a job that never started marked good commits as failed.

### Changed

- Every change now goes through a branch and a pull request, and only checked work reaches `main`.

## 0.5.0 (2026-12-27)

The first public version.

### Added

- `SECURITY.md`, and tests that refuse hidden characters, commands embedded in skills, downloads piped
  into a shell and workflows with more rights than reading.
- Pictures in the README.

### Changed

- The project is now called Ourterra Game Station. Its marketplace is `ourterra-game-station` and
  every plugin name starts with `ogs-` instead of `cgs-`, so commands read `/ogs-core:start`.
  Remove the old marketplace and add this one; game projects themselves need no change.
- The workflows use actions pinned to exact commits and do not keep the repository token.

## 0.4.0 (2026-12-27, unreleased)

### Added

- A workflow, started by hand, that runs the real-engine checks on Windows and macOS.
- The Godot forest demo is part of the real-engine checks.

### Changed

- Genre guides: one file per genre (74 files, about 35 000 words, before: five group files with
  about 4 900 words), each with engine fit, build order, starting values, traps, data model, tests
  to write first, prototype, playtest, art, accessibility and cost.

### Fixed

- Windows with a non-Western language setting: the edit guard let secret files through when the
  folder name had certain letters, and checkers stopped with an encoding error. All scripts and
  hooks now read and write UTF-8.
- The LÖVE checker says that OpenGL 2.1 is missing instead of reporting a hang.
- The Unity checker prints asset paths with forward slashes on Windows too.
- Tests can delete Git's read-only files on Windows.
- CI: Python 3.9 runs on Ubuntu 24.04, newer pushes cancel older runs and every job has a time limit.

## 0.3.0 (2026-12-27, unreleased)

### Added

- Roblox module (`ogs-roblox`): a multiplayer Rojo starter with server authority and saved best
  scores, conventions, a checker (Rojo build, type check against the Roblox API, Lune tests) and
  publishing steps with the current access rules; works next to Roblox's official Studio plugin.
- Ebitengine module (`ogs-ebitengine`): a Go starter with rule tests and a self-playing mode, a
  checker (vet, tests, builds for Windows, macOS, Linux and the browser, a run), a browser build
  script and export notes.
- PixiJS starter in `ogs-web`, with rule tests; the setup skill points to the official PixiJS skills.
- The real-tool smoke check also covers Roblox, Ebitengine and the three web starters.

### Changed

- Project detection, `init`, `doctor` and the hooks know Roblox and Ebitengine projects; edited Luau
  and Go files are syntax-checked when the compilers are installed; Roblox place files and `.wasm`
  files are protected.

## 0.2.0 (2026-12-27, unreleased)

### Added

- Engine modules for Defold, LÖVE, Bevy and pygame-ce: playable starters with tests, a project
  checker, an engine specialist and export skills.
- Local AI generation with ComfyUI (`ogs-assets:ai-generation`): images, seamless PBR textures,
  music and sound effects; missing models are named with size and licence.
- 74 genre guides with art direction (before: 31 short checklists).
- Real-engine smoke check for the code starters (`tests/engine_smoke.py`) and a CI job for it.
- LÖVE: `package.py --fit-web` makes the love.js page fit phone screens.
- Windows: the skills name `py -3` where they run Python.

### Changed

- The trigger evaluation sends queries through stdin, stops the whole process tree and loads the
  plugins a project would have; it also runs on Windows.
- Hooks: build folders of Defold and Cargo and password files are protected; Lua files are
  checked after edits.

### Fixed

- Broken references between skills; a test now catches them.
- The hooks accept paths with backslashes.

## 0.1.0 (2026-12-27, unreleased)

First version.

### Added

- Core workflow plugin with skills, a code reviewer, safety hooks and project templates.
- Optional team of 20 studio roles.
- Engine modules for Godot 4, the web (three.js, Phaser), Unity 6 and Unreal Engine 5.
- Graphics module with the rainy forest showcase in three.js and Godot.
- Gameplay systems module.
- Asset generators for textures, skies, colour LUTs, sounds and meshes, and a licence ledger.
- Project checkers for Godot, Unity and Unreal, a browser play-test and a trigger evaluation.
