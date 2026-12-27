---
name: procgen
description: "Procedural generation: seeds, noise, dungeons, wave function collapse, validation."
argument-hint: "[what to generate]"
---

# Procedural generation

Arguments: $ARGUMENTS

| Content | Technique |
|---|---|
| Terrain, clouds, textures | layered noise, domain warping (`cgs-graphics:materials`) |
| Rooms and corridors | binary space partition, or random rooms joined by a spanning tree |
| Tile maps with local rules | wave function collapse with backtracking |
| Caves | cellular automata, then remove unreachable pockets |
| Item and enemy placement | weighted tables, Poisson-disc spacing, difficulty budget |

Rules:

- One seed per run, one generator per system: adding a random call in loot must not change the
  map. Show the seed to players and put it in bug reports.
- Generate, then validate (exit reachable, keys before doors, budgets respected); reject and
  retry with the next seed, with a retry limit and a safe fallback.
- Hand-made pieces combined by rules beat pure noise for places people remember.
- Test a thousand seeds headless and report failures and outliers.

Seeded streams in GDScript:

```gdscript
extends Node

var streams: Dictionary = {}


func setup(run_seed: int, names: Array[StringName]) -> void:
	for stream_name in names:
		var rng := RandomNumberGenerator.new()
		rng.seed = hash("%d/%s" % [run_seed, stream_name])
		streams[stream_name] = rng


func roll_weighted(stream_name: StringName, weights: PackedFloat32Array) -> int:
	var rng: RandomNumberGenerator = streams[stream_name]
	return rng.rand_weighted(weights)
```

And in JavaScript, where `Math.random` cannot be seeded:

```js
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
```
