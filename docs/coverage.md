# Coverage compared with similar projects

Compared on 27 December 2026 with these versions:

- [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) 1.3.0 (commit `abc0de7`), MIT
- [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) 3.1.0 (commit `2edd54a`), Apache-2.0

Counts say little about quality. The table lists what each project contains, not how well it works
with a model; no side-by-side model evaluation has been run.

| | Claude-Code-Game-Studios | awesome-gamedev-agent-skills | Ourterra Game Station 0.6.2 |
|---|---|---|---|
| Form | project template | skill collection | plugin marketplace, 15 modules |
| Skills | 78 | 82 and a router | 112 |
| Role agents | 49 | none | 33 |
| Safety hooks | yes (18 scripts) | none | yes (session, edit guard, data check) |
| Engines | Godot, Unity, Unreal, web | 12: Godot, Unity, Unreal, Bevy, Phaser, three.js, PixiJS, Defold, LÖVE, pygame, Roblox, Ebitengine | the same 12; Phaser, three.js and PixiJS share one web module |
| Genre guidance | 69 genre sheets, about 49 000 words, with art direction | 9 genre skills | 74 guides, about 35 000 words, with art direction |
| Asset generation | none | guidance | procedural generators (surfaces, effects, plants, props, skies, sounds) and local AI (ComfyUI) |
| Rendering showcase | none | none | rainy forest in three.js and Godot |
| Accessibility, localisation, privacy, licences | yes | no dedicated skills | dedicated skills |
| Trigger evaluation | skill test workflow | with recorded results | query set and runner included, not yet run |
| Automated tests and CI | specs and a rubric | CI on three systems, examples executed | tests on Linux and Windows with every change, on macOS by hand; real-engine checks (Windows and macOS started by hand), compiled examples |

## Where the others are ahead

- **Claude-Code-Game-Studios** has more roles, longer genre sheets (about 49 000 words against
  35 000, with more detail per genre) and a status line. It is a complete template you can read in
  one folder.
- **awesome-gamedev-agent-skills** has finer per-engine skills (16 for Godot and 8 for Roblox,
  against 5 and 4 here), has measured skill triggering, and runs its examples in CI, where the
  station compiles its own and runs the starters.

Both can be used next to the station. Many skills with similar descriptions compete for attention,
so enable only what a project needs.

## What the station adds

- Modules you can install one by one, with a test that keeps skill descriptions within the budget.
- Hooks and project templates that work in any game folder.
- Uses the official Unity, Unreal, Roblox and PixiJS tooling instead of copying it.
- Own-asset generators, local AI generation with licence notes, and the two forest scenes, which
  need no downloaded art.
- Guidance for teaching, privacy and licences.
