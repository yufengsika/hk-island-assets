// Offline metric-space irradiance + bounce + cosine-hemisphere AO baker
// Modeled directly on HK2077/Flight/Facade_v1.1/src/bake.mjs.
// Outputs compact linear RGBA8 textures:
//   R = sqrt(direct downlight irradiance)
//   G = sqrt(secondary bounce light)
//   B = hemisphere ambient occlusion visibility (0 occluded -> 1 open)
//   A = horizontal reveal/edge distance falloff
import {writeFileSync, mkdirSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const cwd = dirname(fileURLToPath(import.meta.url));

export function bakeBay(w = 96, h = 192, pitch = 2.4, height = 3.8, depth = 0.52, samples = 32) {
  const dst = new Uint8Array(w * h * 4);
  const enc = x => Math.min(255, Math.max(0, Math.round(x * 255)));
  let at = 0;
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++) {
      const x = ((i + 0.5) / w - 0.5) * pitch;
      const y = ((j + 0.5) / h) * height;
      let direct = 0, bounce = 0, open = 0;
      for (let a = -1; a <= 1; a++) {
        const u = Math.abs(x - a * pitch);
        const v = Math.max(0.04, height - y);
        const r2 = u * u + v * v + depth * depth;
        const cone = v / Math.sqrt(r2);
        const side = a === 0 ? 1 : 0.08;
        const spill = Math.exp(-(u * u) / (0.24 + v * v * 0.16));
        direct += side * (cone ** 3.2) * depth * spill / (r2 * Math.sqrt(r2));
        bounce += side * (0.045 / (0.3 + u * u + 0.35 * v * v) + 0.018 / (0.5 + u * u + y * y));
      }
      for (let k = 0; k < samples; k++) {
        const ang = 2 * Math.PI * k * 0.61803398875;
        const r = Math.sqrt((k + 0.5) / samples);
        const z = Math.sqrt(1 - r * r);
        const dx = Math.cos(ang) * r / z;
        const dy = Math.sin(ang) * r / z;
        const side = (pitch * 0.5 - 0.08 - Math.sign(dx) * x) / Math.max(0.0001, Math.abs(dx));
        let vis = side < 0.32 ? 0.18 : 1;
        if (dy > 0 && y + dy * 4.2 > height) vis *= 0.28;
        if (dy < 0 && y + dy * 2.4 < 0) vis *= 0.38;
        open += vis;
      }
      // Subtle floor/ceiling crevice AO darkening
      const edgeY = Math.min(y / 0.45, (height - y) / 0.45, 1);
      const ao = (open / samples) * (0.62 + 0.38 * edgeY);
      dst[at++] = enc(Math.sqrt(direct * 1.45));
      dst[at++] = enc(Math.sqrt(bounce * 4.6));
      dst[at++] = enc(ao);
      dst[at++] = enc(Math.min(1, Math.max(0, (pitch * 0.5 - Math.abs(x) - 0.06) / 0.42)));
    }
  }
  return dst;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const outDir = join(cwd, 'baked');
  mkdirSync(outDir, {recursive: true});
  const lift = bakeBay(96, 192, 2.2, 4.1, 0.54, 32);
  const cabin = bakeBay(96, 96, 2.8, 2.6, 0.48, 32);
  writeFileSync(join(outDir, 'LiftLight_v2.3.rgba'), lift);
  writeFileSync(join(outDir, 'CabinLight_v2.3.rgba'), cabin);
  console.log(`Baked LiftLight_v2.3.rgba (${lift.byteLength} B) and CabinLight_v2.3.rgba (${cabin.byteLength} B)`);
}
