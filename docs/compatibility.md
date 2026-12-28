# Compatibility

The tables were checked on 27 and 28 December 2026 on Linux (x86-64, no GPU).

## Tools

| Tool | Version used | How far it was checked |
|---|---|---|
| Claude Code | 2.1.358 | all 15 plugins validate and load; the session hook runs |
| Python | 3.9, 3.11, 3.13 | tests, generators included, on 3.9 and 3.13; pygame needs 3.11+ |
| Godot | 4.8 stable | code compiled; starter loaded, run, tested by simulated play, and its web export played in Chrome at phone size with touch; forest and street run with generated assets, and rendered with Forward+ and Compatibility (software); forest web export run in Chrome with reduced vegetation |
| three.js / Vite | 0.188.0 / 8.4 | web templates built and run in headless Chrome |
| Phaser | 4.3.0 | starter built and run in headless Chrome |
| PixiJS | 8.24.0 | starter rule tests; built and played in headless Chrome at desktop and phone size |
| Rojo, luau-lsp, Lune | 7.8.1, 1.71.0, 0.11.2 | Roblox starter built, type-checked and tested; tools installed with Rokit on Windows; not played in Studio |
| Go, Ebitengine | 1.27.5, 2.10.7 | tests; builds for Windows, macOS, Linux and browser; run under a virtual screen; browser build played in Chrome |
| pygame-ce | 2.5.9 | starter run without a screen, tests, desktop package; web build (pygbag) not verified |
| LÖVE | 11.5 | starter run under a virtual screen, tests, `.love` and desktop packaging; love.js page with keyboard, and fitted to phone screens with touch |
| Defold | 1.14.2 | starter built with bob for web, Linux, Windows, macOS, Android; web and Linux runs |
| Bevy | 0.20.1, Rust 1.97.1 | starter tests; native run on Linux; web build in headless Chrome with mouse and touch |
| ComfyUI | 0.50.0 | workflows accepted and file downloads run, with empty stand-in models |
| .NET SDK | 10 | C# examples compiled (Godot) or parsed (Unity) |
| Unity | 6.x (6.7 LTS) | guidance from documentation; project checker tested on test projects |
| Unreal Engine | 5.x | guidance from documentation; project checker tested on test projects |

## Operating systems

The scripts and hooks are written for macOS, Windows (with Git for Windows) and Linux. CI runs the
automated tests on Linux and Windows and the real-engine checks on Linux with every change. The tests
on macOS and the engine checks on Windows and macOS are started by hand, because GitHub often has no
free macOS machine; all of them have passed on GitHub's Windows and Apple Silicon macOS machines. A
physical Mac or Windows PC, and the plugins inside Claude Code on these systems, have not been tested.

## Measured on a phone

Recorded on 28 December 2026 with the panel of the starters (`perf.js`), 20 seconds each, on one iPhone
with three device pixels per CSS pixel, in the web view of the Claude app (WebKit). The browser does not
tell the model.

| Scene | Pixels drawn | Average | 99 % of frames within | Worst frame | Draw calls | Triangles |
|---|---|---|---|---|---|---|
| Godot starter, web export, medium quality (the default on phones) | 1146 x 1812, the 3D part at 85 % of that in each direction | 59.6 fps | 31 ms | 40 ms | up to 165 | up to 76 000 |
| three.js forest, `low` tier, 512 px textures | 382 x 598 | 59.7 fps | 21 ms | 41 ms | up to 234 | up to 1.5 million |

60 frames per second is the limit there, so the numbers do not show how much power is left. The forest
draws one ninth of the pixels of the screen. Not measured: longer play on a warm phone, older phones,
Android, and Safari itself.

## Game platforms

| Target | Godot | Web | Unity | Unreal |
|---|---|---|---|---|
| Browser | export (Compatibility renderer) | native | Web build | not recommended |
| iOS, iPadOS | export, Xcode on a Mac | Capacitor wrapper | build, Xcode on a Mac | build, Xcode on a Mac |
| Android | export | Capacitor wrapper | build | build |
| macOS, Windows | export | desktop browser | build | build |

| Target | Defold | LÖVE | Bevy | pygame |
|---|---|---|---|---|
| Browser | bundle | love.js | WebAssembly | pygbag |
| iOS, iPadOS | bundle, Mac and signing | build the LÖVE app, Xcode | not covered | not covered |
| Android | bundle | love-android | not covered | not covered |
| macOS, Windows | bundle | package script | build on each system | PyInstaller on each system |

| Target | Ebitengine | Roblox |
|---|---|---|
| Browser | WebAssembly | not available: games run in the Roblox app |
| iOS, iPadOS, Android | ebitenmobile, not checked | Roblox app |
| macOS, Windows | one file per system | Roblox app |

"Build" and "export" describe the routes the skills explain. No app for a phone or desktop was
built and run on a device during development.
