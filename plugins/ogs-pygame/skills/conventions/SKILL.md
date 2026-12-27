---
name: conventions
description: pygame-ce conventions and pitfalls for loop, images, input and sound. Use when writing or reviewing pygame code.
---

# pygame conventions

Project conventions win over these. Verified with pygame-ce 2.5.9.

## Structure

- `main.py`: window, loop, input, drawing. `game/`: rules without `import pygame`. `tests/`: `unittest` against `game/`.
- One place for tuning numbers, such as a `@dataclass Config`.

## Loop

```python
STEP = 1 / 60
lag = min(lag + clock.tick(60) / 1000.0, 0.25)
while lag >= STEP:
    world.step(STEP, intent)
    lag -= STEP
```

- Handle `pygame.event.get()` every frame, or the window stops responding.
- `key.get_pressed()` for held keys, `KEYDOWN` events for one-shot actions.
- Gamepads: open them on `JOYDEVICEADDED`, drop them on `JOYDEVICEREMOVED`.
- A finger on a touch screen also arrives as mouse events, so mouse code covers simple touch.

## Images, text, sound

- `image = pygame.image.load(path).convert_alpha()` after `set_mode`. Unconverted images blit much slower.
- Build paths from the file location: `pathlib.Path(__file__).parent / "assets" / "hero.png"`. The working directory differs in bundled builds.
- `font.render` creates a new surface each call: cache labels that do not change.
- `Rect` stores integers; keep positions in floats (`Vector2` or `FRect`) or slow movement disappears.
- `pygame.mixer.Sound` for short effects, `pygame.mixer.music` for one long track.

## Windows and resolution

- `pygame.SCALED | pygame.RESIZABLE` keeps a fixed game resolution and letterboxes it.

## Speed

Profile first. Usual fixes: convert images, draw only what is visible, use `Surface.blits` or `Group.draw` for many sprites, reuse objects, move per-pixel work into `pygame.surfarray` with numpy or into a shader library.
