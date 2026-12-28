# Generated street (Godot 4.8)

A street corner in which every surface, model and effect comes from the generators of `ogs-assets`.
Use it to see how the pieces fit together, or as the first scene of a game. It runs in the
Compatibility renderer, so it also works in browsers and on phones.

## Run

`ASSETS` is the folder with the `ogs-assets` scripts (`plugins/ogs-assets/scripts` in the
Ourterra Game Station repository; Python 3.9+ with `numpy` and `Pillow`).

```bash
python3 "$ASSETS/gen_textures.py" brick stone slate cobble wood --out assets/textures
python3 "$ASSETS/gen_textures.py" planks --color "#35565a" --out assets/textures
python3 "$ASSETS/gen_textures.py" plaster --color "#b7925f" --out assets/textures
python3 "$ASSETS/gen_meshes.py" props --out assets/models --textures assets/textures
python3 "$ASSETS/gen_flipbooks.py" fire smoke --out assets/effects
godot --headless --path . --import
godot --path .
```

On Windows PowerShell use `py` instead of `python3` and `$env:ASSETS` for the variable.

## What to look at

| File | Content |
|---|---|
| `street.gd` | `add_panel` keeps surfaces at 2 m per picture; `add_block`, `add_prop`, `add_lamp_light`; the street below them |
| `flipbook.gd` | plays an effect sheet with one particle, the same code as in `ogs-systems:vfx` |

Limits: the walls are flat panels without collision or a back side. Three lights cast shadows; on
weak phones keep one and let the others only glow. Before the scene grows, join panels that share a
surface into one mesh and instance repeated props.
