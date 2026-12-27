---
name: changelog
description: Changelog and player patch notes from git history.
argument-hint: "[from..to]"
disable-model-invocation: true
---

# Changelog

Range: $ARGUMENTS (default: last tag to HEAD)

1. Read the commits and, where messages are unclear, the diffs.
2. `CHANGELOG.md`: Added, Changed, Fixed, Removed, Security.
3. Patch notes for players: what they will notice, in plain words, no internal names, spoilers marked.
4. Do not include anything that has not shipped in the range. Ask about unclear items.
5. Show the drafts and save after approval.
