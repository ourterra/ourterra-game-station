---
paths:
  - "**/ui/**"
  - "**/UI/**"
  - "**/*.uxml"
  - "**/*.uss"
  - "**/*hud*"
  - "**/*menu*"
---

# UI

- UI reads state and sends commands; it never owns game state.
- Every visible string goes through the translation system; no string concatenation for sentences.
- Works with every input device the platforms need; visible focus for keyboard and gamepad.
- Respect safe areas; touch targets at least 44 pt (iOS) or 48 dp (Android).
- Never rely on color alone to carry meaning.
