---
name: conventions
description: Godot 4 GDScript, C# and scene conventions and 4.x pitfalls. Use when writing or reviewing Godot code.
---

# Godot conventions

Project conventions win over these. Verified against Godot 4.8.

## Always

- Static typing: `var speed: float = 200.0`, `func hit(damage: int) -> void`. Use `:=` only when the type is obvious from the right side.
- Names: files `snake_case.gd`, nodes and classes `PascalCase`, variables and signals `snake_case`, signals in past tense (`health_changed`), constants `UPPER_CASE`.
- Order in a script: `class_name`, `extends`, doc comment, signals, enums, constants, `@export`, variables, `@onready`, built-in callbacks, public functions, private functions.
- Signals up, calls down. A child emits; the parent connects and decides.
- Data in `Resource` subclasses (`.tres`), not in dictionaries spread across scripts.
- Autoloads only for services that outlive scenes: audio, save, event bus, scene changes.
- Movement and physics in `_physics_process`; input events in `_unhandled_input`.
- Get nodes once with `@onready` or `%UniqueName`, not every frame.

## Details and examples

- GDScript patterns and Godot 3 to 4 pitfalls: [references/gdscript.md](references/gdscript.md)
- Scenes, resources, saving and performance: [references/scenes.md](references/scenes.md)
- C# (desktop, Android, iOS; not web): [references/csharp.md](references/csharp.md)

Shader work belongs to the `ogs-graphics` skills.
