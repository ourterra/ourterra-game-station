---
name: navigation
description: "Pathfinding with Recast/Detour navmeshes: baking, agents, avoidance, links."
argument-hint: "[level or agent]"
---

# Navigation

Arguments: $ARGUMENTS

Use a grid and A* for tile games; use a navigation mesh (Recast) for free 3D movement.

1. Write down the agent sizes: radius, height, step height, maximum slope. Bake one mesh per
   very different size.
2. Bake from collision geometry, not from visual meshes.
3. Gaps, jumps, ladders and doors are explicit links, not holes in the mesh.
4. Query rarely: repath when the target moved enough, a few agents per frame.
5. Draw the mesh and the current paths in debug builds; most bugs are visible at once.

| Engine | Tools |
|---|---|
| Godot | `NavigationRegion3D` (bakes with Recast), `NavigationAgent3D`: set `target_position`, call `get_next_path_position()` every physics frame; `avoidance_enabled` with `velocity_computed` |
| Unity | AI Navigation package: `NavMeshSurface`, `NavMeshAgent`, `NavMeshObstacle`, `NavMeshLink` |
| Unreal | `NavMeshBoundsVolume`, Recast NavMesh settings, AI Move To, Nav Link Proxy |
| Web | `recast-navigation` (Recast and Detour in WebAssembly, with three.js helpers) |

## Web example (recast-navigation 0.44, tested in Node)

Sizes in the generator config are counted in cells, so convert from metres.

```js
import { init, NavMeshQuery } from 'recast-navigation';
import { generateSoloNavMesh } from 'recast-navigation/generators';

export async function buildNavigation(positions, indices, agent = { radius: 0.4, height: 1.8, climb: 0.4 }) {
  await init();
  const cs = 0.2; // cell size in metres
  const ch = 0.1; // cell height in metres
  const { success, navMesh, error } = generateSoloNavMesh(positions, indices, {
    cs,
    ch,
    walkableSlopeAngle: 45,
    walkableHeight: Math.ceil(agent.height / ch),
    walkableClimb: Math.floor(agent.climb / ch),
    walkableRadius: Math.ceil(agent.radius / cs),
  });
  if (!success) throw new Error(error);
  const query = new NavMeshQuery(navMesh);
  return (from, to) => {
    const result = query.computePath(from, to);
    return result.success ? result.path : [];
  };
}
```

Test: a path across the whole level, one to an unreachable point, and a crowd in a doorway.
