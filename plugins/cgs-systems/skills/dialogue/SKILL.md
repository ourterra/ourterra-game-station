---
name: dialogue
description: "Dialogue systems: Ink, Yarn Spinner, Dialogic, choices, state, localisation."
argument-hint: "[conversation or tool]"
---

# Dialogue

Arguments: $ARGUMENTS

Writers edit dialogue files, never code.

| Tool (MIT) | Fits |
|---|---|
| Ink (inkle) | branching prose; official Unity integration, `inkjs` for the web |
| Yarn Spinner | node-based scripts, mainly Unity, localisation support |
| Dialogic 2 | Godot add-on with a timeline editor (Godot 4.5+) |
| Own JSON or resource | a few short conversations |

Rules:

- State lives in the game (flags, inventory, relationships); dialogue reads it and requests
  changes through named functions.
- Every line has a stable ID for translation and voice files; do not build sentences from
  fragments.
- The player controls the pace: advance on input, skip, auto-advance off by default, a log of
  the last lines.
- Show speaker names, support text speed and size, subtitles for anything voiced.
- Test every branch: a script walks all choices and reports dead ends and unused lines.

Story structure and characters: `/cgs-core:narrative`; translation: `/cgs-core:localize`.
