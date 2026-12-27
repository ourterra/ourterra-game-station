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
