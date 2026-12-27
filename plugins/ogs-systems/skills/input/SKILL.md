---
name: input
description: "Input: actions, rebinding, gamepad, touch, buffering, matching on-screen prompts."
argument-hint: "[control scheme]"
---

# Input

Arguments: $ARGUMENTS

Code asks for actions ("jump"), never for keys or buttons.

| Engine | Tools |
|---|---|
| Godot 4 | Input Map, `Input.get_vector`, rebinding with `InputMap.action_add_event`; `VirtualJoystick`, `TouchScreenButton` |
| Unity 6 | Input System package: actions asset, `PlayerInput`, rebinding operations |
| Unreal 5 | Enhanced Input: Input Actions, Mapping Contexts |
| Web | `event.code` (layout independent), Pointer Events, Gamepad API polled each frame |

Rules:

- Support the devices the platform has: keyboard and mouse, gamepad, touch. Every menu works
  with each of them.
- Show prompts for the device used last; switch automatically.
- Rebinding for every action, saved with the settings; no required two-button chords without
  an alternative, holds can become toggles.
- Forgiveness: buffer a press for about 100 ms; allow a jump for about 100 ms after leaving a
  ledge (coyote time).
- Analog sticks: radial dead zone, then rescale.
- Touch: controls at least 44 pt, out of the safe-area margins, adjustable size; do not copy
  eight gamepad buttons onto glass.
- Pause on focus loss and on controller disconnect.
