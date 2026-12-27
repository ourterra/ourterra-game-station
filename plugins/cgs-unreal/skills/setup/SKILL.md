---
name: setup
description: Set up an Unreal Engine 5 project with Epic's Unreal MCP plugin, Git LFS and settings.
argument-hint: "[project path]"
---

# Unreal project setup

Arguments: $ARGUMENTS

1. Read `EngineAssociation` in the `.uproject`. For a new project agree on the installed 5.x
   version and on C++ or Blueprint only.
2. Epic publishes a plugin that drives the running editor through Unreal MCP (experimental).
   Propose it and install only after a yes:

```text
/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official
```

   It needs the editor plugins ModelContextProtocol and AllToolsets enabled and the server
   started (`ModelContextProtocol.StartServer`).
3. **Security:** the MCP server has no authentication. Keep it bound to this machine, never
   forward or expose the port, and save the project before bulk changes.
4. Run `/cgs-core:init unreal` for `.gitignore`, `.gitattributes` and rules. `.uasset` and
   `.umap` are binary: use Git LFS, and file locking (`git lfs lock`) or one owner per asset
   in teams.
5. Phones: check the rendering settings early; Lumen, Nanite and virtual shadow maps are not
   for low-end devices. Agree on targets with `cgs-graphics:render-plan`.
6. Check the result with `cgs-unreal:check`.
