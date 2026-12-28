import * as THREE from 'three';
import { createLoop } from './loop.js';
import { createInput } from './input.js';
import { createAudio } from './audio.js';
import { installPerf } from './perf.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.AgXToneMapping;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x10161f);
scene.fog = new THREE.Fog(0x10161f, 18, 40);
const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 100);

scene.add(new THREE.HemisphereLight(0xbfd8ff, 0x2a2118, 1.6));
const sun = new THREE.DirectionalLight(0xfff1dc, 2.5);
sun.position.set(6, 10, 4);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 });
scene.add(sun);

const ARENA = 9;
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(ARENA * 2, ARENA * 2),
  new THREE.MeshStandardMaterial({ color: 0x3b4a3f, roughness: 0.95 }),
);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

const player = new THREE.Mesh(
  new THREE.BoxGeometry(0.8, 0.8, 0.8),
  new THREE.MeshStandardMaterial({ color: 0xffa14a, roughness: 0.5 }),
);
player.position.y = 0.4;
player.castShadow = true;
scene.add(player);

// Seeded random numbers keep layouts reproducible for tests.
let seed = 7;
const random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

const crystalGeometry = new THREE.OctahedronGeometry(0.35);
const crystalMaterial = new THREE.MeshStandardMaterial({
  color: 0x6fe3ff, emissive: 0x1a6f8a, roughness: 0.15, metalness: 0.2,
});
const crystals = Array.from({ length: 6 }, () => {
  const mesh = new THREE.Mesh(crystalGeometry, crystalMaterial);
  mesh.castShadow = true;
  scene.add(mesh);
  return mesh;
});
const respawn = (crystal) => crystal.position.set((random() * 2 - 1) * (ARENA - 1), 0.5, (random() * 2 - 1) * (ARENA - 1));
crystals.forEach(respawn);

const input = createInput(renderer.domElement);
const audio = createAudio();
const hud = document.getElementById('hud');
const velocity = new THREE.Vector3();
const previousPosition = new THREE.Vector3().copy(player.position);
const renderPosition = new THREE.Vector3();
let score = 0;
let time = 0;

function update(step) {
  time += step;
  previousPosition.copy(player.position);
  const { x, y } = input.axis();
  velocity.lerp(new THREE.Vector3(x, 0, y).multiplyScalar(6), 1 - Math.exp(-12 * step));
  player.position.addScaledVector(velocity, step);
  player.position.x = THREE.MathUtils.clamp(player.position.x, -ARENA + 0.4, ARENA - 0.4);
  player.position.z = THREE.MathUtils.clamp(player.position.z, -ARENA + 0.4, ARENA - 0.4);
  for (const crystal of crystals) {
    crystal.rotation.y += step * 2;
    crystal.position.y = 0.5 + Math.sin(time * 3 + crystal.position.x) * 0.1;
    if (Math.hypot(crystal.position.x - player.position.x, crystal.position.z - player.position.z) < 0.7) {
      score += 1;
      hud.textContent = `Crystals: ${score}`;
      audio.beep(660 + (score % 5) * 110);
      respawn(crystal);
    }
  }
}

function render(alpha) {
  // Interpolate between the last two physics steps for smooth motion at any refresh rate.
  renderPosition.lerpVectors(previousPosition, player.position, alpha);
  const current = player.position.clone();
  player.position.copy(renderPosition);
  camera.position.set(renderPosition.x, 9, renderPosition.z + 9);
  camera.lookAt(renderPosition.x, 0, renderPosition.z);
  renderer.render(scene, camera);
  player.position.copy(current);
}

function resize() {
  const width = window.innerWidth;
  const height = window.innerHeight;
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

createLoop(renderer, update, render).start();
installPerf({ canvas: renderer.domElement, name: 'Crystal Run' }); // F3, or ?perf in the address

// Read by the automated playtest (ogs-web/scripts/playtest.mjs). Harmless in production.
window.__game = {
  state: () => ({
    score,
    x: Number(player.position.x.toFixed(2)),
    z: Number(player.position.z.toFixed(2)),
  }),
};
