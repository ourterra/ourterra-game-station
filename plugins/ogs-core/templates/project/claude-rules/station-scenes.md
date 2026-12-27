---
paths:
  - "**/*.tscn"
  - "**/*.tres"
  - "**/*.unity"
  - "**/*.prefab"
  - "**/*.asset"
  - "**/*.meta"
  - "**/*.umap"
  - "**/*.uasset"
  - "**/*.collection"
  - "**/*.gui"
---

# Scene and asset files

- Godot: hand edits of `.tscn` and `.tres` are allowed when small. Never invent a `uid://` value and never write `.uid` files. Run `godot --headless --path . --import` afterwards and open the scene to check it.
- Unity: do not hand-edit `.unity`, `.prefab` or `.asset` while an editor is reachable; use the editor or Unity CLI. Keep `guid` and `fileID` values. Never delete or write `.meta` files.
- Defold: `.collection`, `.go` and `.gui` are text. Make small edits only, keep absolute resource paths valid and check the build afterwards.
- Unreal: `.uasset` and `.umap` are binary. Change them only through the editor or Unreal MCP.
- After any scene change, run the scene or a headless check and report what was checked.
