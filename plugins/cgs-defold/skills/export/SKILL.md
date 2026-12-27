---
name: export
description: Bundle a Defold game for web, Windows, macOS, Linux, Android and iOS with bob or the editor.
argument-hint: "[web|windows|macos|linux|android|ios]"
---

# Export a Defold game

Run `cgs-defold:test` first. The editor does the same under Project > Bundle.

## bob

```bash
java -jar "$BOB_JAR" --platform wasm-web --architectures wasm-web --variant release --bundle-output bundle/web resolve build bundle
```

| Target | `--platform` | Result and notes |
|---|---|---|
| Web | `wasm-web` | Serve the folder over HTTP: `python3 -m http.server -d "bundle/web/GemRun"` (Windows: `py -3`) |
| Windows | `x86_64-win32` | Folder with `.exe`; unsigned builds show SmartScreen warnings |
| macOS | `arm64-macos` | `.app`; sign and notarize it before giving it to others |
| Linux | `x86_64-linux` | Folder with the binary |
| Android | `arm64-android` | `.apk` signed with a debug key, for testing |
| iOS | `arm64-ios` | Needs a Mac, `--identity` and `--mobileprovisioning` |

## Google Play

```bash
java -jar "$BOB_JAR" --platform arm64-android --architectures arm64-android --variant release --bundle-format aab --keystore release.keystore --keystore-pass release.pass --keystore-alias game --bundle-output bundle/android resolve build bundle
```

`release.pass` is a text file with the keystore password. Keep the keystore and that file out of git and back them up: without them you cannot update the game.

## Test the result

On a real phone, watch frame rate and heat for ten minutes. Store rules change: `cgs-core:release` lists what to re-check.

Uploading and signing with real certificates are the person's actions: prepare the files and give the exact commands.
