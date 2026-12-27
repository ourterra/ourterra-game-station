---
name: setup
description: Set up a Unity 6 project with the official Unity plugin, Git settings and render pipeline.
argument-hint: "[project path]"
---

# Unity project setup

Arguments: $ARGUMENTS

1. Read `ProjectSettings/ProjectVersion.txt`. For a new project agree on a Unity 6 version the
   person has installed (Unity Hub).
2. Unity publishes an official plugin with its own editor skills and tooling (Unity 6.0 or
   later, Unity Companion License). Propose it and install only after a yes:

```text
/plugin marketplace add Unity-Technologies/unity-agent-plugin
/plugin install unity@unity-agent-plugin
```

   Where it covers a task (UI, physics, localisation, builds through the Unity CLI), follow it.
3. Render pipeline: URP for new projects (phones to PC). HDRP is deprecated; keep it only in
   projects that already use it.
4. Editor settings that teams need: Asset Serialization `Force Text`, Version Control
   `Visible Meta Files`, Input System package for new input code.
5. Run `/ogs-core:init unity` for `.gitignore`, `.gitattributes` and rules, then add smart
   merge for scenes and prefabs:

```ini
# .gitattributes
*.unity merge=unityyamlmerge eol=lf
*.prefab merge=unityyamlmerge eol=lf
*.asset merge=unityyamlmerge eol=lf
```

```bash
# once per machine; point to UnityYAMLMerge inside the installed editor (Editor/Data/Tools)
git config merge.unityyamlmerge.name "Unity SmartMerge"
git config merge.unityyamlmerge.driver '"<path>/UnityYAMLMerge" merge -p %O %B %A %A'
```

6. Check the result with `ogs-unity:check`.
