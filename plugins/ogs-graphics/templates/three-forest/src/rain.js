// Rain streaks that live in a box around the camera and are moved on the GPU.
import * as THREE from 'three';
import { random } from './noise.js';

export function createRain(count, time) {
  const geometry = new THREE.InstancedBufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3));
  geometry.setIndex([0, 1, 2, 0, 2, 3]);
  const rng = random(5);
  const seeds = new Float32Array(count * 3).map(() => rng());
  geometry.setAttribute('seed', new THREE.InstancedBufferAttribute(seeds, 3));
  geometry.instanceCount = count;

  const material = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    uniforms: {
      uTime: time,
      uBox: { value: new THREE.Vector3(26, 18, 26) },
      uWind: { value: new THREE.Vector2(1.2, 0.5) },
      uColor: { value: new THREE.Color(0.55, 0.62, 0.72) },
    },
    vertexShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uBox;
      uniform vec2 uWind;
      attribute vec3 seed;
      varying float vAlpha;
      void main() {
        float speed = 8.0 + 4.0 * fract(seed.x * 17.3);
        vec3 drop = seed * uBox + vec3(uWind.x, -speed, uWind.y) * uTime;
        vec3 origin = cameraPosition - uBox * 0.5;
        vec3 p = mod(drop - origin, uBox) + origin;
        vec3 along = normalize(vec3(uWind.x, -speed, uWind.y));
        vec3 side = normalize(cross(along, cameraPosition - p));
        vec3 world = p + side * position.x * 0.007 - along * position.y * 0.3;
        float range = distance(cameraPosition, p);
        vAlpha = smoothstep(0.6, 3.0, range) * (1.0 - smoothstep(9.0, 13.0, range)) * (1.0 - position.y * 0.7);
        gl_Position = projectionMatrix * viewMatrix * vec4(world, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      varying float vAlpha;
      void main() {
        gl_FragColor = vec4(uColor, 0.32 * vAlpha);
      }`,
  });

  const mesh = new THREE.Mesh(geometry, material);
  mesh.frustumCulled = false;
  mesh.name = 'rain';
  return mesh;
}
