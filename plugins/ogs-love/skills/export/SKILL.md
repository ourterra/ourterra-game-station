---
name: export
description: Package a LÖVE game for Windows, macOS, Linux, the web (love.js), Android and iOS.
argument-hint: "[windows|macos|web|android|ios]"
---

# Export a LÖVE game

Run `ogs-love:test` first. On Windows use `py -3` instead of `python3`.

## The .love file (every platform starts here)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/package.py" --target . --name MyGame
```

It writes `dist/MyGame.love` without tests and tool folders. Linux players with LÖVE installed can run it directly.

## Windows

Download the official LÖVE Windows zip, unpack it, then:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/package.py" --name MyGame --windows path/to/love-windows
```

Ship the whole `dist/MyGame-windows/` folder, including `license.txt`. Unsigned programs show SmartScreen warnings. A fused game saves to `%APPDATA%\IDENTITY\` instead of `%APPDATA%\LOVE\IDENTITY\` (the `t.identity` from `conf.lua`).

## macOS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/package.py" --name MyGame --macos /Applications/love.app --bundle-id com.yourname.mygame
```

On a Mac the app gets an ad-hoc signature, enough for your own computer. For other people sign it with an Apple Developer ID and notarize it, or Gatekeeper blocks it.

## Web with love.js

```bash
npx love.js@11.4.1 -c -t "My Game" dist/MyGame.love dist/web
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/package.py" --fit-web dist/web
```

The second command makes the page fit phone screens; the love.js page alone shows the game at full size and cuts it off. Desktop windows are not changed.

```bash
python3 -m http.server -d dist/web
```

Open `http://localhost:8000`; `file://` does not work. `-c` builds the compatibility version, which runs on ordinary hosting. The web runtime uses Lua 5.1 without LuaJIT and `ffi`; check shaders and sound in a real browser. Raise `-m` (memory in bytes) if the game does not load.

## Android and iOS

Android builds use https://github.com/love2d/love-android with the game embedded; iOS needs a Mac with Xcode and the LÖVE sources. Follow the current README of each. This Station has not verified either build.

Publishing and signing with real certificates are the person's actions: prepare the files and give the exact commands.
