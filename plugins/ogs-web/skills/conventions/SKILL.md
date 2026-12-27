---
name: conventions
description: Browser game architecture, performance and mobile pitfalls. Use when writing web game code.
---

# Web game conventions

## Loop and state

- Logic in fixed steps (1/60 s), render once per `requestAnimationFrame` / `setAnimationLoop`, clamp the delta (0.25 s), pause on `visibilitychange`.
- Keep game state separate from rendering objects; save it as versioned JSON in `localStorage` inside `try/catch`.
- Seeded random numbers for anything a test must reproduce.

## Mobile browsers

- `touch-action: none` on the game surface; `100dvh` instead of `100vh`; `env(safe-area-inset-*)` for HUD.
- Cap device pixel ratio at 2 (lower on slow phones): 3x costs nine times the pixels of 1x.
- Start audio from a tap or key press; iOS keeps `AudioContext` suspended until then.
- Keep buttons at least 44 px; support both portrait and landscape or say which one the game needs.

## Loading and memory

- Show progress; load the first level's assets first.
- Models as glTF with meshopt or Draco, textures as KTX2 or WebP (`ogs-assets:optimize`).
- three.js: call `dispose()` on geometries, materials and textures you remove; reuse them; use `InstancedMesh` for many copies.

## three.js r188

- Color maps: `texture.colorSpace = THREE.SRGBColorSpace`; normal, roughness, metalness, AO maps stay linear.
- Use `WebGLRenderer` by default; `WebGPURenderer` for TSL shaders and compute.
- Removed: `PCFSoftShadowMap` (use `PCFShadowMap`), `SSAOPass`, `SAOPass`, `GTAOPass`, `SSRPass`, `Water2`, `Refractor`, `TAARenderPass`, `GammaCorrectionShader` (use `OutputPass`).
- Looks and effects: `ogs-graphics` skills.

## PixiJS 8

- `await app.init(...)` before using `app.canvas` or `app.stage`; v7 code (`new Application({...})`, `beginFill`) no longer works.
- Draw shapes once and turn them into textures (`app.renderer.generateTexture`); sprites from one texture or sheet are batched.
- Change `text` only when it differs: every change redraws the text texture.
- Pointer input needs `eventMode = 'static'` and a `hitArea`; `world.toLocal(event.global)` gives game coordinates.
- Destroy removed objects (`destroy({ children: true })`) and cache large static layers.
- Official skills: `pixijs/pixijs-skills`.

## Testability

Expose `window.__game = { state: () => ({...}) }` with positions, score and mode, so the playtest can prove that input does something.
