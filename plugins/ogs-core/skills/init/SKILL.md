---
name: init
description: Install station rules, safety settings and templates into this game folder.
argument-hint: "[godot|unity|unreal|web|defold|roblox|love|bevy|pygame|ebitengine]"
disable-model-invocation: true
---

# Initialize a project

Arguments: $ARGUMENTS

The installer only adds. It never overwrites a file; it appends missing lines to `.gitignore` and `.gitattributes` and merges the deny list into an existing `.claude/settings.json`.

1. Decide the engine from the argument or the folder. If unclear, ask.
2. Preview:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init_project.py" --engine <engine> --target . 
```

3. Show the person the list of files that would be created or changed, and anything skipped.
4. After explicit approval, run the same command with `--apply`.
5. Then:
   - Fill the placeholders in `CLAUDE.md` (project name, engine version from the real project, platforms, run and test commands) with the person.
   - If `git` is not initialized, propose `git init`. For binary assets propose `git lfs install` when Git LFS is available.
   - Offer `/ogs-core:brief` if `design/brief.md` is still the empty template.

On Windows use `py -3` or `python` instead of `python3`. If neither exists, say so and list the template folder `${CLAUDE_PLUGIN_ROOT}/templates/project` for manual copying.
