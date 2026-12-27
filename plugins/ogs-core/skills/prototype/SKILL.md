---
name: prototype
description: Small throwaway build that answers one design or technical question.
argument-hint: "<question to answer>"
---

# Prototype

Question: $ARGUMENTS

1. Phrase the question so it can be answered yes or no, and define what you will observe.
2. Agree a time box. Use primitives, placeholder sounds and hardcoded values where that is faster.
3. Keep it in `prototypes/<name>/`, separate from game code. Production code never imports from it.
4. Build, run, and hand over with controls and what to watch.
5. Record the result in `prototypes/<name>/README.md`: question, what was built, observation, decision (keep the idea / change / drop).

A prototype that answered its question gets rebuilt properly, not promoted.

## Game jam

For a jam, agree the theme, deadline and submission rules (allowed assets, engines, AI use) first. Build the core loop and a web export in the first quarter of the time, stop adding features at three quarters, and use the rest for feel, a title screen, instructions and the upload. Check the jam's rules on AI-generated content before using any.
