# Play effect sheets (flipbooks)

`ogs-assets:textures` writes sheets for smoke, fire, explosion, dust and sparks: `<name>.png`
with 64 frames, 8 by 8, read like a page of text, and `<name>.json`:

| Field | Meaning |
|---|---|
| `columns`, `rows`, `frames`, `fps`, `loop` | How to play it |
| `blend` | `mix`: has alpha and covers what is behind it. `add`: light on black, without alpha |
| `size_m` | Width of a frame in metres |
| `pivot` | Where the effect starts, from the lower left corner of the frame, 0 to 1 |

The effects are not lit by the scene. Tint smoke and dust with the colour of the light around them,
or white smoke glows at night. For variety use other sizes, mirror some particles, or generate a
second sheet with `--seed 2`.

## Godot

No shader needed, any renderer. Effects that play once free themselves.

```gdscript
class_name Flipbook
extends GPUParticles3D
## add_child(Flipbook.create("res://assets/effects/explosion.json"))


static func create(sheet_path: String, tint := Color.WHITE) -> Flipbook:
	var facts: Dictionary = (load(sheet_path) as JSON).data
	var size: float = facts["size_m"]
	var pivot: Array = facts["pivot"]
	var adds: bool = facts["blend"] == "add"

	var material := StandardMaterial3D.new()
	material.albedo_texture = load(sheet_path.get_base_dir().path_join(facts["image"]))
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if adds else BaseMaterial3D.BLEND_MODE_MIX
	material.vertex_color_use_as_albedo = true
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	material.particles_anim_h_frames = facts["columns"]
	material.particles_anim_v_frames = facts["rows"]
	material.particles_anim_loop = facts["loop"]

	var quad := QuadMesh.new()
	quad.size = Vector2(size, size)
	quad.center_offset = Vector3(0.5 - pivot[0], 0.5 - pivot[1], 0.0) * size
	quad.material = material

	var motion := ParticleProcessMaterial.new()
	motion.gravity = Vector3.ZERO
	motion.color = tint
	motion.anim_speed_min = 1.0
	motion.anim_speed_max = 1.0

	var effect := Flipbook.new()
	effect.amount = 1
	effect.lifetime = facts["frames"] / facts["fps"]
	effect.fixed_fps = facts["fps"]
	effect.one_shot = not facts["loop"]
	effect.process_material = motion
	effect.draw_pass_1 = quad
	effect.finished.connect(effect.queue_free)
	return effect
```

Godot 4.8, Compatibility renderer: when two or more lights with shadows shine on the scene, additive
materials can ignore alpha, and empty parts of a texture show up as a bright square. These sheets
are safe because they are black there; give other additive textures a black background too.

In 2D use an `AnimatedSprite2D`, or a `Sprite2D` with `hframes` and `vframes` 8, and a
`CanvasItemMaterial` with blend mode Add for fire and sparks.

## three.js

```js
import * as THREE from 'three';

export async function loadSheet(url) {
  const address = new URL(url, location.href);
  const facts = await (await fetch(address)).json();
  const texture = await new THREE.TextureLoader().loadAsync(new URL(facts.image, address).href);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.generateMipmaps = false; // small mipmaps would mix neighbouring frames
  texture.minFilter = THREE.LinearFilter;
  return { facts, texture };
}

/** scene.add(new Flipbook(sheet)), then update(seconds) every frame until it returns false. */
export class Flipbook extends THREE.Sprite {
  constructor({ facts, texture }, tint = 0xffffff) {
    const map = texture.clone(); // the same picture on the GPU, with its own frame
    map.repeat.set(1 / facts.columns, 1 / facts.rows);
    const blending = facts.blend === 'add' ? THREE.AdditiveBlending : THREE.NormalBlending;
    super(new THREE.SpriteMaterial({ map, blending, color: tint, depthWrite: false }));
    this.facts = facts;
    this.center.set(...facts.pivot);
    this.scale.setScalar(facts.size_m);
    this.time = 0;
    this.update(0);
  }

  update(seconds) {
    const { columns, rows, frames, fps, loop } = this.facts;
    this.time += seconds;
    const passed = Math.floor(this.time * fps);
    const frame = loop ? passed % frames : Math.min(passed, frames - 1);
    this.material.map.offset.set((frame % columns) / columns, 1 - (Math.floor(frame / columns) + 1) / rows);
    if (loop || passed < frames) return true;
    this.removeFromParent();
    this.material.map.dispose();
    this.material.dispose();
    return false;
  }
}
```

## Other engines

| Engine | Settings |
|---|---|
| Phaser | `load.spritesheet` with `frameWidth` and `frameHeight` 128, `anims.create` with `frameRate`, `repeat: -1` for fire, `setBlendMode('ADD')` for `add` |
| Unity | Particle System: Texture Sheet Animation, Grid, 8 x 8, one cycle; Start Lifetime = `frames / fps`, Start Speed 0, one burst of 1. Material: URP Particles/Unlit, Transparent, Alpha or Additive |
| Unreal | Material with a `ParticleSubUV` sample, Translucent or Additive. Niagara: Sub Image Size 8 x 8, module Sub UV Animation, lifetime `frames / fps` |
| Roblox | `ParticleEmitter`: `FlipbookLayout` Grid8x8, `FlipbookMode` OneShot or Loop, `LightEmission` 1 for `add`. Upload the sheet at 1024 px, which is `--frame 128` |
| Anything else | Frame `i` is column `i % 8`, row `i / 8`, counted from the top left |

Memory of a sheet: 1024 px takes about 1 MB compressed for the GPU, 4 MB uncompressed. Use
`--frame 64` for small or distant effects.

Cost: one large puff that fills the screen is dearer than ten small ones. Keep smoke thin
near the camera, and see the budget in [SKILL.md](../SKILL.md).
