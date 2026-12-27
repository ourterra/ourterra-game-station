---
name: ai-generation
description: Generate images, seamless textures, music and sound effects with local AI models in ComfyUI.
argument-hint: "[images|textures|music|sfx|3d]"
---

# Local AI generation

Arguments: $ARGUMENTS

Everything runs on the person's computer through [ComfyUI](https://github.com/Comfy-Org/ComfyUI). Model facts were checked 2026-12-27; licenses and versions change, so open the model card and license again before installing anything.

## 1. Check what is ready

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/comfy.py" check
```

On Windows use `py -3` instead of `python3`. The script looks for ComfyUI on ports 8188 and 8000; `--url` or `COMFY_URL` point elsewhere.

- No server answered: help install and start ComfyUI. Windows and macOS: Comfy Desktop from https://www.comfy.org/download. Linux: the manual install in the ComfyUI README.
- Files MISSING: show the person the files, download size and license, and ask. Download only after a clear yes; the files go into the listed folders under ComfyUI's `models`.

## 2. Generate

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/comfy.py" image "wet forest mud, top-down photo, even overcast light" --out assets/textures/mud.png --pbr
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/comfy.py" music "slow forest theme, harp and soft strings" --seconds 60 --bpm 70 --key "D minor" --out assets/audio/forest.ogg
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/comfy.py" sfx "heavy wooden door creaking open, close up" --seconds 4 --out assets/audio/door.ogg
```

| Option | Effect |
|---|---|
| `--preset z-image-turbo` | Second image model (default `flux2-klein`) |
| `--tileable` | Evens out lighting and cuts a seamless join; keeps `<name>_original.png` |
| `--pbr` | Seamless albedo plus estimated normal, ORM and height; `--directx` for Unreal |
| `--count 4` | Variations in one batch |
| `--lyrics @lyrics.txt` | Sung lyrics (music is instrumental otherwise) |
| `--seed` | Repeat a result; the seed used is printed and recorded |

`.ogg`, `.wav` and `.mp3` need ffmpeg; `.flac` does not. Existing files are kept unless `--overwrite` is given. Every file is recorded in `assets/ledger.csv` with model, license, prompt and seed.

## 3. Check the result

- Open images at the size the game shows them; tile textures 2×2. Seamless cutting suits organic surfaces; bricks or planks may need another seed or hand work.
- PBR maps are estimates from colour, not measurements; judge them in the engine under moving light.
- You cannot hear audio: ask the person to listen. Check length with ffprobe if installed.

## Models

| Preset | Model | License | Download | Hardware (vendor statements) |
|---|---|---|---|---|
| `flux2-klein` | FLUX.2 [klein] 4B distilled | Apache-2.0 | about 16 GB | about 8.4 GB GPU memory |
| `z-image-turbo` | Z-Image-Turbo | Apache-2.0 | about 21 GB | 16 GB GPU memory |
| `ace-step` | ACE-Step 1.5 turbo | MIT | one checkpoint | consumer GPU or Apple Silicon |
| `sa3-sfx` | Stable Audio 3 Small SFX | Stability AI Community License: free commercial use below USD 1M annual revenue, registration required | about 3.4 GB | runs on a CPU |
| by hand | TRELLIS.2-4B (image to 3D) | MIT; needs Meta's DINOv3 under its own license | | Linux, NVIDIA GPU with 24 GB |

Apple Silicon shares memory between system and GPU: with 16 GB expect swapping on image models.

**Do not use in the EU, UK or South Korea:** Tencent's open Hunyuan models (Hunyuan3D and others) exclude these territories in their license. FLUX.2 [klein] 9B and [dev] are non-commercial: not for a game you sell or publish.

## Rules

- Do not prompt for living artists' styles, brands or existing characters.
- AI output usually needs work: retopology and UVs for 3D, loop points for audio.
- Stores may require disclosure (Steam asks about AI content players see). Check `ogs-core:release`.
- Outputs are not automatically protected by copyright; do not promise exclusivity.
- ComfyUI has no login: keep it on this computer (do not start it with `--listen` on untrusted networks).

If the hardware is not there, say so and use the procedural generators or CC0 sources instead.
