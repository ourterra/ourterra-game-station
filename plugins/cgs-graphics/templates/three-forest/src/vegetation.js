// The forest: a few GLB models drawn thousands of times with InstancedMesh.
// Instances are grouped in tiles so that whole tiles are culled and switch LOD.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { fbm, random } from './noise.js';
import { SIZE, WATER_LEVEL, height, streamZ, trailX } from './world.js';
import { scatter } from './terrain.js';

const TREES = ['spruce_1', 'spruce_2', 'pine_1', 'pine_2'];
const FILES = [...TREES.flatMap((name) => [name, `${name}_lod1`]),
  'rock_1', 'rock_2', 'rock_1_lod1', 'rock_2_lod1', 'fern_1', 'fern_2', 'grass_1', 'grass_2'];
const WIND = { bark: [1, 0], needles: [1, 1], fern: [7, 0.5], grass: [16, 0.7] };

export async function loadModels(base, tier, time) {
  const loader = new GLTFLoader();
  const shared = new Map();
  const loaded = await Promise.all(FILES.map(async (name) => {
    const gltf = await loader.loadAsync(`${base}models/${name}.glb`);
    const parts = [];
    gltf.scene.traverse((object) => {
      if (!object.isMesh) return;
      // Every file references the same textures: keep one material per name.
      const key = object.material.name;
      if (!shared.has(key)) shared.set(key, prepareMaterial(object.material, tier, time));
      parts.push({ geometry: object.geometry, material: shared.get(key) });
    });
    return [name, parts];
  }));
  return Object.fromEntries(loaded);
}

function prepareMaterial(material, tier, time) {
  const name = material.name;
  material.envMapIntensity = 0.85;
  if (name === 'needles' || name === 'fern' || name === 'grass') {
    material.alphaTest = 0.35;
    material.side = THREE.DoubleSide;
    material.alphaToCoverage = tier.msaa > 0;
  }
  if (name === 'bark') {
    material.color.setScalar(0.85);
    material.roughness = 0.72; // wet bark
  }
  if (name === 'rock') {
    material.color.setScalar(0.7); // wet stone is darker and shinier
    material.roughness = 0.45;
  }
  if (WIND[name]) addWind(material, name, time);
  return material;
}

// Mipmaps average the alpha away and far trees turn see-through: give it back.
const KEEP_COVERAGE = /* glsl */ `#include <map_fragment>
  #ifdef USE_MAP
    vec2 texel = vMapUv * vec2(textureSize(map, 0));
    float mip = max(0.0, 0.5 * log2(max(dot(dFdx(texel), dFdx(texel)), dot(dFdy(texel), dFdy(texel)))));
    diffuseColor.a *= 1.0 + mip * 0.3;
  #endif`;

function addWind(material, name, time) {
  const [strength, flutter] = WIND[name];
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = time;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform float uTime;')
      .replace('#include <begin_vertex>', /* glsl */ `#include <begin_vertex>
        #ifdef USE_INSTANCING
          vec3 root = instanceMatrix[3].xyz;
          float gust = sin(uTime * 0.9 + root.x * 0.11 + root.z * 0.07) + 0.4 * sin(uTime * 2.1 + root.z * 0.4);
          float bend = max(transformed.y, 0.0);
          transformed.x += gust * bend * bend * ${(strength * 0.0011).toFixed(5)};
          transformed.z += gust * bend * bend * ${(strength * 0.0006).toFixed(5)};
          transformed += objectNormal * sin(uTime * 5.0 + dot(position, vec3(7.0, 5.0, 3.0)) + root.x) * ${(flutter * 0.012).toFixed(4)};
        #endif`);
    if (name !== 'bark') {
      // Foliage normals point outwards on both sides, so do not flip them for back faces.
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);')
        .replace('#include <map_fragment>', KEEP_COVERAGE);
    }
  };
  material.customProgramCacheKey = () => `wind-${name}`;
}

export function plantTrees(tier) {
  const rng = random(7);
  const trees = [];
  const spacing = 4.2;
  for (let gz = -SIZE / 2; gz < SIZE / 2; gz += spacing) {
    for (let gx = -SIZE / 2; gx < SIZE / 2; gx += spacing) {
      const x = gx + rng() * spacing * 0.9;
      const z = gz + rng() * spacing * 0.9;
      const [keep, type, variant, size, turn, thin] = [rng(), rng(), rng(), rng(), rng(), rng()];
      const toTrail = Math.abs(x - trailX(z));
      if (toTrail < 2.4 + 1.6 * (0.7 + size * 0.6) || Math.abs(z - streamZ(x)) < 3.5) continue; // keep crowns off the path
      if (keep > 0.3 + 1.2 * fbm(x * 0.05, z * 0.05, 21, 3)) continue;
      if (toTrail > 20 && thin > tier.trees) continue;
      const kind = `${type < 0.62 ? 'spruce' : 'pine'}_${variant < 0.5 ? 1 : 2}`;
      trees.push({ x, z, kind, scale: 0.7 + size * 0.6, turn: turn * Math.PI * 2 });
    }
  }
  for (let i = 0; i < 280; i += 1) {
    const z = rng() * 180 - 110;
    const x = trailX(z) + (rng() < 0.5 ? -1 : 1) * (2.5 + rng() * 6);
    const scale = 0.1 + rng() * 0.22;
    const turn = rng() * Math.PI * 2;
    if (Math.abs(z - streamZ(x)) < 3) continue;
    trees.push({ x, z, kind: 'spruce_2', scale, turn });
  }
  return trees;
}

/** Group items by tile; each tile holds instanced meshes for one or two levels of detail. */
function buildTiles(scene, models, items, { tileSize, lods, shadows, farShadows = true }) {
  const tiles = new Map();
  for (const item of items) {
    const key = `${Math.floor(item.x / tileSize)},${Math.floor(item.z / tileSize)}`;
    if (!tiles.has(key)) tiles.set(key, new Map());
    const byKind = tiles.get(key);
    if (!byKind.has(item.kind)) byKind.set(item.kind, []);
    byKind.get(item.kind).push(item);
  }
  const matrix = new THREE.Matrix4();
  const rotation = new THREE.Quaternion();
  const up = new THREE.Vector3(0, 1, 0);
  const tint = new THREE.Color();
  const result = [];
  for (const [key, byKind] of tiles) {
    const [tx, tz] = key.split(',').map(Number);
    const tile = { centreX: (tx + 0.5) * tileSize, centreZ: (tz + 0.5) * tileSize, half: tileSize / 2, levels: lods.map(() => []) };
    for (const [kind, list] of byKind) {
      lods.forEach((suffix, level) => {
        for (const part of models[`${kind}${suffix}`]) {
          const mesh = new THREE.InstancedMesh(part.geometry, part.material, list.length);
          list.forEach((item, index) => {
            rotation.setFromAxisAngle(up, item.turn);
            matrix.compose(new THREE.Vector3(item.x, item.y ?? height(item.x, item.z) - 0.05, item.z), rotation,
              new THREE.Vector3(item.scale, item.scaleY ?? item.scale, item.scale));
            mesh.setMatrixAt(index, matrix);
            const n = fbm(item.x * 0.3, item.z * 0.3, 77, 2);
            mesh.setColorAt(index, tint.setRGB(0.8 + n * 0.45, 0.85 + n * 0.3, 0.8 + n * 0.25));
          });
          mesh.castShadow = shadows && (level === 0 || farShadows);
          mesh.receiveShadow = true;
          mesh.computeBoundingSphere();
          scene.add(mesh);
          tile.levels[level].push(mesh);
        }
      });
    }
    result.push(tile);
  }
  return result;
}

export function buildForest(scene, models, trees, tier) {
  const rng = random(19);
  const ferns = scatter(rng, Math.round(2600 * tier.ferns), 13, trailX, 1.9)
    .filter((p) => Math.abs(p.z - streamZ(p.x)) > 2.7)
    .map((p) => ({ ...p, kind: rng() < 0.5 ? 'fern_1' : 'fern_2', scale: 0.45 + rng() * 0.7, turn: rng() * 6.28 }));
  const grass = scatter(rng, Math.round(8000 * tier.grass), 4.5, trailX, 1.3)
    .filter((p) => Math.abs(p.z - streamZ(p.x)) > 2.2)
    .map((p) => ({ ...p, kind: rng() < 0.5 ? 'grass_1' : 'grass_2', scale: 0.4 + rng() * 0.75, turn: rng() * 6.28 }));
  const rocks = [];
  for (let i = 0; i < 260; i += 1) {
    const x = rng() * 90 - 45;
    const onStream = i < 150;
    const z = onStream ? streamZ(x) + (rng() < 0.5 ? -1 : 1) * (1.6 + rng() * 2.4) : rng() * 140 - 90;
    const px = onStream ? x : trailX(z) + (rng() < 0.5 ? -1 : 1) * (2 + rng() * 9);
    if (Math.abs(px - trailX(z)) < 1.8) continue;
    rocks.push({ x: px, z, kind: rng() < 0.5 ? 'rock_1' : 'rock_2', scale: 0.2 + rng() ** 2 * 0.9, turn: rng() * 6.28 });
  }
  // Stepping stones where the trail fords the stream.
  const fordZ = streamZ(trailX(-18));
  for (let i = 0; i < 6; i += 1) {
    const z = fordZ + 2.2 - i * 0.85;
    rocks.push({ x: trailX(z) + (i % 2 ? 0.28 : -0.2), z, y: WATER_LEVEL - 0.12, kind: i % 2 ? 'rock_2' : 'rock_1',
      scale: 0.5, scaleY: 0.34, turn: i * 2.1 });
  }

  const options = { tileSize: 40, lods: ['', '_lod1'], shadows: true, farShadows: tier.farShadows };
  const trunks = buildTiles(scene, models, trees, options);
  const stones = buildTiles(scene, models, rocks, options);
  const plants = buildTiles(scene, models, [...ferns, ...grass], { tileSize: 20, lods: [''], shadows: false });

  const distance = (tile, position) => Math.hypot(Math.max(Math.abs(tile.centreX - position.x) - tile.half, 0),
    Math.max(Math.abs(tile.centreZ - position.z) - tile.half, 0));
  return {
    counts: { trees: trees.length, ferns: ferns.length, grass: grass.length, rocks: rocks.length },
    /** Show the detailed model near the camera, the simple one further away. */
    update(position) {
      for (const tile of [...trunks, ...stones]) {
        const near = distance(tile, position) < tier.lod;
        tile.levels[0].forEach((mesh) => { mesh.visible = near; });
        tile.levels[1].forEach((mesh) => { mesh.visible = !near; });
      }
      for (const tile of plants) {
        const visible = distance(tile, position) < tier.plantDistance;
        tile.levels[0].forEach((mesh) => { mesh.visible = visible; });
      }
    },
  };
}
