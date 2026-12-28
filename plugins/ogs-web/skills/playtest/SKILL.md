---
name: playtest
description: Run a browser game in Chrome on desktop and phone sizes and check errors, input and screens.
argument-hint: "[url or build folder]"
---

# Automated browser playtest

1. Build first (`npm run build`), or start the dev server and note its URL.
2. Playwright must be in the project. If it is not, ask, then:

```bash
npm i -D playwright && npx playwright install chromium
```

3. Run:

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/playtest.mjs" --dir dist --keys "ArrowRight:800,Space:200" --expect-change
```

Use `--url http://localhost:5173` for a running server, the game's real keys in `--keys`, and `--viewports desktop` for desktop-only games. Godot web exports work too: `--dir build/web`; the script waits for the loading bar to finish. A large export or a machine without a GPU loads slowly: raise `--load-timeout` (seconds).

4. **Read the screenshots** in `playtest-results/` with the Read tool. A pass only means no errors and something changed; wrong art, overlapping text or an off-screen player pass the script.
5. Report failures with the console message and the file that causes it. Headless frame rates say nothing about phones; test feel and performance on a real device.

## Measure on a phone

The starters contain `src/perf.js`, a panel that records frame times, resolution, draw calls and triangles on the device and makes a report to send back. For another WebGL game copy `${CLAUDE_PLUGIN_ROOT}/templates/three-starter/src/perf.js` and call `installPerf({ canvas, name })` after the engine has made its renderer.

1. Put the production build where the phone can open it: `npm run preview -- --host` on the same network, or a private link (`ogs-web:publish`).
2. On the phone: switch off power saving (an iPhone in Low Power Mode draws only 30 frames per second), open the game and tap four times quickly in the top left corner. Press "Record", play the busiest part, then "Share" or "Copy".
3. Read `frame_ms`: `median` is the usual frame, `p95` what the player feels, `worst` the hitches. No frame can be faster than the display. What the browser does not tell is listed in `not_available`; Safari gives no memory numbers. Report it as NOT CHECKED.
4. Enter date, device, build and numbers in `design/performance-budget.md`.

`--measure 5` makes the automated playtest record the same report, which proves the panel works, not the speed.
