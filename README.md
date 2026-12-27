# CLAUDE GAME STATION

A game studio for Claude Code: workflow skills, role agents, safety hooks, project templates and
examples for **Godot 4**, **browser games** (three.js, Phaser), **Unity 6** and **Unreal Engine 5**.

> Unofficial community project. Not affiliated with or endorsed by Anthropic, the Godot
> Foundation, Unity Technologies or Epic Games. All product names belong to their owners.

## What you get

- **A way of working** from idea to release: brief, design, plan, implement, play-test loop,
  review, performance, privacy, accessibility, localisation, licences, release.
- **Specialists** as subagents: engine experts, a rendering engineer, a code reviewer and 20
  optional studio roles.
- **Safety nets**: hooks that stop edits to generated files and secrets, check edited data files,
  and tell Claude what kind of project it is in.
- **Your own art without downloads**: generators for textures, storm skies, colour-grading LUTs,
  sounds and low-poly meshes, plus an asset licence ledger.
- **A rendering showcase**: the same rainy forest in three.js and Godot (instancing, PBR, HDR sky,
  wet surfaces, rain, volumetric mist, refraction, caustics, film LUT).

## Install

You need Claude Code, Git, Python 3.9 or newer and `bash` (on Windows: Git for Windows).

From a clone (works for a private repository):

```bash
git clone https://github.com/ourterra/claude-game-station.git
```

Then inside Claude Code, started in the folder that contains the clone:

```text
/plugin marketplace add ./claude-game-station
/plugin install cgs-core@claude-game-station
```

Or add it straight from GitHub (needs Git access to the repository):

```text
/plugin marketplace add ourterra/claude-game-station
```

Then install the modules you need. Every plugin adds its skill descriptions to the context, so
install only what the project uses.

| Plugin | For | Skills | Agents |
|---|---|---|---|
| `cgs-core` | the workflow, hooks, project templates (install first) | 33 | 1 |
| `cgs-team` | 20 studio roles and a team workflow | 1 | 20 |
| `cgs-godot` | Godot 4: setup, conventions, add-ons, tests, export | 5 | 1 |
| `cgs-web` | browser games, mobile wrappers, publishing, play-testing | 5 | 1 |
| `cgs-unity` | Unity 6, next to Unity's official plugin | 5 | 1 |
| `cgs-unreal` | Unreal Engine 5, next to Epic's Unreal MCP plugin | 5 | 1 |
| `cgs-graphics` | rendering techniques and the forest showcase | 10 | 1 |
| `cgs-systems` | physics, navigation, AI, procedural generation, saves, genres and more | 17 | 0 |
| `cgs-assets` | generate textures, skies, LUTs, sounds, meshes; licence ledger | 7 | 1 |

## Start

Open your game folder (or an empty one) in Claude Code:

```text
/cgs-core:start
```

`/cgs-core:init` adds `CLAUDE.md`, path rules, ignore files, design templates and an asset ledger
to a project. It never overwrites existing files.

## How it works

- Question, options, your decision, draft, your approval. Nothing is published or uploaded
  without your yes.
- Skills load when they are needed. Actions with side effects (such as project init, release
  builds or the showcase copy) run only when you type the command.
- Subagents are used only when you ask for them.
- A check that did not run is reported as NOT CHECKED, never as passed.

## What is tested, and what is not

Tested:

- automated tests for the repository structure, the hooks, the project checkers and the trigger
  runner, on Python 3.9 and 3.13 (the structure test needs PyYAML:
  `python3 -m pip install -r tests/requirements.txt`);
- the asset generators on Python 3.9;
- code examples compiled: GDScript and Godot shaders with Godot 4.8, C# with the .NET SDK (Unity
  C# for syntax only), JavaScript with Node;
- `claude plugin validate --strict` passes for every plugin, and all nine load together;
- the web templates run in headless Chrome; the Godot forest renders with the Forward+ and
  Compatibility renderers, and its web export runs in headless Chrome with reduced vegetation
  (all on software rendering, which is too slow for the full web scene).

Not tested: frame rates on real devices; iOS, Android, macOS and Windows builds; Unity and Unreal
inside their editors; Unreal C++ compilation; whether Claude picks the intended skill for a request
(a trigger evaluation is included, but has not been run).

## Documentation

| File | Content |
|---|---|
| [docs/architecture.md](docs/architecture.md) | how the pieces fit, design decisions |
| [docs/coverage.md](docs/coverage.md) | comparison with similar projects, including where they are ahead |
| [docs/compatibility.md](docs/compatibility.md) | engine versions, platforms, what was verified |
| [docs/teaching.md](docs/teaching.md) | using the station in courses |
| [docs/publishing-checklist.md](docs/publishing-checklist.md) | steps before making it public |
| [CONTRIBUTING.md](CONTRIBUTING.md) | how to change and test the station |

## Licence

MIT, see [LICENSE](LICENSE). Third-party tools referenced by the skills keep their own licences,
see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
