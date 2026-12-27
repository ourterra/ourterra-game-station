---
name: audio
description: "Game audio: buses, variation, voice limits, spatial sound, adaptive music."
argument-hint: "[scene or sound]"
---

# Game audio

Arguments: $ARGUMENTS

Buses from the start: Master, Music, SFX, Ambience, UI, Voice, each with a volume slider that
is saved.

| Topic | Godot | Unity | Unreal | Web |
|---|---|---|---|---|
| Mix | `AudioServer` buses, `AudioEffectHardLimiter` on Master | Audio Mixer, snapshots | MetaSounds, Audio Modulation | Web Audio `GainNode` graph |
| Variation | `AudioStreamRandomizer` | random pitch and clip | MetaSound random nodes | random `playbackRate` |
| Voice limit | `max_polyphony` | max voices, priority | Sound Concurrency | count your sources |
| Adaptive music | `AudioStreamInteractive`, `AudioStreamSynchronized` | mixer snapshots | Quartz | schedule on `AudioContext` time |

Rules:

- Every player action has a sound within 50 ms; repeated sounds need three or more variants.
- Short effects as WAV, music and ambience as Ogg Vorbis (streamed).
- Positional sound for things in the world, plain stereo for UI and music.
- Duck music and ambience under voice and important cues.
- One loudness target for the whole game, measured (`ffmpeg -i mix.wav -af loudnorm=print_format=summary -f null -`).
- Web: start audio after the first tap or key press.
- Anything said in sound also needs a visual cue or subtitle.

Generate placeholder sounds and ambience with `cgs-assets:sounds`.
