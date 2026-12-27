# Serious simulation and training

**Promise:** Practise safely what is risky or costly in real life.  
**Study:** professional flight training simulators, Keep Talking and Nobody Explodes  
**Common mixes:** simulation, puzzle, educational  
**Engine fit:** Unity, Unreal or Godot; a web build for procedure trainers

## Core loop

- Moment: make a decision under realistic conditions.
- Session: one scenario with a debrief.
- Long term: scenario library with measurable progress.

## Build in this order

1. Scenarios designed with subject experts.
2. Procedures and states that match reality.
3. Logging of decisions for debrief.
4. Reset and replay with variations.
5. Clear statement of what the simulation does not cover.

## Starting values

Starting points for a first prototype, not standards. Tune them in playtests.

| Value | Start with | Why |
|---|---|---|
| Scenario length | 10 to 20 min | focused practice |
| Debrief | right after | learning fixes in |
| Variation | changes per run | no memorised answers |

## Design rules

- Experts validate the content; record who and when.
- Never present simplifications as real procedure.
- Feedback explains consequences.
- Personal performance data needs a legal basis and consent.

## Traps

| Symptom | Likely cause | Fix |
|---|---|---|
| Unrealistic behaviour | built without experts | review loops with practitioners |
| Trained wrong habits | game shortcuts | mirror the real procedure |
| Hardware mismatch | assumed devices | test on the actual training hardware |
| Privacy and works council issues | performance tracking | agree rules before launch |

## Data model

- Scenario: steps, states, allowed actions, scoring rules, expert sign-off.
- Decision log.

## Technical notes

- Scenario definitions as data, versioned and reviewable.
- Export logs in an open format.
- Offline operation where networks are restricted.

## Tests to write first

- Valid procedure sequences pass and forbidden ones are flagged.
- The log reproduces the session.
- Changed content needs a new sign-off record.

## First prototype

One scenario reviewed by one expert.

**Done when:** The expert agrees the key decision is realistic.

## Playtest

- Mistakes that match real-world mistakes.
- Debrief usage.
- Trainer feedback.

## Art and audio

- Fidelity where it matters for the decision, simple elsewhere.
- Audio cues from real situations where allowed.
- Clear UI for states.

## Accessibility

- Accessibility requirements of the organisation.
- Adjustable pace.
- Text alternatives for audio.

## Cost and cut list

- Expensive: expert time and validation.
- Cut first: scenario count; keep one accurate.

## Station skills

`cgs-systems:patterns`, `cgs-systems:ui`, `cgs-systems:saves`, `cgs-core:privacy`, `cgs-core:security`
