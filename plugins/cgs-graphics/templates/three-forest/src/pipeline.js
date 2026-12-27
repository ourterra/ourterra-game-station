// Frame: scene (HDR + depth) -> mist -> bloom -> tone mapping -> LUT -> vignette and grain.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { LUTPass } from 'three/addons/postprocessing/LUTPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

const fullscreen = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }`;

export function createPipeline({ renderer, scene, camera, tier, fog, lut, time }) {
  const sceneTarget = new THREE.WebGLRenderTarget(1, 1, {
    type: THREE.HalfFloatType,
    samples: tier.msaa,
    depthTexture: new THREE.DepthTexture(1, 1),
  });
  const composer = new EffectComposer(renderer);
  const passes = {};
  let fogOn = Boolean(fog);

  const combine = new ShaderPass(new THREE.ShaderMaterial({
    uniforms: { tScene: { value: sceneTarget.texture }, tFog: { value: fog ? fog.texture : null }, uMist: { value: fog ? 1 : 0 } },
    defines: fog ? { USE_MIST: 1 } : {},
    vertexShader: fullscreen,
    fragmentShader: /* glsl */ `
      uniform sampler2D tScene, tFog;
      uniform float uMist;
      varying vec2 vUv;
      void main() {
        vec3 color = texture2D(tScene, vUv).rgb;
        #ifdef USE_MIST
          vec4 mist = texture2D(tFog, vUv);
          color = mix(color, color * mist.a + mist.rgb, uMist);
        #endif
        gl_FragColor = vec4(color, 1.0);
      }`,
  }));
  composer.addPass(combine);
  if (tier.bloom) composer.addPass(passes.bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.22, 0.5, 1.1));
  composer.addPass(new OutputPass()); // tone mapping (AgX) and sRGB
  if (lut) composer.addPass(passes.grade = new LUTPass({ lut, intensity: 0.9 })); // grade display values
  const film = new ShaderPass(new THREE.ShaderMaterial({
    uniforms: { tDiffuse: { value: null }, uTime: time, uFlash: { value: 0 } },
    vertexShader: fullscreen,
    fragmentShader: /* glsl */ `
      uniform sampler2D tDiffuse;
      uniform float uTime, uFlash;
      varying vec2 vUv;
      void main() {
        vec3 color = texture2D(tDiffuse, vUv).rgb;
        vec2 centred = vUv - 0.5;
        color *= 1.0 - dot(centred, centred) * 0.55;
        float grain = fract(sin(dot(vUv * 1000.0 + fract(uTime), vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
        color += grain * 0.028 + uFlash * 0.04;
        gl_FragColor = vec4(color, 1.0);
      }`,
  }));
  composer.addPass(film);

  return {
    film,
    set(enabled) {
      fogOn = Boolean(fog) && enabled.fog;
      combine.uniforms.uMist.value = fogOn ? 1 : 0;
      if (passes.bloom) passes.bloom.enabled = enabled.bloom;
      if (passes.grade) passes.grade.enabled = enabled.grade;
    },
    setSize(width, height, pixelRatio) {
      renderer.setPixelRatio(pixelRatio);
      renderer.setSize(width, height, false);
      const w = Math.floor(width * pixelRatio);
      const h = Math.floor(height * pixelRatio);
      sceneTarget.setSize(w, h);
      composer.setPixelRatio(pixelRatio);
      composer.setSize(width, height);
      fog?.setSize(w, h);
    },
    render() {
      renderer.setRenderTarget(sceneTarget);
      renderer.render(scene, camera);
      if (fogOn) fog.render(renderer, camera, sceneTarget.depthTexture);
      composer.render();
    },
  };
}
