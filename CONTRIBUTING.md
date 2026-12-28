# Contributing

## Layout

```
.claude-plugin/marketplace.json   the catalogue of plugins
plugins/<name>/.claude-plugin/    plugin.json and icon
plugins/<name>/skills/<skill>/    SKILL.md, references/, scripts/
plugins/<name>/agents/            subagents
plugins/ogs-core/hooks/           session, edit guard and data checks
plugins/*/templates/              files copied into projects
docs/                             design, comparison, compatibility, teaching, release steps
evals/                            requests that should call a skill, and the script that tries them
tests/                            repository tests
```

## Rules for skills

- One job per skill. The description says when to use it, in at most 120 characters.
- All skill names and descriptions that Claude can trigger stay below 8000 characters together;
  `tests/test_structure.py` checks this.
- Skills with side effects get `disable-model-invocation: true`.
- Details go to `references/`, so `SKILL.md` stays short.
- Quote frontmatter values that contain `: `.
- State versions and dates for facts that change. Do not state what you have not checked.
- Write in English.

## Tests

```bash
python3 -m unittest discover -s tests
```

Code examples are compiled with Godot and the .NET SDK:

```bash
GODOT_BIN=/path/to/godot GODOT_NUPKGS=/path/to/GodotSharp/Tools/nupkgs python3 tests/compile_snippets.py
```

Groups without a tool are reported as skipped, not as passed.

Run the starters with their real tools (Godot 4.8 in `GODOT_BIN`; LÖVE; `BOB_JAR` and Java 25 for Defold;
Rust for Bevy; pygame-ce on Python 3.11+; Rojo, luau-lsp and Lune for Roblox; Go for Ebitengine; Node and
Playwright for Ebitengine and the web starters):

```bash
python3 tests/engine_smoke.py godot pygame love defold bevy roblox ebitengine web
```

Validate the plugins:

```bash
claude plugin validate --strict .
for p in plugins/*; do claude plugin validate --strict "$p"; done
```

## Pull requests

Every change goes through a branch and a pull request, the owner's changes too: people who install the
station get what is on `main` at that moment, so only checked work belongs there.

Keep them small. Say what you ran and what you could not check. Do not add third-party files
without their licence and a line in `THIRD_PARTY_NOTICES.md`. The only binary files are PNG and JPG
pictures (`tests/test_security.py`): models, sounds and fonts are generated or made by the person who
uses them.
