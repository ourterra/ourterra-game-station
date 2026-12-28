# Rainy forest (Godot 4.8)

The same scene as the three.js template, built with engine features: MultiMesh, PBR
materials, an HDR sky, soft shadows, SSR, SSAO, SDFGI, volumetric fog with a `FogVolume`
mist, a reflection probe for the stream, a refracting stream and a colour grading LUT. The scene is
built in code (`scripts/forest.gd`), so every setting is readable in one place.

## Run

`ASSETS` is the folder with the `ogs-assets` scripts (`plugins/ogs-assets/scripts` in the
Ourterra Game Station repository; Python 3.9+ with `numpy` and `Pillow`).

```bash
python3 "$ASSETS/gen_textures.py" mud moss leather --size 1024 --out assets/textures
python3 "$ASSETS/gen_meshes.py" nature --out assets/models --textures assets/textures
python3 "$ASSETS/gen_sky.py" --preset storm --out assets/sky
python3 "$ASSETS/gen_lut.py" storm --out assets/lut
python3 "$ASSETS/gen_audio.py" rain wind thunder step_mud --out assets/audio
godot --headless --path . --import
godot --path .
```

On Windows PowerShell use `py` instead of `python3` and `$env:ASSETS` for the variable.

## Controls

Drag to look, `WASD` or arrows to walk, `C` auto-walk, `Q` next quality tier, `M` mute.
Keys `1`–`5` switch fog, rain, colour grading, shadows and bloom off and on. Touch
screens get buttons.

`F3`, or four quick taps in the top left corner, opens a panel that measures frame times on this
device and copies or saves a report. Measure an exported release build.

Arguments after `--`: `--quality=low|medium|high`, `--off=fog,rain`, `--z=-10`,
`--yaw=0.5`, `--pitch=-0.3`, `--screenshot=/path/shot.png --frames=12` (renders and
quits, for tests; give the reflection probe at least 8 frames).

## Renderers

| Tier | Renderer it needs | Adds |
|---|---|---|
| low | any, including Compatibility (web) | distance and height fog, soft rain, reflection probe |
| medium | Forward+ | volumetric fog and mist, SSAO, SSR, PCSS shadows, MSAA 4x |
| high | Forward+ | SDFGI global illumination, denser forest, larger shadow atlas |

Computers start in `medium`; try `high` with `Q` or `--quality=high` on a strong GPU. Phones and
Compatibility builds start in `low`. Without Forward+ the advanced effects switch off automatically.

## Web export

Install the export templates once (Editor → Manage Export Templates), then:

```bash
mkdir -p build/web
godot --headless --path . --export-release "Web" build/web/index.html
python3 -m http.server 8000 --directory build/web
```

Web builds use the Compatibility renderer, so they look like the `low` tier. That renderer
expects sRGB from sky shaders, which `shaders/sky.gdshader` handles; keep that block if you
change the sky. The export leaves out files the scene does not use. Smaller textures
(`gen_textures.py --size 512`) give a smaller download.

## Limits

- The tiers were checked with software rendering only, and `high` was too slow there to
  produce a picture. Measure the frame rate on your target devices before relying on them.
- The mist is a `FogVolume`, which exists in Forward+ only.
- The reflection probe is captured once; moving objects do not appear in reflections.
