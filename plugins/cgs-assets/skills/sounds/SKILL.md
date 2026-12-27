---
name: sounds
description: Synthesize game sound effects and seamless ambience loops (rain, wind, thunder, footsteps, UI).
argument-hint: "[sound names] [--variants 3]"
---

# Generate sounds

Arguments: $ARGUMENTS

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/gen_audio.py" all --out assets/audio
```

On Windows use `py -3` instead of `python3`.

16-bit mono WAV at 44.1 kHz. Loops: `rain`, `wind` (files end in `_loop`). One-shots: `thunder`, `step_mud`, `step_leaves`, `pickup`, `coin`, `jump`, `hit`, `explosion`, `ui_click`, `ui_confirm`.

- `--variants 3` writes several takes of each one-shot; play a random one and vary pitch by a few percent so footsteps do not sound mechanical.
- Mono is right for positional sounds; the engine places them in space.
- Engine loop settings: Godot, set loop mode in the Import dock; Unity, `AudioSource.loop`; Unreal, "Looping" on the sound wave; web, `AudioBufferSourceNode.loop = true`.
- Ship OGG or AAC for size (`ffmpeg -i rain_loop.wav -c:a libvorbis rain_loop.ogg`). MP3 adds silence at the edges and breaks seamless loops.

These are synthesized placeholders of usable quality, not recordings. You can inspect levels and duration but cannot hear them: ask the person to listen before calling the audio done. Music is out of scope here: see `cgs-assets:ai-generation` or a licensed track.
