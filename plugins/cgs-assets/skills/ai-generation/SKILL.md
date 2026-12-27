---
name: ai-generation
description: Choose local AI models for images, 3D and music with their licenses and hardware needs.
disable-model-invocation: true
argument-hint: "[images|3d|music|sfx]"
---

# Local AI generation

Arguments: $ARGUMENTS

Verified 2026-12-27. Model licenses and versions change often: open the model card and LICENSE again before installing anything, and ask before downloading weights (many gigabytes).

| Need | Option | License | Needs |
|---|---|---|---|
| Images, textures, concepts | FLUX.2 [klein] **4B** (ComfyUI) | Apache-2.0 | about 13 GB GPU memory per vendor docs |
| | FLUX.2 [klein] 9B or [dev] | FLUX Non-Commercial | do not use for a game you sell or publish |
| Image to 3D | TRELLIS.2-4B (Microsoft) | MIT; needs Meta's DINOv3 under its own license | Linux, NVIDIA GPU with 24 GB or more |
| Music | ACE-Step 1.5 | MIT | consumer GPU |
| Sound effects and music | Stable Audio (open weights) | Stability Community License: free commercial use below USD 1M annual revenue | consumer GPU |

**Do not use in the EU, UK or South Korea:** Tencent's open Hunyuan models (Hunyuan3D and others) exclude these territories in their license. A hosted API has separate terms.

## Rules

- Record in the ledger: model and version as source, license, prompt in notes.
- Do not prompt for living artists' styles, brands or existing characters.
- AI output usually needs work: retopology and UVs for 3D, loop points for audio, seamless tiling for textures.
- Stores may require disclosure (Steam asks about AI content players see). Check `cgs-core:release`.
- Outputs are not automatically protected by copyright; do not promise exclusivity.

If the hardware is not there, say so and use the procedural generators or CC0 sources instead.
