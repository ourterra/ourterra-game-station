// The shape of the world: one winding trail that fords a shallow stream.
import { fbm, smoothstep } from './noise.js';

export const SIZE = 200;
export const STREAM_HALF_WIDTH = 2.6;

export const trailX = (z) => 5.5 * Math.sin(z * 0.045) + 2.2 * Math.sin(z * 0.117 + 1.3);
export const streamZ = (x) => -18 + 3 * Math.sin(x * 0.071) + 1.2 * Math.sin(x * 0.19);

// Must match the functions above (the ground shader works per pixel).
export const WORLD_GLSL = /* glsl */ `
float trailX(float z) { return 5.5 * sin(z * 0.045) + 2.2 * sin(z * 0.117 + 1.3); }
float streamZ(float x) { return -18.0 + 3.0 * sin(x * 0.071) + 1.2 * sin(x * 0.19); }
`;

const baseHeight = (x, z) => (fbm(x * 0.018, z * 0.018, 11, 4) - 0.5) * 9 + (fbm(x * 0.11, z * 0.11, 5, 3) - 0.5) * 0.5;
const trailHeight = (z) => (fbm(trailX(z) * 0.018, z * 0.018, 11, 3) - 0.5) * 9;

export const WATER_LEVEL = trailHeight(streamZ(trailX(-18))) - 0.15;

export function height(x, z) {
  let h = baseHeight(x, z);
  const toTrail = Math.abs(x - trailX(z));
  h += (trailHeight(z) - 0.12 - h) * smoothstep(4.0, 1.2, toTrail);
  const toStream = Math.abs(z - streamZ(x));
  const valley = smoothstep(13, 3.5, toStream);
  h += (WATER_LEVEL + 0.2 + (fbm(x * 0.3, z * 0.3, 3, 2) - 0.5) * 0.15 - h) * valley;
  const channel = smoothstep(2.4, 0.8, toStream);
  h += (WATER_LEVEL - 0.3 + (fbm(x * 0.7, z * 0.7, 8, 3) - 0.5) * 0.2 - h) * channel;
  const rut = Math.exp(-(((toTrail - 0.62) / 0.22) ** 2));
  return h - 0.06 * rut * (1 - valley);
}
