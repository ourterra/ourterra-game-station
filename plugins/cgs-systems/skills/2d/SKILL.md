---
name: 2d
description: "2D games: sprites, pixel art settings, tilemaps, parallax, 2D cameras and physics."
argument-hint: "[feature]"
---

# 2D

Arguments: $ARGUMENTS

Decide the art scale first: the base resolution (for pixel art, such as 320x180) and how many
pixels make one world unit. Changing it later means redoing art and physics values.

| Topic | Godot 4 | Unity 6 | Unreal 5 | Web |
|---|---|---|---|---|
| Tiles | `TileMapLayer` with a `TileSet` | Tilemap, Rule Tiles | Paper2D (limited) | Phaser Tilemap, Tiled JSON |
| Sprites | `Sprite2D`, `AnimatedSprite2D` | Sprite Renderer, Sprite Atlas | Paper2D sprites | Phaser sprites |
| Parallax | `Parallax2D` | camera-relative layers | layers | `scrollFactor` |
| Physics | `CharacterBody2D`, `Area2D` | 2D physics | not its strength | Arcade or Matter physics |

Pixel art:

- Nearest filtering: Godot `rendering/textures/canvas_textures/default_texture_filter` =
  Nearest; Unity filter mode Point with Pixel Perfect Camera; CSS `image-rendering: pixelated`.
- Integer scaling and pixel snapping (Godot `rendering/2d/snap/snap_2d_transforms_to_pixel`);
  keep the camera on whole pixels.
- No rotation or uneven scaling of pixel sprites unless it is the style.

Levels:

- Collision from tile data, not from hand-placed shapes.
- One atlas per theme; pad or extrude tiles so edges do not bleed.
- Keep level data in a format a designer can edit (engine tilemap or Tiled).

For Unity 2D tasks prefer the official Unity plugin's skills; for Phaser, the official Phaser
skills (`phaserjs/skills`).
