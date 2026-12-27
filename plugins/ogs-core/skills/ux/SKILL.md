---
name: ux
description: Design HUD, menus, onboarding and input feedback for a screen or flow.
argument-hint: "<screen or flow>"
---

# UX design

Target: $ARGUMENTS

1. State the player's goal and the information they need at that moment.
2. List inputs for each platform in the brief (mouse/keyboard, gamepad, touch) and the matching button prompts.
3. Draw the flow (text diagram) and a wireframe per screen with safe areas for phones.
4. Define every state: default, focused, pressed, disabled, loading, empty, error.
5. Check: reachable by gamepad and keyboard alone; touch targets at least 44 pt / 48 dp; readable at 200% text size; no meaning carried by color alone; screen-reader labels where the engine supports them.
6. Define the first-time experience: teach by doing, one thing at a time, skippable for returning players.

Save to `design/ux/<name>.md` after approval.
