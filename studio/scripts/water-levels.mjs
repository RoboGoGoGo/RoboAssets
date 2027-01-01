// Read the capture metadata followed by little-endian, absolute marker
// coordinates. Fit the visible surface once, before publishing a replay.
import { readFileSync } from "node:fs";
import { waterSurface } from "../src/waterSurface.ts";

const raw = readFileSync(0);
const newline = raw.indexOf(10);
const data = JSON.parse(raw.subarray(0, newline));
const q = new Int16Array(Uint8Array.from(raw.subarray(newline + 1)).buffer);
const width = data.particles * 3;
const surface = waterSurface({
  ...data,
  frames: data.poses.length,
  points: (i) => q.subarray(i * width, (i + 1) * width),
});
const g = surface.geometry;
const p = g.attributes.position.array;
const f = g.index.array;
function volume() {
  let sum = 0;
  for (let i = 0; i < g.drawRange.count; i += 3) {
    const a = f[i] * 3,
      b = f[i + 1] * 3,
      c = f[i + 2] * 3;
    sum +=
      p[a] * (p[b + 1] * p[c + 2] - p[b + 2] * p[c + 1]) +
      p[a + 1] * (p[b + 2] * p[c] - p[b] * p[c + 2]) +
      p[a + 2] * (p[b] * p[c + 1] - p[b + 1] * p[c]);
  }
  return sum / 6;
}
function solve(frame) {
  const target = data.volume[frame].reduce((a, b) => a + b, 0) * 1e-9;
  let low = 0.0008,
    high = 0.36;
  let best,
    error = Infinity;
  for (let pass = 0; pass < 12; pass++) {
    const level = (low + high) * 0.5;
    surface.update(frame, level);
    const diff = volume() / target - 1;
    if (Math.abs(diff) < error) {
      error = Math.abs(diff);
      best = level;
      if (error < 0.003) break;
    }
    if (diff > 0) low = level;
    else high = level;
  }
  if (!(error < 0.025))
    throw Error(data.model + " frame " + frame + " volume error " + error);
  return +best.toFixed(8);
}
process.stdout.write(JSON.stringify(data.poses.map((_, i) => solve(i))));
