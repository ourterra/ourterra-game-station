# Rhythm game

**Promise:** My hands dance exactly in time with the music.  
**Study:** Guitar Hero, Beat Saber  
**Common mixes:** action, party, exercise  
**Engine fit:** Godot, Unity, Phaser or LÖVE

## Core loop

- Moment: press, hold or swipe on the beat.
- Session: one song with a grade.
- Long term: harder charts, new songs, leaderboards.

## Build in this order

1. Audio clock as the single source of time, never the frame counter.
2. Latency calibration screen for audio and visuals.
3. Charts as data with beat positions.
4. Judgement windows and combo scoring.
5. Chart editor or importer.
6. Practice mode with speed and section loops.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Perfect window | plus or minus 30 to 45 ms | feels fair to skilled players |
| Good window | plus or minus 90 to 135 ms | beginners succeed |
| Note approach time | 1 to 2 s | time to read |
| Tutorial song | 60 to 90 s | short first success |

## Design rules

- Charts follow the music, not random presses.
- Difficulty adds notes in musically meaningful places.
- Every input gets immediate audio and visual feedback.
- Use only music you have the right to use.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Drift over a long song | time from frame deltas | read the audio playback position |
| Feels off on some devices | output latency | calibration and offset settings |
| Browser stutter | audio tab throttling | schedule with the audio API clock |
| Music takedown | unlicensed tracks | original or licensed music with records |

## Data model

- Chart: song, tempo, offset, notes with time and lane.
- Calibration offsets per device.
- Judgements and combo.

## Technical notes

- Schedule sounds ahead using the audio engine clock.
- Test on Bluetooth headphones: latency can exceed 100 ms.
- Keep charts in beats plus tempo map, not seconds.

## Tests to write first

- Note timing follows the audio clock, not the frame count.
- Hit windows are the same at any frame rate.
- Calibration shifts judgements by the set amount.

## First prototype

One song, one lane per finger, judgement and calibration.

**Done when:** A player retries to improve the grade.

## Playtest

- Early or late bias across players (calibration).
- Sections where combos break.
- Retry rate.

## Art and audio

- Notes clearly contrasted with the lane.
- Background reacts gently and never hides notes.
- Hit sounds optional and quiet.

## Accessibility

- Speed, window and no-fail options.
- Visual metronome.
- Colour and shape note types.

## Cost and cut list

- Expensive: music licensing and charting.
- Cut first: song count.

## Station skills

`cgs-systems:audio`, `cgs-systems:input`, `cgs-systems:feel`, `cgs-systems:saves`, `cgs-assets:sources`
