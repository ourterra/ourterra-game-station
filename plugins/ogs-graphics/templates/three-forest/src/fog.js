// Volumetric mist: a ray march at half resolution. Sunlight is shadowed with a
// depth map of the (static) forest rendered once from the sun, which gives light
// shafts between the trunks.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { NOISE_GLSL } from './noise.js';
import { SIZE } from './world.js';

export function renderSunDepth(renderer, scene, sunDirection, resolution = 2048) {
  const half = SIZE * 0.6;
  const camera = new THREE.OrthographicCamera(-half, half, half, -half, 1, 500);
  camera.position.copy(sunDirection).multiplyScalar(220);
  camera.lookAt(0, 0, 0);
  camera.updateMatrixWorld();
  const target = new THREE.WebGLRenderTarget(resolution, resolution, { depthTexture: new THREE.DepthTexture(resolution, resolution) });
  const previous = renderer.shadowMap.autoUpdate;
  renderer.shadowMap.autoUpdate = false;
  renderer.setRenderTarget(target);
  renderer.render(scene, camera);
  renderer.setRenderTarget(null);
  renderer.shadowMap.autoUpdate = previous;
  const matrix = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1)
    .multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse);
  return { texture: target.depthTexture, matrix };
}

export function createFog({ steps, ground, shadow, sunDirection, sunColor, ambient, time }) {
  const material = new THREE.ShaderMaterial({
    defines: { STEPS: steps },
    depthTest: false,
    depthWrite: false,
    uniforms: {
      tDepth: { value: null },
      tGround: { value: ground },
      tShadow: { value: shadow.texture },
      uShadowMatrix: { value: shadow.matrix },
      uInverseProjection: { value: new THREE.Matrix4() },
      uInverseView: { value: new THREE.Matrix4() },
      uSunDirection: { value: sunDirection },
      uSunColor: { value: sunColor },
      uAmbient: { value: ambient },
      uDensity: { value: 0.028 },
      uMaxDistance: { value: 75 },
      uTime: time,
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      uniform sampler2D tDepth, tGround, tShadow;
      uniform mat4 uShadowMatrix, uInverseProjection, uInverseView;
      uniform vec3 uSunDirection, uSunColor, uAmbient;
      uniform float uDensity, uMaxDistance, uTime;
      varying vec2 vUv;
      ${NOISE_GLSL}
      float densityAt(vec3 p) {
        float above = max(p.y - texture2D(tGround, p.xz / ${SIZE.toFixed(1)} + 0.5).r, 0.0);
        float patches = noise3(p * 0.13 + vec3(uTime * 0.11, 0.0, uTime * 0.05));
        float mist = exp(-above / 1.2) * smoothstep(0.42, 0.78, patches) * 2.4;
        float haze = exp(-above / 14.0) * 0.16;
        return uDensity * (mist + haze);
      }
      float sunVisibility(vec3 p) {
        vec3 s = (uShadowMatrix * vec4(p, 1.0)).xyz;
        if (any(lessThan(s, vec3(0.0))) || any(greaterThan(s, vec3(1.0)))) return 1.0;
        return step(s.z - 0.002, texture2D(tShadow, s.xy).r);
      }
      void main() {
        float depth = texture2D(tDepth, vUv).r;
        vec4 view = uInverseProjection * vec4(vUv * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
        vec3 world = (uInverseView * vec4(view.xyz / view.w, 1.0)).xyz;
        vec3 origin = uInverseView[3].xyz;
        vec3 ray = world - origin;
        float distanceToSurface = min(length(ray), uMaxDistance);
        vec3 direction = normalize(ray);
        float stepLength = distanceToSurface / float(STEPS);
        // Henyey-Greenstein: mist glows when you look towards the sun.
        float g = 0.55;
        float phase = (1.0 - g * g) / (4.0 * 3.14159265 * pow(1.0 + g * g - 2.0 * g * dot(direction, uSunDirection), 1.5));
        float dither = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
        vec3 scattered = vec3(0.0);
        float transmittance = 1.0;
        for (int i = 0; i < STEPS; i++) {
          vec3 p = origin + direction * (float(i) + dither) * stepLength;
          float fade = exp(-densityAt(p) * stepLength);
          vec3 light = uAmbient + uSunColor * phase * sunVisibility(p);
          scattered += transmittance * (1.0 - fade) * light;
          transmittance *= fade;
        }
        gl_FragColor = vec4(scattered, transmittance);
      }`,
  });
  const quad = new FullScreenQuad(material);
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false });

  return {
    texture: target.texture,
    setSize(width, height) {
      target.setSize(Math.max(1, Math.floor(width / 2)), Math.max(1, Math.floor(height / 2)));
    },
    render(renderer, camera, depthTexture) {
      material.uniforms.tDepth.value = depthTexture;
      material.uniforms.uInverseProjection.value.copy(camera.projectionMatrixInverse);
      material.uniforms.uInverseView.value.copy(camera.matrixWorld);
      renderer.setRenderTarget(target);
      quad.render(renderer);
      renderer.setRenderTarget(null);
    },
  };
}
