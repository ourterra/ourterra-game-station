---
name: balance
description: Analyze and tune game balance from data files with seeded simulations.
argument-hint: "[system]"
---

# Balance

System: $ARGUMENTS

1. Read the data files and formulas actually used by the game, not only the design document; report differences.
2. Define what "balanced" means here: time to kill, win rate, income per minute, progression time.
3. Write a small seeded simulation script for combat, economy or drop rates; run enough iterations to see the spread, not just the average.
4. Look for dominant options, dead options, runaway loops, walls in the progression curve.
5. Propose the smallest data changes, show before/after numbers, and apply only after approval.
6. Say what only a playtest can answer.

For randomness shown to players, state the real probabilities and consider protection against long bad streaks. Do not design paid random rewards for children.
