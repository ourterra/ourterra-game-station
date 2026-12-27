---
name: bug
description: Report, reproduce and fix a bug with a regression test; triage open bugs.
argument-hint: "<symptom or 'triage'>"
---

# Bug

Input: $ARGUMENTS

## New bug
1. Record: title, build and platform, steps, expected, actual, frequency, severity (S1 crash or data loss, S2 blocks play, S3 wrong but playable, S4 cosmetic). Save to `production/bugs/BUG-<n>.md`.
2. Reproduce. If you cannot, list what you tried and what data you need (log, save file, device).
3. Find the cause before changing code. State the evidence.
4. Write a test that fails, fix, watch it pass, check nearby behavior.
5. Update the report with cause, fix and verification. Fixed on device or only in editor? Say which.

## Triage
Order by severity, then frequency, then fix risk. Close duplicates with a link. For each S1/S2 propose the next action.
