---
name: conventions
description: Defold 1.14 conventions and pitfalls for messages, collections and Lua. Use when writing or reviewing Defold code.
---

# Defold conventions

Project conventions win over these. Verified with Defold 1.14.2.

## Building blocks

- Game object: position plus components (`.sprite`, `.script`, `.label`, `.factory`). Collection: a tree of game objects.
- Addresses: `"#component"` in the same object, `"object#component"` in the same collection, `"socket:/object#component"` across worlds.
- Create many copies with a factory; delete them with `go.delete`.
- Files refer to each other by absolute project paths (`/main/square.go`); moving a file means updating them.

## Scripts

- Lifecycle: `init`, `update(self, dt)`, `on_message`, `on_input`, `final`.
- State in `self`. A `local` at the top of a script is shared by all its instances.
- Input arrives only after `msg.post(".", "acquire_input_focus")`; actions are defined in the input binding.
- Compare ids with hashes: `action_id == hash("touch")`.
- Tunables: `go.property("speed", 260)`.

## Screen

- Set the projection and clear colour through messages to `@render:` (`use_fixed_fit_projection` keeps the whole area visible).
- GUI lives in `.gui` scenes with `.gui_script`; game objects are for the world.

## Settings

- `game.project` holds title, resolution, input binding and platform identifiers.
- Values for tests can be passed on the command line: `--config=section.key=value`, read with `sys.get_config_int`.
