// The stream. Refraction and Fresnel reflections come from MeshPhysicalMaterial
// (transmission + ior); waves and rain rings bend the normal.
import * as THREE from 'three';
import { NOISE_GLSL } from './noise.js';
import { SIZE, STREAM_HALF_WIDTH, WATER_LEVEL, streamZ } from './world.js';

export function createStream({ refraction, probe, time }) {
  const steps = SIZE;
  const positions = [];
  const normals = [];
  const indices = [];
  for (let i = 0; i <= steps; i += 1) {
    const x = (i / steps - 0.5) * SIZE;
    for (const side of [-1, 1]) {
      positions.push(x, WATER_LEVEL, streamZ(x) + side * STREAM_HALF_WIDTH);
      normals.push(0, 1, 0);
    }
  }
  for (let i = 0; i < steps; i += 1) {
    const a = i * 2;
    indices.push(a, a + 1, a + 3, a, a + 3, a + 2);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  geometry.setIndex(indices);

  const material = refraction
    ? new THREE.MeshPhysicalMaterial({
      color: 0xffffff, roughness: 0.05, metalness: 0, transmission: 1, ior: 1.333, thickness: 0.25,
      attenuationColor: new THREE.Color(0.35, 0.45, 0.28), attenuationDistance: 0.8,
    })
    : new THREE.MeshStandardMaterial({ color: 0x1a241c, roughness: 0.04, transparent: true, opacity: 0.6, depthWrite: false });
  material.envMap = probe;
  material.envMapIntensity = 1.0;
  material.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = time;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vStream;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvStream = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', /* glsl */ `#include <common>
        varying vec3 vStream;
        uniform float uTime;
        ${NOISE_GLSL}
        float waves(vec2 p) {
          return noise2(p * 1.7 + vec2(-uTime * 0.6, 0.0)) * 0.045 + noise2(p * 4.1 + vec2(-uTime * 1.1, uTime * 0.2)) * 0.012;
        }`)
      .replace('#include <normal_fragment_maps>', /* glsl */ `
        vec2 p = vStream.xz;
        float h = waves(p);
        vec3 worldNormal = normalize(vec3((h - waves(p + vec2(0.04, 0.0))) / 0.04, 1.0, (h - waves(p + vec2(0.0, 0.04))) / 0.04));
        vec2 rings = rainRipples(p, uTime);
        worldNormal = normalize(worldNormal + vec3(rings.x, 0.0, rings.y));
        normal = normalize((viewMatrix * vec4(worldNormal, 0.0)).xyz);`);
  };
  material.customProgramCacheKey = () => `stream-${refraction}`;

  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'stream';
  return mesh;
}
