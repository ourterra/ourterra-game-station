---
name: doctor
description: Check installed engines and game tools and what is missing for this project.
---

# Doctor

1. Run the check (read-only):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py" --target .
```

On Windows use `py -3` instead of `python3`.

2. Explain only what matters for this project's engine and platforms. For each missing tool give one line: what it is for, and the official place to get it.
3. Do not install anything without asking. Prefer official installers and package managers; never pipe a downloaded script into a shell.
4. Note anything the script could not determine as NOT CHECKED. A tool not found on `PATH` may still be installed elsewhere; ask for its path and set `GODOT_BIN`, `UNITY_EDITOR` or `UE_ROOT`.
