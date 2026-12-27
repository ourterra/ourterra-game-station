---
name: check
description: Check a Unity project for missing meta files, duplicate GUIDs, editor code and Git problems.
argument-hint: "[project path]"
---

# Unity project check

Arguments: $ARGUMENTS

Runs without the editor and changes nothing:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_project.py" .
```

On Windows use `py -3` instead of `python3`.

Exit code 0: no errors. 1: errors. 2: not a Unity project.

| Finding | Fix |
|---|---|
| missing `.meta` | open the project in Unity so it creates them, then commit them together with the asset |
| orphan `.meta` | the asset was deleted or moved outside Unity; restore it or delete the meta in the editor |
| duplicate GUID | a file was copied with its meta; delete the copy's meta and let Unity create a new one, then check references |
| UnityEditor in runtime assembly | move to an editor assembly or wrap in `#if UNITY_EDITOR` |
| generated folder tracked | add to `.gitignore`, then `git rm -r --cached <folder>` after the person agrees |
| large file outside LFS | add the pattern to `.gitattributes`; rewriting history needs the person's decision |

This is a static check. Compilation and tests need the editor: `cgs-unity:test`.
