---
name: perf
description: Find and fix frame drops, memory, loading time or build size problems.
argument-hint: "[symptom]"
---

# Performance

Symptom: $ARGUMENTS

1. Targets come from `design/performance-budget.md`. If it is missing, agree on device and numbers first.
2. Measure on the target device with a release-like build. Editor numbers only show direction. The browser and Godot starters contain a panel that records a report on the device (`ogs-web:playtest`, `ogs-godot:test`).
3. Locate: CPU (scripts, physics, AI, draw calls) or GPU (fill rate, shaders, shadows, overdraw)? Lower the resolution: if frames recover, it is the GPU.
4. Fix the largest item first, one change at a time, and measure again.
5. Typical wins: instancing and batching, LODs and visibility ranges, culling, texture compression and mipmaps, fewer shadow casters, smaller effect buffers, pooling, spreading work over frames.
6. Report a before/after table with the quality cost, and what remains unmeasured.

Turn effects down in the order of the fallbacks noted in `docs/render-plan.md` (`ogs-graphics:render-plan`).
