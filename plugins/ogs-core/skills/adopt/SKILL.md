---
name: adopt
description: Bring an existing game project into the station without overwriting its files.
argument-hint: "[focus area]"
disable-model-invocation: true
---

# Adopt an existing project

Focus: $ARGUMENTS

Read first, change later.

1. **Survey**: engine and version, platforms, folder layout, language, size, tests, CI, version control, third-party add-ons and their licenses, where tunable data lives.
2. **Run what exists**: open or check the project headlessly if the engine is installed (see the engine plugin's test skill). Record errors that already exist so they are not blamed on later changes.
3. **Gap report** as a table: topic, state (OK / missing / risky / NOT CHECKED), why it matters, smallest next step. Cover brief, design docs, architecture, performance budget, tests, asset ledger, secrets in repository, ignored build folders, Git LFS.
4. **Proposal**: which station files to add now. Keep the project's structure; point rules at its real paths.
5. After approval run `/ogs-core:init` and then adjust the `paths:` globs in `.claude/rules/` to the real layout.
6. Reverse-document only what the next task needs: a short `design/brief.md` and one page of architecture notes. Mark guesses as guesses and ask the person to confirm them.
