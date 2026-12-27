---
name: conventions
description: Unreal Engine 5 C++ and Blueprint conventions. Use when writing or reviewing Unreal work.
---

# Unreal conventions

Follow the project's existing conventions first. Where there are none:

## Split

- C++ for systems, data types and anything performance-critical or reused; Blueprints for
  wiring, tuning and content. Expose C++ to designers with `UPROPERTY` and `UFUNCTION`.
- Data in Data Assets and Data Tables, not in constants inside graphs.

## C++

- `UPROPERTY()` on every member that holds a `UObject` pointer (`TObjectPtr`), or garbage
  collection can free it.
- No `Tick` unless needed; use timers and events.
- Soft references (`TSoftObjectPtr`) for large content, loaded asynchronously.
- `IsValid()` before using pointers that can be destroyed.
- Log with your own category, not `LogTemp`.

A short example: [references/code.md](references/code.md).

## Content

- Prefixes: `BP_`, `WBP_`, `M_`, `MI_`, `T_`, `SM_`, `SK_`, `ABP_`, `NS_`, `DT_`.
- Folders per feature; no spaces or non-ASCII characters in names.
- Move and rename in the editor, then fix up redirectors.
- One File Per Actor (World Partition) reduces map conflicts.

## Editor

Binary assets are changed only through the editor or Unreal MCP. Read API headers of the
installed engine instead of relying on memory: names change between 5.x versions.
