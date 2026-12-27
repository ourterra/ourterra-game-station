# Compatibility

Checked on 27 December 2026 on Linux (x86-64, no GPU).

## Tools

| Tool | Version used | How far it was checked |
|---|---|---|
| Claude Code | 2.1.358 | all plugins validate and load; the session hook runs |
| Python | 3.9 and 3.13 | tests; generators on 3.9 |
| Godot | 4.8 stable | code compiled; forest rendered with Forward+ and Compatibility (software); web export run in Chrome with reduced vegetation |
| three.js / Vite | 0.188.0 / 8.4 | web templates built and run in headless Chrome |
| Phaser | 4.3.0 | starter built and run in headless Chrome |
| .NET SDK | 10 | C# examples compiled (Godot) or parsed (Unity) |
| Unity | 6.x (6.7 LTS) | guidance from documentation; project checker tested on test projects |
| Unreal Engine | 5.x | guidance from documentation; project checker tested on test projects |

## Operating systems

The scripts and hooks are written for macOS, Windows (with Git for Windows) and Linux. Only
Linux has been tested. The included CI workflow covers all three; it has not run yet.

## Game platforms

| Target | Godot | Web | Unity | Unreal |
|---|---|---|---|---|
| Browser | export (Compatibility renderer) | native | Web build | not recommended |
| iOS, iPadOS | export, Xcode on a Mac | Capacitor wrapper | build, Xcode on a Mac | build, Xcode on a Mac |
| Android | export | Capacitor wrapper | build | build |
| macOS, Windows | export | desktop browser | build | build |

"Build" and "export" describe the routes the skills explain. No app for a phone or desktop was
built and run on a device during development.
