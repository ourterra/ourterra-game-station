---
name: genres
description: "Guides for 74 genres: core loop, build order, tuning values, traps, tests, prototype, art."
argument-hint: "[genre]"
---

# Genre guides

Arguments: $ARGUMENTS

Find the genre (or the two it mixes) in [references/index.md](references/index.md), read only
those files, then:

1. State the core loop in one sentence: what the player does every few seconds.
2. Compare "Engine fit" with the project's engine and say so if they do not match.
3. From "Build in this order", keep only what the first prototype needs.
4. Read "Traps" before planning; they are where these games usually fail.
5. Treat "Starting values" as first guesses: keep them in one tuning file and change them after
   playtests.
6. Turn "Tests to write first" into tests for the project's runner (`/cgs-core:test`).
7. Agree on the art direction with the person; for the general rules read
   [references/art-direction.md](references/art-direction.md).
8. Plan the first prototype with `/cgs-core:prototype`: one screen, placeholder art, one week.

A genre that is not listed: combine the two nearest guides and say which parts you took from each.
