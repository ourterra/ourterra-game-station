---
name: conventions
description: Ebitengine 2.10 and Go conventions and pitfalls. Use when writing or reviewing Ebitengine code.
---

# Ebitengine conventions

Project conventions win over these. Checked against Ebitengine 2.10.

## Structure

- `game/`: rules without Ebitengine imports, tested with `go test`.
- `main.go`: a type with `Update`, `Draw` and `Layout`; input and drawing.
- Embed assets with `//go:embed`, so the program is one file and works in the browser.

## Update and Draw

- `Update` runs at a fixed 60 ticks a second (`ebiten.SetTPS`). Change state only there.
- `Draw` runs at the screen's rate and may repeat a frame. Never change game state in it.
- One-shot input with `inpututil` (`IsKeyJustPressed`) in `Update`.
- Return `ebiten.Termination` to quit normally.

## Images and speed

- Create images once; never call `ebiten.NewImage` every frame.
- Draw many sprites from one sheet with `SubImage`: draws from the same source are batched.
- Reading pixels (`ReadPixels`, `At`) stalls the graphics card: screenshots and tools only.
- `vector` shapes with antialiasing cost more; for many copies draw once into an image.
- Reuse slices with `AppendTouchIDs` and `AppendGamepadIDs`.

## Screen and input

- `Layout` returns the logical size; cursor and touch positions use it.
- Sharp text on high-resolution screens needs `LayoutF` with `ebiten.Monitor().DeviceScaleFactor()`.
- Read gamepads only when `IsStandardGamepadLayoutAvailable`, with a dead zone.

## Text, sound, files

- `text/v2` with a `GoTextFaceSource` created once. The old `text` package is deprecated.
- One `audio.NewContext` per program. Browsers play sound only after a click or key press.
- There are no project files in the browser; save progress with `localStorage` through `syscall/js`, behind a build tag.

## Go

- Keep `gofmt` and `go vet` clean and handle errors.
- Do not change game state from other goroutines without a channel or a lock.
