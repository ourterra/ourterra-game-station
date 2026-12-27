---
name: export
description: Export Godot builds for web, Windows, macOS, Linux, Android and iOS from the command line.
argument-hint: "[platform]"
---

# Export a Godot game

## Before exporting

1. `ogs-godot:test` passes. Read its renderer and platform warnings.
2. Export templates of the exact editor version are installed (Editor > Manage Export Templates).
3. An export preset exists for the platform (Project > Export). Presets live in `export_presets.cfg`; secrets stay in `.godot/export_credentials.cfg` or environment variables, never in git.

## Command

```bash
godot --headless --path . --export-release "Web" build/web/index.html
```

The preset name must match `export_presets.cfg`. The output folder must exist. Use `--export-debug` while testing.

| Platform | Output | What it needs |
|---|---|---|
| Web | `index.html` + `.wasm`, `.pck` | Serve over HTTP; `file://` does not work. Thread Support off runs on any host; on needs cross-origin isolation headers. No C#. |
| Windows | `.exe` + `.pck` | Unsigned builds show SmartScreen warnings |
| Linux | binary + `.pck` | `chmod +x` |
| macOS | `.app` in `.zip` or `.dmg` | Downloaded apps must be signed and notarized (Apple Developer ID), or Gatekeeper blocks them |
| Android | `.apk` for testing, `.aab` for Google Play | OpenJDK 17, Android SDK 36, Gradle build for AAB, release keystore. Keystore via `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER`, `_PASSWORD` |
| iOS / iPadOS | Xcode project | A Mac with Xcode, Apple Developer team ID, then build and archive in Xcode |

## Test the result

- Web: `python3 -m http.server -d build/web` (Windows: `py -3 -m http.server -d build/web`) and open `http://localhost:8000`. Test Safari on a real iPhone if phones are a target; keep the download small.
- Phones: install on a real device and watch the frame rate and heat for ten minutes.
- Store rules change: `ogs-core:release` lists current requirements and where to re-check them.

Publishing, signing with real certificates and uploading are the person's actions. Prepare the files and give the exact commands.
