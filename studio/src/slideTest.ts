import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import trials from "../data/slide-tests.json" with { type: "json" };
import type { Asset } from "./assets";
import { noise } from "./finishes.ts";

export type SlideTest = (typeof trials)[keyof typeof trials];

export function slideTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const trial = trials[name as keyof typeof trials];
  const site = model.sites?.find((s) => s.name === "blade");
  const part =
    site && model.parts.find((p) => p.visible && p.name === site.part);
  if (!part || !site) return;
  const edge = part.center[1] + (site.offset[1] * part.size[1]) / 2;
  const links = trial.samples[0].length - 1;
  // The free end of the sample starts 1 mm short of the blade.
  if (Math.abs(edge - trial.y - links * trial.pitch - 0.001) < 1e-7)
    return trial;
}

// The section slopes are those of the measured links, not an animation
// derived from the stroke. Join neighbouring sections at their bisector.
export function stripProfile(test: SlideTest, frame: number) {
  const [, , ...angles] = test.samples[frame];
  const slopes = [0, ...angles];
  const sections = [];
  let y = test.y;
  let z = test.height / 2 + 0.00001;
  let prev = 0;
  for (const angle of slopes) {
    sections.push({ y, z, tilt: (prev + angle) / 2 });
    y += test.pitch * Math.cos(angle);
    z += test.pitch * Math.sin(angle);
    prev = angle;
  }
  sections.push({ y, z, tilt: prev });
  return sections;
}

// Broad mottling and shallow, scattered pores in the cut face. Both
// surfaces use the same map and carry their own texture coordinates.
function cheeseTexture() {
  const size = 256;
  const pixels = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const u = x / size,
        v = y / size;
      const grain = noise(u, v, 256, 256);
      const bend = 0.034 * noise(u, v, 8, 8) + 0.009 * grain;
      const curd = noise(u + bend, v + bend, 8, 8) + 0.55 * noise(u, v, 32, 32);
      const pore = T.MathUtils.smoothstep(
        noise(u + bend, v, 16, 16),
        0.345,
        0.45,
      );
      const detail = 10 * grain + 7 * noise(u, v, 64, 64) - 34 * pore;
      pixels.set(
        [
          Math.min(255, 246 + 10 * curd + detail),
          203 + 23 * curd + detail,
          114 + 33 * curd + detail,
          255,
        ],
        (y * size + x) * 4,
      );
    }
  const map = new T.DataTexture(pixels, size, size);
  map.colorSpace = T.SRGBColorSpace;
  map.generateMipmaps = true;
  map.magFilter = T.LinearFilter;
  map.minFilter = T.LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return map;
}

export function makeStrip(test: SlideTest) {
  const root = new T.Group();
  const map = cheeseTexture();
  const [w, l, h] = test.support;
  const rest = new T.Mesh(
    new RoundedBoxGeometry(w, h, l, 4, 0.00065),
    new T.MeshStandardMaterial({
      color: 0xfce0ba,
      roughness: 0.56,
      map,
      bumpMap: map,
      bumpScale: 0.00014,
    }),
  );
  const length = test.pitch * (test.samples[0].length - 1);
  rest.position.set(0, -h / 2, -test.y - length / 2);
  rest.name = "strip_support";
  const a = test.width / 2,
    b = test.height / 2;
  const r = Math.min(0.0002, b / 2);
  const profile = [
    [-a + r, -b],
    [a - r, -b],
    [a, -b + r],
    [a, b - r],
    [a - r, b],
    [-a + r, b],
    [-a, b - r],
    [-a, -b + r],
  ];
  const n = profile.length;
  const last = n * (test.samples[0].length - 1);
  const positions = new T.Float32BufferAttribute(
    new Float32Array((last + n) * 3),
    3,
  );
  positions.setUsage(T.DynamicDrawUsage);
  const indices = [];
  for (let offset = 0; offset < last; offset += n) {
    for (let j = 0; j < n; j++) {
      const p = offset + j,
        q = offset + ((j + 1) % n);
      indices.push(p, p + n, q, q, p + n, q + n);
    }
  }
  for (let i = 1; i < n - 1; i++)
    indices.push(0, i, i + 1, last, last + i + 1, last + i);
  const geo = new T.BufferGeometry();
  geo.setAttribute("position", positions);
  const uv = [];
  for (let i = 0; i <= last; i += n)
    for (const [x] of profile) uv.push(x / test.width + 0.5, i / last);
  geo.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  geo.setIndex(indices);
  const strip = new T.Mesh(
    geo,
    new T.MeshStandardMaterial({
      roughness: 0.47,
      map,
      bumpMap: map,
      bumpScale: 0.00016,
    }),
  );
  strip.name = "precut_strip";
  for (const piece of [rest, strip]) {
    piece.castShadow = piece.receiveShadow = true;
    root.add(piece);
  }
  root.visible = false;
  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    let i = 0;
    for (const { y, z, tilt } of stripProfile(test, frame)) {
      const c = Math.cos(tilt),
        s = Math.sin(tilt);
      for (const [x, t] of profile)
        positions.setXYZ(i++, x, z + t * c, -y + t * s);
    }
    positions.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
    return new T.Matrix4().makeTranslation(0, 0, test.samples[frame][0] / 1000);
  }
  return { root, apply };
}
