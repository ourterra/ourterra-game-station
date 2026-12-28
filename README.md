# Ourterra Game Station

**112 skills · 33 agents · 22 command-line tools · 74 genre guides · 10 engines and platforms · 15 plugins**

A game studio for Claude Code: workflow skills, role agents, safety hooks and project templates.
Playable starters for **Godot 4**, **browser games** (three.js, Phaser, PixiJS), **Roblox**,
**Defold**, **LÖVE**, **Bevy**, **pygame** and **Ebitengine**; setup, conventions and project checks
for **Unity 6** and **Unreal Engine 5**, which have no starter yet.

![A rainy forest with wet ground, mist and storm clouds, running in a browser](docs/images/forest.jpg)

*The three.js showcase, captured in Chrome. Its textures, models, sky and sounds come from the
station's own generators.*

> **Beta.** The automated checks run on Linux and Windows with every change and on macOS by hand, but
> no complete game has been made with the station yet. Please report what breaks in the
> [issues](https://github.com/ourterra/ourterra-game-station/issues).

> Unofficial community project. Not affiliated with or endorsed by Anthropic, the Godot
> Foundation, Unity Technologies, Epic Games, Roblox Corporation, the Defold Foundation, or the
> PixiJS, LÖVE, Bevy, pygame and Ebitengine projects. All product names belong to their owners.

## What you get

- **A way of working** from idea to release: brief, design, plan, implement, play-test loop,
  review, performance, privacy, accessibility, localisation, licences, release.
- **Specialists** as subagents: engine experts, a rendering engineer, a code reviewer and 20
  optional studio roles.
- **Safety nets**: hooks that stop edits to generated files and secrets, check edited data files,
  and tell Claude what kind of project it is in.
- **Your own art without downloads**: generators for surfaces (nature, walls, roofs, wood, metal),
  smoke, fire and other effects, plants, rocks and props, storm skies, colour-grading LUTs and
  sounds, plus an asset licence ledger.
- **Local AI on request**: images, seamless PBR textures, music and sound effects through
  ComfyUI on your computer, with the model licences shown before anything is downloaded.
- **Genre guides**: one file for each of 74 genres with core loop, build order, starting values,
  traps, data model, tests to write first, prototype, playtest, art and accessibility.
- **A rendering showcase**: the same rainy forest in three.js and Godot (instancing, PBR, HDR sky,
  wet surfaces, rain, volumetric mist, refraction, caustics, film LUT).

## Install

You need Claude Code, Git, Python 3.9 or newer and `bash` (on Windows: Git for Windows).

In Claude Code:

```text
/plugin marketplace add ourterra/ourterra-game-station
/plugin install ogs-core@ourterra-game-station
/reload-plugins
```

The **Code** tab of the desktop app has a plugin manager instead of these commands (**+ > Add plugins**). You can
also run the commands in a terminal, because the app reads the same settings:

```text
claude plugin marketplace add ourterra/ourterra-game-station
claude plugin install ogs-core@ourterra-game-station
```

For cloud sessions, also from a phone: open <https://claude.ai/customize/plugins>, add the marketplace
from the repository `https://github.com/ourterra/ourterra-game-station`, turn on the plugins and start
a new session.

Then install the modules you need, for example `/plugin install ogs-godot@ourterra-game-station`, and run
`/reload-plugins` again. Every plugin adds its skill descriptions to the context, so install only what the
project uses, and normally one engine plugin (up to three fit comfortably).

| Plugin | For | Skills | Agents |
|---|---|---|---|
| `ogs-core` | the workflow, hooks, project templates (install first) | 33 | 1 |
| `ogs-team` | 20 studio roles and a team workflow | 1 | 20 |
| `ogs-godot` | Godot 4: starter, setup, conventions, add-ons, checker, export | 5 | 1 |
| `ogs-web` | browser games with three.js, Phaser or PixiJS; mobile wrappers, publishing, play-testing | 5 | 1 |
| `ogs-unity` | Unity 6, next to Unity's official plugin | 5 | 1 |
| `ogs-unreal` | Unreal Engine 5, next to Epic's Unreal MCP plugin | 5 | 1 |
| `ogs-roblox` | Roblox as Rojo projects: starter, type and test checks, publishing | 4 | 1 |
| `ogs-defold` | Defold: starter, checker, bundles with bob | 4 | 1 |
| `ogs-love` | LÖVE in Lua: starter, checker, packaging | 4 | 1 |
| `ogs-bevy` | Bevy in Rust: starter, checker, desktop and web builds | 4 | 1 |
| `ogs-pygame` | pygame-ce in Python: starter, checker, desktop and web builds | 4 | 1 |
| `ogs-ebitengine` | Ebitengine in Go: starter, checker, desktop and browser builds | 4 | 1 |
| `ogs-graphics` | rendering techniques and the forest showcase | 10 | 1 |
| `ogs-systems` | physics, navigation, AI, procedural generation, saves, genres and more | 17 | 0 |
| `ogs-assets` | generate surfaces, effects, models, skies, LUTs, sounds; local AI; licence ledger | 7 | 1 |

## Start

Open your game folder (or an empty one) in Claude Code:

```text
/ogs-core:start
```

`/ogs-core:init` adds `CLAUDE.md`, path rules, ignore files, design templates and an asset ledger
to a project. It never overwrites existing files.

![The Godot starter: a small figure with a lantern collects fireflies on an island at dusk](docs/images/godot-starter.jpg)

*The Godot starter: a complete small game with menus, settings, saves, touch and gamepad input, and
tests that play it. It uses no asset files.*

![Two starters: a platform game in Phaser and a 3D game in three.js](docs/images/starters.jpg)

*The other starters look plain on purpose: controls and scoring work, the art is yours.*

![A street corner at night: brick and plaster walls, a lamp, a burning barrel, crates, a bench and pipes](docs/images/generated-street.jpg)

*Every surface, model and effect in this Godot scene was generated by the station
(`plugins/ogs-assets/templates/godot-street`, Compatibility renderer).*

## How it works

- Question, options, your decision, draft, your approval. Nothing is published or uploaded
  without your yes.
- Skills load when they are needed. Actions with side effects (such as project init, release
  builds or the showcase copy) run only when you type the command.
- Subagents are used only when you ask for them.
- A check that did not run is reported as NOT CHECKED, never as passed.

## What is tested, and what is not

CI runs on every pull request and every push to `main`:

- automated tests for the repository structure, the hooks, the project checkers, the asset
  generators, the trigger runner and the ComfyUI client: Python 3.9 and 3.13 on Linux and Windows
  (test packages: `python3 -m pip install -r tests/requirements.txt`);
- the real engines on Linux (`tests/engine_smoke.py`): the Godot starter is loaded, run and played by
  its own tests; the Godot forest and street demos run with assets generated on the spot; the pygame,
  LÖVE, Defold, Bevy and Ebitengine starters pass their checkers; the Roblox starter is built with
  Rojo, type-checked against the Roblox API and its rules tested with Lune; the Phaser, three.js
  and PixiJS starters and the three.js forest are built and played in Chrome;
- code examples compiled: GDScript and Godot shaders with Godot 4.8, C# with the .NET SDK (Unity
  C# for syntax only), JavaScript with Node;
- `claude plugin validate --strict` for every plugin;
- security checks of the files and workflows (`tests/test_security.py`).

The workflow "Engines on Windows and macOS", started by hand, runs the same real-engine checks on
GitHub's Windows and Apple Silicon macOS machines, and the automated tests on macOS. All of them have
passed on both. The Windows machine has no graphics card, so LÖVE runs there with Mesa's software OpenGL.
The workflow also does what a new user does: it installs the station from GitHub with Claude Code and sets
up a Roblox game with the commands of the skill. That has passed on Windows.

Checked by hand on Linux:

- in Chrome: the Godot starter's web export at phone size with touch (stick, jump, camera, pause);
  the Bevy web build follows mouse and touch on a 2x screen, the LÖVE web page fits
  phone screens and follows touch, and the Ebitengine browser build follows keys and touch;
- the look of the generated surfaces, props and effects, and the effects played in Godot and
  three.js; the props pass the Khronos glTF validator;
- the ComfyUI workflows were accepted by ComfyUI 0.50.0 and the image and audio download paths run,
  with empty stand-in model files;
- all 15 plugins load together;
- the web templates run in headless Chrome; the Godot forest renders with the Forward+ and
  Compatibility renderers, and its web export runs in headless Chrome with reduced vegetation
  (all on software rendering, which is too slow for the full web scene).

Measured by hand on one iPhone, in the web view of the Claude app: the Godot starter and the three.js
forest hold 60 frames per second for 20 seconds ([numbers](docs/compatibility.md#measured-on-a-phone)).

Not tested: a physical Mac or Windows PC; working with the plugins in Claude Code on macOS or Windows; how
fast the games run on any other device (the starters contain a panel that measures it); apps built for
phones; desktop, Android and iOS exports of the Godot starter; the Roblox starter inside
Roblox Studio; Unity and Unreal inside their editors; Unreal C++ compilation; generation with real AI models; whether Claude picks the intended skill for a
request (a trigger evaluation is included, but has not been run:
`python3 evals/run_triggers.py --limit 5`, on Windows `py -3 evals\run_triggers.py --limit 5`; it
uses your account).

## Documentation

| File | Content |
|---|---|
| [docs/architecture.md](docs/architecture.md) | how the pieces fit, design decisions |
| [docs/coverage.md](docs/coverage.md) | comparison with similar projects, including where they are ahead |
| [docs/compatibility.md](docs/compatibility.md) | engine versions, platforms, what was verified |
| [docs/teaching.md](docs/teaching.md) | using the station in courses |
| [docs/release-checklist.md](docs/release-checklist.md) | steps before a new version |
| [SECURITY.md](SECURITY.md) | what runs on your computer, how to report a problem |
| [CONTRIBUTING.md](CONTRIBUTING.md) | how to change and test the station |

## Licence

MIT, see [LICENSE](LICENSE). Third-party tools referenced by the skills keep their own licences,
see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
