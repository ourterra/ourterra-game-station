---
name: setup
description: Start a Godot 4 game from a playable starter, or set up a project (renderer, physics, input, export).
argument-hint: "[project name]"
---

# Godot project setup

**Fastest start:** copy the playable starter into an empty folder (existing files are kept), then change it step by step. It is a small 3D game with menus, settings, saves, sound buses, touch and gamepad input, a measuring panel and tests, for Godot 4.8:

```bash
cp -Rn "${CLAUDE_PLUGIN_ROOT}/templates/godot-starter/." .
```

Then run `/ogs-core:init --engine godot` and `ogs-godot:test` once to see the baseline pass. For a 2D game, another Godot version or an own structure, set the project up by hand:

1. Find the Godot version the person uses (`godot --version`, `ogs-core:doctor`, or ask). Target that version.
2. Agree on the target platforms. They decide the renderer:

| Targets | `rendering/renderer/rendering_method` | Notes |
|---|---|---|
| Desktop only, 3D with volumetrics, SDFGI, SSR | `forward_plus` | Mobile exports use `mobile` unless overridden |
| Desktop and phones | `mobile` | No volumetric fog, SDFGI, SSR, SSIL, SSAO |
| Includes the web | design for `gl_compatibility` | Web always renders with Compatibility |

3. Write `project.godot` settings. For a new project:

```ini
config_version=5

[application]

config/name="My Game"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.8", "Forward Plus")

[display]

window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
window/stretch/aspect="expand"

[physics]

3d/physics_engine="Jolt Physics"

[rendering]

renderer/rendering_method="forward_plus"
textures/vram_compression/import_etc2_astc=true
```

   - `config/features` holds the version and `"Forward Plus"`, `"Mobile"` or `"GL Compatibility"`.
   - `import_etc2_astc` is needed for Android, iOS and universal macOS builds.
   - Jolt is the default only for projects created in the editor with 4.6 or newer, so set it explicitly.
4. Folders: `scenes/`, `scripts/`, `assets/{models,textures,audio,fonts}/`, `resources/`, `tests/`. Keep a scene and its script side by side when the project prefers feature folders.
5. Input actions belong in the Input Map (`[input]` section). Ask the person to add them in the editor, or add them from code with `InputMap.add_action()` in an autoload for prototypes.
6. Run `/ogs-core:init` with `--engine godot` for `.gitignore`, `.gitattributes` and rules.
7. Verify with `ogs-godot:test`.
