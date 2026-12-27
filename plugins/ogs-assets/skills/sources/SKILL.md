---
name: sources
description: Find free game assets (CC0 and others) for art, audio, fonts and animation, with license rules.
argument-hint: "[what you need]"
---

# Free asset sources

Arguments: $ARGUMENTS

Read the license on the asset's own page each time; sites change terms and mix licenses.

## CC0 (no attribution required)

| Source | Good for |
|---|---|
| Poly Haven (polyhaven.com) | HDRIs, PBR textures, realistic models |
| ambientCG (ambientcg.com) | PBR materials |
| Kenney (kenney.nl) | 2D and 3D game kits, UI, sounds |
| Quaternius (quaternius.com) | Low-poly models, rigged characters and animations |

## Mixed licenses (check every file)

- OpenGameArt, itch.io asset pages, Sketchfab: CC0, CC BY, CC BY-SA, custom.
- Freesound: CC0, CC BY, or CC BY-NC (NC is not usable in a sold or open project).
- Google Fonts: mostly OFL; ship the license file with the font.

## Not redistributable as raw files

Fine inside a built game, **not** allowed in a public repository or template: Mixamo characters and animations, Unity Asset Store, Fab, most paid packs, Sonniss sound bundles. Keep them out of Git, or document where each contributor gets them.

## Character animation

1. Rigged CC0 characters with animation sets (Quaternius, Kenney): safe to publish.
2. Mixamo: quick auto-rig and clips for your game build; raw files stay private.
3. Your own: Blender with Rigify, or motion captured by you.

Retarget with the engine's tools (Godot: skeleton profile and BoneMap on import; Unity: Humanoid avatar; Unreal: IK Retargeter).

## After downloading

Add a row to `assets/ledger.csv` (path, source, author, license, URL) before using the file, then `ogs-core:licenses`. Downloading happens only with the person's agreement; say which file, from where and how large.
