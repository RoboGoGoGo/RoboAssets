import * as T from "three";
import type { WaterReplay } from "./water.ts";

// Sample the recorded particles with a separable cubic B-spline. The solver
// uses a 5 mm particle pitch, independent of this smaller display lattice.
const pitch = 0.00375;
const nominal = (pitch / 0.005) ** 3;
const minimum = nominal * 0.0018;
function kernel(a: Float32Array, t: number) {
  // A radius of three cells reduces the imprint of individual grid points.
  let sum = 0;
  for (let i = 0; i < 6; i++) {
    const x = Math.abs(i - 2 - t) / 1.5;
    a[i] = x < 1 ? 4 - 6 * x * x + 3 * x * x * x : (2 - x) ** 3;
    sum += a[i];
  }
  for (let i = 0; i < 6; i++) a[i] /= sum;
}

// Smoothing has a wider support than a glass wall. Project the contact band
// back onto the closest inner section, including the sloped heel. Keep the
// mouth open and leave separate drops away from the wall alone.
function confine(
  points: Float32Array,
  count: number,
  pose: number[],
  profile: [number, number][],
) {
  if (!profile.length) return;
  const lip = profile[profile.length - 1][0];
  const skin = 0.0003;
  for (let i = 3; i <= count * 3; i += 3) {
    const dx = points[i] - pose[3],
      dy = points[i + 1] - pose[7],
      dz = points[i + 2] - pose[11];
    const z = dx * pose[2] + dy * pose[6] + dz * pose[10];
    if (z > lip || z < profile[0][0] - 4 * pitch) continue;
    const x = dx * pose[0] + dy * pose[4] + dz * pose[8];
    const y = dx * pose[1] + dy * pose[5] + dz * pose[9];
    const r = Math.sqrt(x * x + y * y);
    let low = profile[0][0],
      radius = 0,
      near = (4 * pitch) ** 2,
      rr = r,
      zz = z;
    for (const [high, wide] of profile) {
      const dr = wide - radius,
        dz = high - low;
      const t = T.MathUtils.clamp(
        ((r - radius) * dr + (z - low) * dz) / (dr * dr + dz * dz),
        0,
        1,
      );
      const a = radius + dr * t,
        b = low + dz * t;
      const dist = (r - a) ** 2 + (z - b) ** 2;
      if (dist < near) {
        near = dist;
        if ((z - b) * dr - (r - a) * dz < skin * Math.sqrt(dr * dr + dz * dz)) {
          rr = a - (dz === 0 ? 0 : skin);
          zz = Math.max(profile[0][0] + skin, b);
        } else {
          rr = r;
          zz = z;
        }
      }
      low = high;
      radius = wide;
    }
    if (rr === r && zz === z) continue;
    const k = r > 1e-7 ? rr / r : 1;
    points[i] = pose[3] + k * (x * pose[0] + y * pose[1]) + zz * pose[2];
    points[i + 1] = pose[7] + k * (x * pose[4] + y * pose[5]) + zz * pose[6];
    points[i + 2] = pose[11] + k * (x * pose[8] + y * pose[9]) + zz * pose[10];
  }
}

// A surface net has one vertex per straddling cell. Each edge crossing
// contributes its position and normal to four neighbors, forming one quad.
// Visit occupied nodes only, so the empty space above the bowls is cheap.
export function waterSurface(
  data: Pick<
    WaterReplay,
    | "frames"
    | "poses"
    | "cavity"
    | "profiles"
    | "points"
    | "quantum"
    | "particles"
    | "levels"
    | "fluid"
    | "changedSides"
  >,
) {
  const lo = [Infinity, Infinity, Infinity],
    hi = lo.map(() => -Infinity);
  const unit = data.quantum / pitch;
  for (let i = 0; i < data.frames; i++) {
    const xyz = data.points(i);
    for (let j = 0; j < xyz.length; j++) {
      const k = j % 3;
      lo[k] = Math.min(lo[k], xyz[j]);
      hi[k] = Math.max(hi[k], xyz[j]);
    }
  }
  const origin = lo.map((v) => Math.floor(v * unit) - 5);
  const [width, rows, layers] = hi.map(
    (v, i) => Math.ceil(v * unit) - origin[i] + 6,
  );
  const area = rows * width,
    size = area * layers;
  const density = new Float32Array(size);
  const cell = new Uint32Array(size);
  const occupied = new Uint32Array(Math.min(size, data.particles * 216));
  const capacity = 2048 + data.particles * 10;
  const geometry = new T.BufferGeometry();
  const p = new Float32Array(capacity * 3);
  const n = new Float32Array(capacity * 3);
  const f = new Uint32Array(capacity * 9);
  const pos = new T.BufferAttribute(p, 3);
  const norm = new T.BufferAttribute(n, 3);
  const face = new T.BufferAttribute(f, 1);
  for (const a of [pos, norm, face]) a.setUsage(T.DynamicDrawUsage);
  geometry.setAttribute("position", pos);
  geometry.setAttribute("normal", norm);
  geometry.setIndex(face);
  // The whisk replay labels particles by the half of the upright bowl
  // where they started. Interpolate that label at each surface crossing
  // with the same kernel as density. Other replays need no color buffer.
  const tracer = data.changedSides
    ? {
        initial: data.points(0),
        density: new Float32Array(size),
        sum: new Float32Array(capacity),
        colors: new T.BufferAttribute(
          new Float32Array(capacity * 3),
          3,
        ).setUsage(T.DynamicDrawUsage),
        left: new T.Color(data.fluid === "batter" ? 0xffe2a4 : 0x185ba0),
        right: new T.Color(data.fluid === "batter" ? 0x77331f : 0x7ce8e1),
      }
    : undefined;
  if (tracer) geometry.setAttribute("color", tracer.colors);
  const weight = new Uint8Array(capacity);
  const a = new Float32Array(6),
    b = new Float32Array(6),
    c = new Float32Array(6);
  let level = 0;
  let vertices = 0,
    indices = 0;
  function vertex(id: number, x: number, y: number, z: number) {
    const v = cell[id] || (cell[id] = ++vertices);
    if (v >= capacity) throw Error("Water display mesh exceeds its buffer.");
    p[3 * v] += x;
    p[3 * v + 1] += y;
    p[3 * v + 2] += z;
    weight[v]++;
    return v;
  }
  function edge(
    i: number,
    d: number,
    u: number,
    v: number,
    x: number,
    y: number,
    z: number,
  ) {
    const other = density[i + d];
    if (other >= level) return;
    const t = (density[i] - level) / (density[i] - other);
    if (Math.abs(d) === 1) x += Math.sign(d) * t;
    else if (Math.abs(d) === width) y += Math.sign(d) * t;
    else z += Math.sign(d) * t;
    const tone = tracer
      ? ((1 - t) * tracer.density[i] + t * tracer.density[i + d]) / level
      : 0;
    if (d < 0) i += d;
    const s = vertex(i, x, y, z);
    const t1 = vertex(i - u, x, y, z);
    const t2 = vertex(i - u - v, x, y, z);
    const t3 = vertex(i - v, x, y, z);
    if (tracer) {
      tracer.sum[s] += tone;
      tracer.sum[t1] += tone;
      tracer.sum[t2] += tone;
      tracer.sum[t3] += tone;
    }
    if (indices + 6 > f.length) throw Error("Water display index overflow.");
    f[indices++] = s;
    f[indices++] = t1;
    f[indices++] = t2;
    f[indices++] = s;
    f[indices++] = t2;
    f[indices++] = t3;
    // Central differences at the midpoint produce continuous highlights.
    const j = i + Math.abs(d);
    const nx =
      density[i - 1] - density[i + 1] + density[j - 1] - density[j + 1];
    const ny =
      density[i - width] -
      density[i + width] +
      density[j - width] -
      density[j + width];
    const nz =
      density[i - area] -
      density[i + area] +
      density[j - area] -
      density[j + area];
    n[3 * s] += nx;
    n[3 * t1] += nx;
    n[3 * t2] += nx;
    n[3 * t3] += nx;
    n[3 * s + 1] += ny;
    n[3 * t1 + 1] += ny;
    n[3 * t2 + 1] += ny;
    n[3 * t3 + 1] += ny;
    n[3 * s + 2] += nz;
    n[3 * t1 + 2] += nz;
    n[3 * t2 + 2] += nz;
    n[3 * t3 + 2] += nz;
  }
  function sample(frame: number) {
    density.fill(0);
    tracer?.density.fill(0);
    const xyz = data.points(frame);
    let total = 0;
    for (let i = 0; i < xyz.length; i += 3) {
      const x = xyz[i] * unit - origin[0],
        y = xyz[i + 1] * unit - origin[1],
        z = xyz[i + 2] * unit - origin[2];
      const xx = Math.floor(x),
        yy = Math.floor(y),
        zz = Math.floor(z);
      kernel(a, x - xx);
      kernel(b, y - yy);
      kernel(c, z - zz);
      const side = tracer ? (Math.sign(tracer.initial[i]) + 1) / 2 : 0;
      const start = xx - 2 + (yy - 2) * width + (zz - 2) * area;
      for (let k = 0; k < 6; k++) {
        for (let j = 0; j < 6; j++) {
          const s = start + j * width + k * area,
            w = b[j] * c[k];
          for (let m = 0; m < 6; m++) {
            const before = density[s + m];
            density[s + m] += w * a[m];
            if (tracer) tracer.density[s + m] += side * w * a[m];
            if (before < minimum && density[s + m] >= minimum)
              occupied[total++] = s + m;
          }
        }
      }
    }
    return total;
  }
  let previous = -1,
    count = 0;
  function update(frame: number, threshold = data.levels[frame]) {
    if (previous !== frame) {
      count = sample(frame);
      previous = frame;
    }
    level = threshold;
    cell.fill(0);
    p.fill(0, 0, (vertices + 1) * 3);
    n.fill(0, 0, (vertices + 1) * 3);
    weight.fill(0, 0, vertices + 1);
    tracer?.sum.fill(0, 0, vertices + 1);
    vertices = indices = 0;
    for (let j = 0; j < count; j++) {
      const i = occupied[j];
      if (density[i] < level) continue;
      const x = (i % width) + origin[0],
        y = Math.floor((i % area) / width) + origin[1],
        z = Math.floor(i / area) + origin[2];
      edge(i, 1, width, area, x, y, z);
      edge(i, -1, area, width, x, y, z);
      edge(i, width, area, 1, x, y, z);
      edge(i, -width, 1, area, x, y, z);
      edge(i, area, 1, width, x, y, z);
      edge(i, -area, width, 1, x, y, z);
    }
    for (let i = 1; i <= vertices; i++) {
      const factor = pitch / weight[i];
      const j = i * 3;
      p[j] *= factor;
      p[j + 1] *= factor;
      p[j + 2] = Math.max(0, p[j + 2] * factor);
      const length = Math.sqrt(n[j] ** 2 + n[j + 1] ** 2 + n[j + 2] ** 2) || 1;
      n[j] /= length;
      n[j + 1] /= length;
      n[j + 2] /= length;
    }
    if (tracer) {
      const { colors, sum, left, right } = tracer;
      const color = new T.Color();
      for (let i = 1; i <= vertices; i++) {
        color.lerpColors(
          left,
          right,
          T.MathUtils.clamp(sum[i] / weight[i], 0, 1),
        );
        colors.setXYZ(i, color.r, color.g, color.b);
      }
      colors.clearUpdateRanges();
      colors.addUpdateRange(0, 3 * (vertices + 1));
      colors.needsUpdate = true;
    }
    for (const [j, profile] of data.profiles.entries())
      confine(p, vertices, data.poses[frame][j], profile);
    if (data.cavity)
      confineLadle(
        p,
        vertices,
        data.poses[frame][data.cavity.body],
        data.cavity,
      );
    for (const attr of [pos, norm, face]) {
      attr.clearUpdateRanges();
      attr.addUpdateRange(0, attr === face ? indices : 3 * (vertices + 1));
      attr.needsUpdate = true;
    }
    geometry.setDrawRange(0, indices);
    return vertices;
  }
  return { geometry, update };
}

// Use the same triangle rays as the L1 collision wall. Surface vertices close
// to the outside of the thin pressing would otherwise cover its underside.
// A point beyond the smoothing band, or above the lip, can pass freely.
function confineLadle(
  p: Float32Array,
  vertices: number,
  pose: number[],
  cavity: NonNullable<WaterReplay["cavity"]>,
) {
  const { center: c, normal: up, rays: r, reach } = cavity;
  const ox = pose[0] * c[0] + pose[1] * c[1] + pose[2] * c[2] + pose[3];
  const oy = pose[4] * c[0] + pose[5] * c[1] + pose[6] * c[2] + pose[7];
  const oz = pose[8] * c[0] + pose[9] * c[1] + pose[10] * c[2] + pose[11];
  for (let i = 3; i <= 3 * vertices; i += 3) {
    const dx = p[i] - ox,
      dy = p[i + 1] - oy,
      dz = p[i + 2] - oz;
    const distance2 = dx * dx + dy * dy + dz * dz;
    if (distance2 > reach * reach) continue;
    const x = dx * pose[0] + dy * pose[4] + dz * pose[8];
    const y = dx * pose[1] + dy * pose[5] + dz * pose[9];
    const z = dx * pose[2] + dy * pose[6] + dz * pose[10];
    if (x * up[0] + y * up[1] + z * up[2] > 0) continue;
    for (let m = 0; m < r.length; m += 9) {
      const a = x * r[m] + y * r[m + 1] + z * r[m + 2];
      if (a < -1e-7) continue;
      const b = x * r[m + 3] + y * r[m + 4] + z * r[m + 5];
      if (b < -1e-7) continue;
      const c = x * r[m + 6] + y * r[m + 7] + z * r[m + 8];
      if (c < -1e-7) continue;
      const ratio = a + b + c;
      if (ratio > 0.99) {
        const scale = 0.99 / ratio;
        if ((1 - scale) ** 2 * distance2 < 0.014 ** 2) {
          p[i] = ox + dx * scale;
          p[i + 1] = oy + dy * scale;
          p[i + 2] = oz + dz * scale;
        }
      }
      break;
    }
  }
}
