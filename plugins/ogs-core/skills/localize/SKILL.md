---
name: localize
description: Extract strings, set up translations, check fonts and layouts.
argument-hint: "[languages]"
---

# Localization

Languages: $ARGUMENTS

1. Find hardcoded user-facing text and move it to keys (Godot translation CSV/PO, Unity Localization package, Unreal FText and string tables, web JSON with ICU-style plurals).
2. Keep the source language as the reference file; add context and length limits for translators.
3. Handle plurals, gender and number/date formats; never build sentences from fragments.
4. Pseudolocalize to catch clipped text and hardcoded strings.
5. Check fonts for required scripts and their embedding license.
6. Test every language on the smallest screen.

Mark machine translations as unreviewed. Keep keys stable; do not rename them without migrating all files.
