// Rainy forest: instancing, PBR ground, HDR storm sky, soft cascaded shadows, wet
// surfaces and rain, volumetric mist, stream with refraction and caustics, colour grading.
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { LUTCubeLoader } from 'three/addons/loaders/LUTCubeLoader.js';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { createAudio } from './audio.js';
import { createFog, renderSunDepth } from './fog.js';
import { installPerf } from './perf.js';
import { createPipeline } from './pipeline.js';
import { createSatchel } from './props.js';
import { createRain } from './rain.js';
import { canopyTexture, createTerrain, heightTexture } from './terrain.js';
import { buildForest, loadModels, plantTrees } from './vegetation.js';
import { createStream } from './water.js';
import { WATER_LEVEL, height, streamZ, trailX } from './world.js';

const TIERS = {
  low: { pixelRatio: 1, msaa: 0, shadow: 1024, fogSteps: 0, trees: 0.45, ferns: 0.3, grass: 0.3, rain: 2500,
    terrain: 200, lod: 12, plantDistance: 18, bloom: false, refraction: false, farShadows: false },
  medium: { pixelRatio: 1.25, msaa: 4, shadow: 1536, fogSteps: 24, trees: 0.75, ferns: 0.65, grass: 0.65, rain: 5000,
    terrain: 300, lod: 22, plantDistance: 28, bloom: false, refraction: true, farShadows: true },
  high: { pixelRatio: 1.5, msaa: 4, shadow: 2048, fogSteps: 40, trees: 1, ferns: 1, grass: 1, rain: 9000,
    terrain: 400, lod: 30, plantDistance: 36, bloom: true, refraction: true, farShadows: true },
};

const params = new URLSearchParams(location.search);
const phone = matchMedia('(pointer: coarse)').matches;
const tierName = TIERS[params.get('quality')] ? params.get('quality') : phone ? 'low' : 'medium';
const tier = TIERS[tierName];
const still = params.has('still');
const off = new Set((params.get('off') ?? '').split(',').filter(Boolean));
const EFFECTS = ['fog', 'rain', 'grade', 'shadows', 'bloom']; // keys 1-5
const base = './assets/';
const message = document.querySelector('#message');
const hud = document.querySelector('#hud');

const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.info.autoReset = false; // count every pass of a frame
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, 1, 0.1, 400);
const time = { value: 0 };

async function loadTextures(names) {
  const loader = new THREE.TextureLoader();
  const load = async (file, colour) => {
    const texture = await loader.loadAsync(`${base}textures/${file}`);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    if (colour) texture.colorSpace = THREE.SRGBColorSpace;
    return texture;
  };
  const sets = await Promise.all(names.map(async (name) => [name, {
    albedo: await load(`${name}_albedo.png`, true),
    normal: await load(`${name}_normal.png`, false),
    orm: await load(`${name}_orm.png`, false),
  }]));
  return Object.fromEntries(sets);
}

async function build() {
  const [textures, sky, skyInfo, lut, models] = await Promise.all([
    loadTextures(['mud', 'moss', 'leather']),
    new HDRLoader().loadAsync(`${base}sky/storm_sky.hdr`),
    fetch(`${base}sky/storm_sky.json`).then((r) => r.json()),
    new LUTCubeLoader().loadAsync(`${base}lut/storm.cube`),
    loadModels(base, tier, time),
  ]);
  sky.mapping = THREE.EquirectangularReflectionMapping;
  scene.background = sky;
  scene.environment = sky;
  scene.environmentIntensity = 1.35;

  const sunDirection = new THREE.Vector3(...skyInfo.sun_direction).normalize();
  const sunColor = new THREE.Color(...skyInfo.sun_color);
  const sun = new SunLight(sunColor, 3.6);
  sun.position.copy(sunDirection).multiplyScalar(100);
  sun.castShadow = true;
  sun.shadow.mapSize.set(tier.shadow, tier.shadow);
  sun.shadow.camera.far = 90;
  sun.shadow.radius = 2.5; // soft penumbra
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.04;
  scene.add(sun);

  const trees = plantTrees(tier);
  const ground = createTerrain({ segments: tier.terrain, textures, canopy: canopyTexture(trees), sunColor, time });
  scene.add(ground);
  const forest = buildForest(scene, models, trees, tier);

  const satchel = createSatchel(textures.leather);
  const restZ = 8;
  const restX = trailX(restZ) + 1.55;
  const rock = new THREE.Mesh(models.rock_1[0].geometry, models.rock_1[0].material);
  rock.scale.set(0.75, 0.7, 0.7);
  rock.position.set(restX, height(restX, restZ) - 0.06, restZ);
  rock.castShadow = rock.receiveShadow = true;
  scene.add(rock);
  satchel.position.set(restX - 0.04, rock.position.y + 0.33, restZ + 0.05);
  satchel.rotation.set(0.04, -0.55, 0.02);
  satchel.scale.setScalar(1.15);
  scene.add(satchel);

  const rain = createRain(tier.rain, time);

  // Reflection probe at the ford: water and puddles mirror trees as well as sky.
  const cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
  const probeCamera = new THREE.CubeCamera(0.1, 250, cube);
  const fordX = trailX(streamZ(0));
  probeCamera.position.set(fordX, WATER_LEVEL + 1.0, streamZ(fordX));
  forest.update(probeCamera.position);
  probeCamera.update(renderer, scene);
  ground.material.envMap = cube.texture;
  ground.material.envMapIntensity = 1.6;
  ground.material.needsUpdate = true;

  const stream = createStream({ refraction: tier.refraction, probe: cube.texture, time });
  scene.add(stream);

  let fog = null;
  let distanceFog = null;
  if (tier.fogSteps > 0) {
    forest.update(new THREE.Vector3(1000, 0, 1000)); // simple models are enough for the sun depth map
    const sunDepth = renderSunDepth(renderer, scene, sunDirection);
    fog = createFog({
      steps: tier.fogSteps,
      ground: heightTexture(),
      shadow: sunDepth,
      sunDirection,
      sunColor: sunColor.clone().multiplyScalar(6),
      ambient: new THREE.Color(...skyInfo.horizon_color).multiplyScalar(0.4),
      time,
    });
  } else {
    distanceFog = new THREE.FogExp2(new THREE.Color(...skyInfo.horizon_color).multiplyScalar(0.32), 0.022);
  }

  scene.add(rain); // added last so that rain is not part of the probe or the sun depth map
  const pipeline = createPipeline({ renderer, scene, camera, tier, fog, lut: lut.texture3D, time });
  const toggle = (effect) => {
    if (off.has(effect)) off.delete(effect);
    else off.add(effect);
    apply();
  };
  const apply = () => {
    rain.visible = !off.has('rain');
    sun.castShadow = !off.has('shadows');
    scene.fog = off.has('fog') ? null : distanceFog;
    pipeline.set({ fog: !off.has('fog'), grade: !off.has('grade'), bloom: !off.has('bloom') });
  };
  apply();
  const effects = EFFECTS.filter((effect) => effect !== 'bloom' || tier.bloom);
  return { forest, pipeline, sun, toggle, effects };
}

// ---- camera ---------------------------------------------------------------

const player = { z: Number(params.get('z') ?? 13), x: 0, yaw: 0, pitch: -0.08, auto: !still, offset: 0.25 };
if (params.has('yaw')) player.yaw = Number(params.get('yaw'));
if (params.has('pitch')) player.pitch = Number(params.get('pitch'));
const keys = new Set();
let dragging = null;

function place(dt) {
  let speed = 0;
  if (player.auto) {
    speed = 1.1;
    player.z -= speed * dt;
    if (player.z < -62) player.z = 40;
    player.offset += (0.25 - player.offset) * Math.min(1, dt);
  } else {
    const forward = (keys.has('KeyW') || keys.has('ArrowUp') ? 1 : 0) - (keys.has('KeyS') || keys.has('ArrowDown') ? 1 : 0);
    const strafe = (keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0);
    speed = forward || strafe ? 2.4 : 0;
    player.z -= (Math.cos(player.yaw) * forward + Math.sin(player.yaw) * strafe) * 2.4 * dt;
    player.offset += (-Math.sin(player.yaw) * forward + Math.cos(player.yaw) * strafe) * 2.4 * dt;
    player.z = Math.min(60, Math.max(-75, player.z));
    player.offset = Math.min(12, Math.max(-12, player.offset));
  }
  player.x = trailX(player.z) + player.offset;
  const bob = speed > 0 && !still ? Math.sin(time.value * 7.5) * 0.025 : 0;
  camera.position.set(player.x, Math.max(height(player.x, player.z), WATER_LEVEL) + 1.6 + bob, player.z);
  // Follow the bend of the trail while walking on it.
  const heading = player.auto ? Math.atan2(-(trailX(player.z - 6) - trailX(player.z)), 6) : 0;
  camera.rotation.set(player.pitch, player.yaw + heading, 0, 'YXZ');
  return speed;
}

function bindInput(audio, toggle) {
  const start = () => audio.start();
  addEventListener('keydown', (event) => {
    start();
    const effect = EFFECTS[Number(event.key) - 1];
    if (effect) toggle(effect);
    else if (event.code === 'KeyM') audio.toggleMute();
    else if (event.code === 'KeyQ') {
      const order = ['low', 'medium', 'high'];
      params.set('quality', order[(order.indexOf(tierName) + 1) % 3]);
      location.search = params.toString();
    } else if (event.code === 'KeyC') player.auto = !player.auto;
    else if (/^(Key[WASD]|Arrow)/.test(event.code)) {
      player.auto = false;
      keys.add(event.code);
      event.preventDefault();
    }
  });
  addEventListener('keyup', (event) => keys.delete(event.code));
  addEventListener('blur', () => keys.clear());
  const canvas = renderer.domElement;
  canvas.addEventListener('pointerdown', (event) => {
    start();
    dragging = { x: event.clientX, y: event.clientY };
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', (event) => {
    if (!dragging) return;
    player.yaw -= (event.clientX - dragging.x) * 0.004;
    player.pitch = Math.min(1.1, Math.max(-1.1, player.pitch - (event.clientY - dragging.y) * 0.004));
    dragging = { x: event.clientX, y: event.clientY };
  });
  for (const type of ['pointerup', 'pointercancel']) canvas.addEventListener(type, () => { dragging = null; });
}

/** Touch screens get one button per effect instead of number keys. */
function effectButtons(effects, toggle) {
  hud.textContent = 'Drag to look ';
  for (const effect of effects) {
    const button = document.createElement('button');
    button.textContent = effect;
    button.addEventListener('click', () => {
      toggle(effect);
      button.classList.toggle('off');
    });
    button.classList.toggle('off', off.has(effect));
    hud.append(button);
  }
}

// ---- storm ----------------------------------------------------------------

function createLightning(audio) {
  let next = 9;
  let start = -10;
  return (now) => {
    if (now > next) {
      start = now;
      next = now + 9 + Math.random() * 14;
      setTimeout(() => audio.play('thunder', { volume: 0.5 + Math.random() * 0.4, rate: 0.85 + Math.random() * 0.25 }),
        600 + Math.random() * 1800);
    }
    const t = now - start;
    return Math.max(0, 1 - t * 7) + (t > 0.22 ? Math.max(0, 0.7 - (t - 0.22) * 5) : 0);
  };
}

// ---- run ------------------------------------------------------------------

async function main() {
  const { forest, pipeline, sun, toggle, effects } = await build();
  const audio = createAudio(base);
  bindInput(audio, toggle);
  const resize = () => {
    pipeline.setSize(innerWidth, innerHeight, Math.min(devicePixelRatio, tier.pixelRatio));
    camera.aspect = innerWidth / innerHeight;
    // Portrait screens need a wider vertical angle to show the trail.
    camera.fov = camera.aspect < 1 ? 75 : 62;
    camera.updateProjectionMatrix();
  };
  addEventListener('resize', resize);
  resize();

  const lightning = createLightning(audio);
  let frames = 0;
  let fps = 0;
  let sampled = performance.now();
  let stepTimer = 0;

  const draw = (dt) => {
    renderer.info.reset();
    const speed = place(dt);
    forest.update(camera.position);
    const flash = still ? 0 : lightning(time.value);
    sun.intensity = 3.6 + flash * 9;
    scene.environmentIntensity = 1.35 + flash * 1.4;
    pipeline.film.uniforms.uFlash.value = flash;
    stepTimer += speed > 0 ? dt : 0;
    if (stepTimer > 0.62) {
      stepTimer = 0;
      audio.play('step', { volume: 0.35, rate: 0.9 + Math.random() * 0.2 });
    }
    pipeline.render();
  };

  const renderOnce = (seconds = 3) => {
    time.value = seconds;
    draw(0);
  };

  window.__game = {
    renderOnce,
    toggle,
    look: (yaw, pitch) => { player.yaw = yaw; player.pitch = pitch; },
    goTo: (z) => { player.z = z; player.auto = false; },
    state: () => ({ quality: tierName, off: [...off], z: Number(player.z.toFixed(2)), x: Number(player.x.toFixed(2)), auto: player.auto,
      yaw: Number(player.yaw.toFixed(2)), fps, ...forest.counts,
      drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles }),
  };

  message.textContent = '';
  if (phone) effectButtons(effects, toggle);
  else hud.textContent = 'Drag to look · WASD walk · C auto-walk · Q quality · M sound · 1 fog 2 rain 3 grade 4 shadows 5 bloom';
  if (still) {
    renderOnce(Number(params.get('t') ?? 3));
    window.__ready = true;
    return;
  }
  const clock = new THREE.Timer();
  renderer.setAnimationLoop((stamp) => {
    clock.update(stamp);
    const dt = Math.min(clock.getDelta(), 0.1);
    time.value += dt;
    draw(dt);
    frames += 1;
    const now = performance.now();
    if (now - sampled > 1000) {
      fps = Math.round((frames * 1000) / (now - sampled));
      frames = 0;
      sampled = now;
      window.__ready = true;
    }
  });
  installPerf({ canvas: renderer.domElement, name: 'Rainy Forest' }); // F3, four taps in the top left corner, or ?perf in the address
}

main().catch((error) => {
  console.error(error);
  message.textContent = `The forest could not start.\n${error.message}\n\nGenerate the assets first: see README.md.`;
});
