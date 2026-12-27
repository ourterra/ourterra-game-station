---
name: loop
description: Build, play, observe and improve a game in passes until a budget ends. Use for "make me a game".
argument-hint: '[goal] [quick|normal|deep]'
---

# Build-play-improve loop

Goal: $ARGUMENTS

For one feature or one bug use `/ogs-core:implement` or `/ogs-core:bug` instead.

## Agree the frame once
- Goal and the moment that should feel good. Engine (keep the existing one) and target device.
- Budget: quick = 3 passes, normal = 8 (default), deep = 16. A pass is one change you make and then replay. Time or usage limits override it.
- Checkpoints: may you commit to a branch `loop/<date>`? Without permission, do not commit.
- With an empty folder and an open brief, pick an original direction, say which in one line, and start.

## Start the journal

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/journal.py" init --goal "..." --budget 8
```

On Windows use `py -3` instead of `python3`.

## Each pass
1. Play the current build the way a new player would: real inputs, late and wrong ones too. Web builds: `ogs-web:playtest`. Godot: run the scene and capture screenshots and logs.
2. Write down the weakest moment with evidence.
3. Change one thing that addresses it.
4. Play the same route again, plus one different route. Keep the change only if it is better; otherwise revert it.
5. Record it:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/journal.py" add --change "..." --result keep --evidence "screenshot or log or test" --next "..."
```

Order of work: broken play and lost progress, then clarity, then feel, then looks.

Stop when the budget ends, when two passes in a row bring nothing, or when a blocker needs the person. `journal.py status` shows the state and resumes after a new session.

## Hand over
The launch command or file, controls and goal, passes used, what was verified and on what, and what was not (devices you could not test). Never claim a playtest you could not run.
