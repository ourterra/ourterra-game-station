---
name: publish
description: Publish a browser game to itch.io, static hosting or game portals, or as an installable web app.
---

# Publish a browser game

## Before

1. `cgs-web:playtest` passes on the built folder, not only on the dev server.
2. `cgs-core:licenses` passes; credits are in the game.
3. Assets use relative paths (`base: './'` in Vite), so the game works from a sub-folder.

## Targets

| Target | What to upload | Watch out |
|---|---|---|
| itch.io | ZIP of the **contents** of `dist/` (`index.html` at the root), project kind HTML | Set the embed size; test fullscreen and touch |
| GitHub Pages, Netlify, Cloudflare Pages | `dist/` | HTTPS is automatic; custom headers vary |
| Portals (CrazyGames, Poki and others) | Their required build and SDK | Read their current developer rules before integrating; do not guess SDK calls |
| Installable web app | `manifest.webmanifest`, icons, service worker | Test offline; a stale service worker keeps old versions alive |

```bash
cd dist && zip -r ../game-web.zip . && cd ..
```

Uploading, accounts and prices are the person's actions. Prepare the files, the store text and the steps.
