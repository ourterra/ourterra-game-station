---
name: ui
description: "Game UI: scaling, safe areas, focus, menus, HUD and touch targets on all screens."
argument-hint: "[screen]"
---

# Game UI

Arguments: $ARGUMENTS

List the screens and their flow first (title, play, pause, settings, end). Then one screen at a
time: what the player needs to know now, and the one main action.

| Topic | Godot 4 | Unity 6 | Unreal 5 | Web |
|---|---|---|---|---|
| Toolkit | `Control` nodes, containers, theme | UI Toolkit or uGUI | UMG, CommonUI | DOM over the canvas |
| Scaling | stretch mode `canvas_items`, aspect `expand` | Canvas Scaler, panel settings | DPI scaling curve | relative units, `dvh` |
| Safe area | `DisplayServer.get_display_safe_area()` | `Screen.safeArea` | `SafeZone` widget | `env(safe-area-inset-*)`, `viewport-fit=cover` |
| Gamepad focus | `grab_focus()`, focus neighbours | navigation, first selected | focus handling in CommonUI | `focus()`, arrow key handling |

Rules:

- Test at 16:9, a tall phone (19.5:9) and a tablet (4:3).
- Touch targets at least 44 pt (iOS) or 48 dp (Android).
- Every screen works with mouse, touch and gamepad or keyboard; there is always a way back.
- Text stays readable: size setting, contrast, no text baked into images, room for 40 %
  longer translations.
- The HUD shows only what changes decisions; the rest goes into menus.
- Settings: volume per bus, controls, language, text size, motion and flash options.

Visual direction: `/ogs-core:art-bible`; screen flows: `/ogs-core:ux`.
