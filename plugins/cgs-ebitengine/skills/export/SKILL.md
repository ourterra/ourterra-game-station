---
name: export
description: Build an Ebitengine game for Windows, macOS, Linux and the browser, with notes for iOS and Android.
---

# Export an Ebitengine game

Run `cgs-ebitengine:test` first. Ship licence notices with the game: Ebitengine (Apache-2.0) and, if you keep it, the Go font from the starter (BSD-style).

## Desktop

Each build is one file. These run on any computer with Go; on Windows PowerShell set variables first (`$env:GOOS="windows"`).

```bash
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H=windowsgui" -o dist/GemRun.exe .
GOOS=darwin GOARCH=arm64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o dist/gemrun-mac-arm64 .
GOOS=darwin GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o dist/gemrun-mac-intel .
GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o dist/gemrun-linux .
```

- `-H=windowsgui` hides the console window.
- A file downloaded on a Mac is blocked by Gatekeeper until it is signed and notarized (Apple Developer Program). For friends, say how to allow it, or publish the browser build.
- Linux players need the graphics libraries (see `cgs-ebitengine:setup`).

## Browser

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build_web.py" --target .
```

Upload the files in `dist/web` to any static host (itch.io: zip them with `index.html` at the top). The `.wasm` file is large; make sure the host compresses it.

## iOS and Android

Use `ebitenmobile` to build a library for an Xcode or Android Studio project: https://ebitengine.org/en/documents/mobile.html. It needs Xcode for iOS, or the Android SDK and NDK for Android. This module does not check mobile builds: report them as NOT CHECKED until they run on a device.
