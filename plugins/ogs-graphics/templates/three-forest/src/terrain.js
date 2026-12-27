// Ground: PBR mud and moss blended per pixel, soaked trail, puddles with rain
// rings, ambient occlusion under the canopy and caustics in the stream.
import * as THREE from 'three';
import { NOISE_GLSL, fbm } from './noise.js';
import { SIZE, WATER_LEVEL, WORLD_GLSL, height } from './world.js';

export function heightTexture(resolution = 256) {
  const data = new Uint16Array(resolution * resolution);
  for (let row = 0; row < resolution; row += 1) {
    for (let col = 0; col < resolution; col += 1) {
      const x = (col / (resolution - 1) - 0.5) * SIZE;
      const z = (row / (resolution - 1) - 0.5) * SIZE;
      data[row * resolution + col] = THREE.DataUtils.toHalfFloat(height(x, z));
    }
  }
  const texture = new THREE.DataTexture(data, resolution, resolution, THREE.RedFormat, THREE.HalfFloatType);
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

/** A cheap stand-in for global illumination: less sky light reaches the ground under trees. */
export function canopyTexture(trees, resolution = 256) {
  const cover = new Float32Array(resolution * resolution);
  const toTexel = resolution / SIZE;
  for (const tree of trees) {
    const radius = 2.8 * tree.scale * toTexel;
    const cx = (tree.x + SIZE / 2) * toTexel;
    const cz = (tree.z + SIZE / 2) * toTexel;
    for (let row = Math.max(0, Math.floor(cz - radius)); row <= Math.min(resolution - 1, Math.ceil(cz + radius)); row += 1) {
      for (let col = Math.max(0, Math.floor(cx - radius)); col <= Math.min(resolution - 1, Math.ceil(cx + radius)); col += 1) {
        const d2 = ((col - cx) ** 2 + (row - cz) ** 2) / (radius * radius);
        if (d2 < 1) cover[row * resolution + col] += 1 - d2;
      }
    }
  }
  const data = new Uint8Array(cover.length);
  for (let i = 0; i < cover.length; i += 1) data[i] = Math.round(255 * (1 - Math.min(0.6, cover[i] * 0.38)));
  const texture = new THREE.DataTexture(data, resolution, resolution, THREE.RedFormat);
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

export function createTerrain({ segments, textures, canopy, sunColor, time }) {
  const geometry = new THREE.PlaneGeometry(SIZE, SIZE, segments, segments);
  geometry.rotateX(-Math.PI / 2);
  const position = geometry.attributes.position;
  for (let i = 0; i < position.count; i += 1) {
    position.setY(i, height(position.getX(i), position.getZ(i)));
  }
  geometry.computeVertexNormals();

  const material = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      tMud: { value: textures.mud.albedo },
      tMudNormal: { value: textures.mud.normal },
      tMudOrm: { value: textures.mud.orm },
      tMoss: { value: textures.moss.albedo },
      tMossNormal: { value: textures.moss.normal },
      tMossOrm: { value: textures.moss.orm },
      tCanopy: { value: canopy },
      uTime: time,
      uWaterLevel: { value: WATER_LEVEL },
      uSunColor: { value: sunColor },
    });
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWorld;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', /* glsl */ `#include <common>
        varying vec3 vWorld;
        uniform sampler2D tMud, tMudNormal, tMudOrm, tMoss, tMossNormal, tMossOrm, tCanopy;
        uniform float uTime, uWaterLevel;
        uniform vec3 uSunColor;
        ${NOISE_GLSL}
        ${WORLD_GLSL}
        float caustics(vec2 p, float t) {
          for (int i = 1; i < 4; i++) {
            float fi = float(i);
            p += vec2(sin(p.y * 1.7 + t * 0.9 + fi), cos(p.x * 1.5 - t * 0.8 + 2.0 * fi)) / fi;
          }
          float lines = abs(sin(p.x * 2.1) + sin(p.y * 1.9));
          return pow(clamp(1.0 - lines * 0.7, 0.0, 1.0), 4.0);
        }`)
      .replace('#include <map_fragment>', /* glsl */ `
        vec2 ground = vWorld.xz;
        float toTrail = abs(ground.x - trailX(ground.y));
        float ragged = (fbm2(ground * 0.9) - 0.5) * 1.3;
        float trail = 1.0 - smoothstep(1.0, 2.1, toTrail + ragged);
        float bank = 1.0 - smoothstep(2.2, 3.8, abs(ground.y - streamZ(ground.x)) + ragged);
        float mudWeight = max(trail, bank);
        vec2 mudUv = vec2(ground.x, -ground.y) / 2.4;
        vec2 mossUv = vec2(ground.x, -ground.y) / 3.1;
        vec3 mudOrm = texture2D(tMudOrm, mudUv).rgb;
        vec3 mossOrm = texture2D(tMossOrm, mossUv).rgb;
        float rut = exp(-pow((toTrail - 0.62) / 0.24, 2.0));
        float inStream = 1.0 - smoothstep(2.4, 3.0, abs(ground.y - streamZ(ground.x)));
        float puddle = smoothstep(0.59, 0.67, fbm2(ground * 0.55 + 3.1) + rut * 0.16) * trail * (1.0 - inStream);
        float wet = clamp(trail * 0.85 + bank, 0.0, 1.0);
        vec3 albedo = mix(texture2D(tMoss, mossUv).rgb, texture2D(tMud, mudUv).rgb, mudWeight);
        albedo *= mix(0.85, 0.58, wet);
        albedo = mix(albedo, albedo * 0.5 + vec3(0.010, 0.008, 0.006), puddle);
        diffuseColor.rgb *= albedo;`)
      .replace('#include <roughnessmap_fragment>', /* glsl */ `
        float roughnessFactor = mix(mossOrm.g, mudOrm.g, mudWeight);
        roughnessFactor = mix(roughnessFactor, 0.24, wet * mudWeight * 0.8);
        roughnessFactor = mix(roughnessFactor, 0.03, puddle);`)
      .replace('#include <normal_fragment_maps>', /* glsl */ `
        vec3 worldNormal = inverseTransformDirection(normal, viewMatrix);
        vec3 detail = mix(texture2D(tMossNormal, mossUv).xyz, texture2D(tMudNormal, mudUv).xyz, mudWeight) * 2.0 - 1.0;
        worldNormal = normalize(worldNormal + vec3(detail.x, 0.0, -detail.y) * (1.0 - puddle));
        worldNormal = normalize(mix(worldNormal, vec3(0.0, 1.0, 0.0), puddle));
        if (puddle > 0.01) {
          vec2 rings = rainRipples(ground, uTime) * puddle;
          worldNormal = normalize(worldNormal + vec3(rings.x, 0.0, rings.y));
        }
        normal = normalize((viewMatrix * vec4(worldNormal, 0.0)).xyz);`)
      .replace('#include <aomap_fragment>', /* glsl */ `
        float canopyLight = texture2D(tCanopy, ground / ${SIZE.toFixed(1)} + 0.5).r;
        float occlusion = mix(mossOrm.r, mudOrm.r, mudWeight) * canopyLight;
        reflectedLight.indirectDiffuse *= occlusion;
        reflectedLight.indirectSpecular *= mix(occlusion, 1.0, puddle * 0.6);
        float under = (1.0 - smoothstep(-0.08, 0.01, vWorld.y - uWaterLevel)) * inStream;
        if (under > 0.0) {
          reflectedLight.directDiffuse += diffuseColor.rgb * uSunColor * caustics(ground * 2.2, uTime) * under * 1.6;
        }`);
  };

  const mesh = new THREE.Mesh(geometry, material);
  mesh.receiveShadow = true;
  mesh.name = 'ground';
  return mesh;
}

/** Positions for things that grow on the ground, clustered by noise. */
export function scatter(rng, count, radiusFromTrail, trail, avoid = 0) {
  const points = [];
  let guard = count * 6;
  while (points.length < count && guard > 0) {
    guard -= 1;
    const z = rng() * 150 - 100;
    const side = rng() < 0.5 ? -1 : 1;
    const x = trail(z) + side * (avoid + rng() * radiusFromTrail);
    if (fbm(x * 0.12, z * 0.12, 40, 3) + rng() * 0.5 < 0.62) continue;
    points.push({ x, z });
  }
  return points;
}
