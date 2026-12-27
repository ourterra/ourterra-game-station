---
name: export
description: Build a pygame game for Windows, macOS, Linux (PyInstaller) and the browser (pygbag).
argument-hint: "[windows|macos|linux|web]"
---

# Export a pygame game

Run `ogs-pygame:test` first.

## Desktop with PyInstaller

PyInstaller does not cross-compile: build each system on that system (or in CI).

```bash
.venv/bin/pip install pyinstaller
.venv/bin/pyinstaller --onefile --windowed --name MyGame --add-data "assets:assets" main.py
```

- Drop `--add-data` when there is no `assets/` folder. Load files relative to `__file__`.
- Result in `dist/`. On Windows the commands are `.venv\Scripts\pip` and `.venv\Scripts\pyinstaller`.
- macOS: add `--onedir` instead of `--onefile` for an `.app`. Downloaded apps must be signed and notarized with an Apple Developer ID, or Gatekeeper blocks them.
- Windows: unsigned programs show SmartScreen warnings.

## Browser with pygbag

Requirements: entry `main.py` in the project folder, `async def main()` with `await asyncio.sleep(0)` in the loop, OGG audio, no threads.

```bash
.venv/bin/pip install pygbag
.venv/bin/python -m pygbag .
```

- Run it from the project folder. It builds into `build/web/` and serves `http://localhost:8000`.
- Keep the `pygbag.ini` from the starter: without it pygbag packs `.venv` into the game.
- `--build` builds without serving, `--archive` also makes `build/web.zip` for itch.io. The build downloads its runtime from the pygbag CDN.
- Check first: `check_project.py --platform web`.

## Phones

Use the web build. Native iOS or Android store packages are outside what this Station covers for pygame.

Uploading and publishing are the person's actions: prepare the files and give the exact commands.
