---
name: check
description: Check an Unreal project for Git LFS, generated files, redirectors and asset naming.
argument-hint: "[project path]"
---

# Unreal project check

Arguments: $ARGUMENTS

Runs without the editor and changes nothing:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" .
```

On Windows use `py -3` instead of `python3`.

Exit code 0: no errors. 1: errors. 2: not an Unreal project.

| Finding | Fix |
|---|---|
| LFS pointer | `git lfs pull`; install Git LFS first if needed |
| generated files tracked | add to `.gitignore`, then `git rm -r --cached <folder>` after the person agrees |
| not in LFS | add the lines to `.gitattributes`; moving existing history needs the person's decision |
| redirectors | in the editor: right-click the folder, Fix Up Redirectors |
| names without prefix | rename in the editor only (never in the file system), then fix redirectors |
| missing module sources | restore `Source/`, or remove the module from the `.uproject` |

This does not compile or cook. For that: `ogs-unreal:test` and `ogs-unreal:build`.
