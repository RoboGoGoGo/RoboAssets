import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import trials from "../data/wheel-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import { noise } from "./finishes.ts";
import { jointMatrix, toolMount } from "./geometry.ts";

export type WheelTest = (typeof trials)[keyof typeof trials];

export function wheelTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const t = trials[name as keyof typeof trials];
  const rim = model.sites?.find((s) => s.name === "rim");
  if (
    rim &&
    t.wheel.members.includes(rim.part) &&
    t.wheel.members.every((k) =>
      model.parts.some((p) => p.visible && p.name === k),
    )
  )
    return t;
}

export function wheelMotion(t: WheelTest, frame: number) {
  // Use the solver's angle. Deriving it from travel would hide any slip.
  const [x, z, angle] = t.samples[frame];
  const handle = toolMount(t, [x, 0, z]);
  const rotor = handle.clone().multiply(jointMatrix(t.wheel as Joint, angle));
  return (part: string) => (t.wheel.members.includes(part) ? rotor : handle);
}

function surface(size: number, pixel: (u: number, v: number) => T.Color) {
  const data = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) {
    const c = pixel(
      ((i % size) + 0.5) / size,
      (Math.floor(i / size) + 0.5) / size,
    );
    data[4 * i] = Math.min(255, Math.round(255 * c.r));
    data[4 * i + 1] = Math.min(255, Math.round(255 * c.g));
    data[4 * i + 2] = Math.min(255, Math.round(255 * c.b));
    data[4 * i + 3] = 255;
  }
  const map = new T.DataTexture(data, size, size);
  map.magFilter = T.LinearFilter;
  map.minFilter = T.LinearMipmapLinearFilter;
  map.generateMipmaps = true;
  map.needsUpdate = true;
  return map;
}

function board() {
  const maple = new T.Color(0xd7a66c),
    c = new T.Color();
  const map = surface(256, (u, v) => {
    const strip = Math.floor(v * 10);
    const across = v + 0.04 * noise(u, v, 4, 4);
    const grain = Math.sin(155 * across + 3 * noise(u, v, 4, 16));
    return c
      .copy(maple)
      .multiplyScalar(
        0.87 +
          0.08 * Math.cos(strip * 27) +
          0.23 * noise(u, across, 8, 256) -
          0.08 * grain ** 4,
      );
  });
  const block = new T.Mesh(
    new RoundedBoxGeometry(0.48, 0.36, 0.018, 4, 0.006),
    new T.MeshStandardMaterial({ map, roughness: 0.61 }),
  );
  block.name = "cutting_board";
  block.position.z = -0.009;
  block.receiveShadow = block.castShadow = true;
  return block;
}

// The board and the two independent halves remain in the fixture's native
// frame. The toasted surface is cosmetic. Leave the measured seam flat.
function bakedSurface() {
  const bread = new T.Color(0xde9642),
    cheese = new T.Color(0xffdb80),
    sauce = new T.Color(0xb5260a),
    toast = new T.Color(0x7a2b0b);
  const c = new T.Color();
  const map = surface(512, (u, v) => {
    const grain = noise(u, v, 256, 256),
      bubbles = noise(u, v, 64, 64);
    const melt =
      noise(u, v, 16, 16) +
      0.52 * noise(u, v, 32, 32) +
      0.42 * bubbles +
      0.18 * grain;
    const r = 2 * Math.hypot(u - 0.5, v - 0.5) + 0.092 * melt;
    const crust = r > 0.887;
    const color = crust
      ? c.copy(bread)
      : c
          .copy(cheese)
          .lerp(
            sauce,
            T.MathUtils.smoothstep(
              0.5 - melt + Math.max(0, r - 0.77) * 6.5,
              0.49,
              0.94,
            ),
          );
    const hot = T.MathUtils.smoothstep(
      0.42 * melt + bubbles + 0.19 * grain,
      crust ? 0.08 : 0.18,
      0.68,
    );
    return color
      .lerp(toast, hot)
      .multiplyScalar(0.94 + 0.21 * grain + 0.22 * bubbles);
  });
  return new T.MeshStandardMaterial({
    map,
    bumpMap: map,
    bumpScale: 0.0012,
    roughness: 0.49,
  });
}

// Separate thin, cupped slices. The cut line stays clear of toppings.
function toppings(t: WheelTest, sign: number) {
  const material = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.36,
    side: T.DoubleSide,
  });
  const slices = new T.Group();
  const count = Math.round(t.food * 40);
  for (let i = 0; i < count + 2; i++) {
    const phase = 2.8 * i + sign;
    const rim = i < count;
    const a = rim
      ? 0.33 + ((Math.PI - 0.66) * (i + 0.11 * Math.sin(phase))) / (count - 1)
      : i === count
        ? 0.8
        : 2.34;
    const r = (rim ? 0.65 : 0.3) + 0.023 * Math.cos(2 * phase);
    const size = t.food * (0.137 + 0.01 * Math.sin(3 * phase));
    const g = new T.RingGeometry(0, 1, 44, 10);
    const p = g.getAttribute("position"),
      colors = [];
    const red = new T.Color(0xc8330e),
      edge = new T.Color(0x75200e);
    for (let j = 0; j < p.count; j++) {
      const x = p.getX(j),
        y = p.getY(j),
        d = Math.hypot(x, y);
      const speck = noise(x * 0.5 + phase, y * 0.5, 32, 32);
      const wave = Math.cos(x * 4 + phase) * Math.sin(y * 6 - 2 * phase);
      p.setXYZ(
        j,
        size * x * (1 + 0.033 * wave),
        size * y * (1 + 0.025 * wave),
        0.00036 * wave +
          0.00015 * speck +
          (0.00098 + 0.00086 * wave) * d ** 6 -
          0.004 * d ** 26,
      );
      const c = red
        .clone()
        .lerp(edge, d ** 8)
        .multiplyScalar(0.88 + 0.57 * speck + 0.18 * wave);
      if (speck > 0.28) c.lerp(new T.Color(0xffb66b), 0.43);
      colors.push(c.r, c.g, c.b);
    }
    g.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
    g.computeVertexNormals();
    const slice = new T.Mesh(g, material);
    slice.position.set(
      t.food * r * Math.cos(a),
      sign * t.food * r * Math.sin(a),
      t.thickness + 0.00203,
    );
    slice.castShadow = slice.receiveShadow = true;
    slices.add(slice);
  }
  return slices;
}

function half(t: WheelTest, sign: number, top: T.Material) {
  // Sample along the exact contour used by MuJoCo, including the rounded
  // corners at the ends of the cut. Subdivide the straight edge for shading.
  const edge = t.outline.map(([x, y]) => new T.Vector2(x, sign * y));
  if (sign < 0) edge.reverse();
  const [a, b] = [edge.at(-1)!, edge[0]];
  for (let i = 1; i < 74; i++) edge.push(a.clone().lerp(b, i / 74));
  const base = new T.ExtrudeGeometry(new T.Shape(edge), {
    depth: t.thickness - 0.004,
    bevelSegments: 4,
    bevelSize: 0,
    bevelThickness: 0.002,
  });
  base.translate(0, 0, 0.002);
  const p = base.getAttribute("position"),
    colors = [];
  const shade = new T.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      y = p.getY(i),
      z = p.getZ(i);
    const u = 0.5 + x / (2 * t.food),
      v = 0.5 + y / (2 * t.food);
    const toast =
      noise(u, v + 1.6 * z, 64, 64) + 0.46 * noise(u, v + z, 256, 256);
    const rim = T.MathUtils.smoothstep(Math.abs(y), 0.001, 0.012);
    const swell =
      rim *
      (0.0016 + 0.0022 * noise(u, v, 16, 16)) *
      Math.sin((Math.PI * z) / t.thickness);
    p.setXY(i, x * (1 + swell / t.food), y * (1 + swell / t.food));
    shade
      .set(rim > 0.5 ? 0xcc8440 : 0xe6b87c)
      .multiplyScalar(
        (0.54 + (0.45 * z) / t.thickness) * (0.93 + 0.72 * toast),
      );
    colors.push(shade.r, shade.g, shade.b);
  }
  base.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  base.computeVertexNormals();
  const crust = new T.Mesh(
    base,
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.74 }),
  );
  crust.name = sign > 0 ? "near_half" : "far_half";
  crust.castShadow = crust.receiveShadow = true;
  const vertices: number[] = [],
    uv: number[] = [],
    faces: number[] = [];
  const center = new T.Vector2(0, sign * t.food * 0.39);
  function point({ x, y }: T.Vector2) {
    const u = 0.5 + (0.5 * x) / t.food,
      v = 0.5 + (0.5 * y) / t.food;
    const r = Math.hypot(x, y) / t.food;
    const lip = Math.exp(-(((r - 0.929) / 0.046) ** 2));
    const h =
      (0.89 + 0.74 * noise(u, v, 16, 16)) * (0.0013 + 0.006 * lip) +
      0.0012 * noise(u, v, 64, 64);
    vertices.push(
      x,
      y,
      t.thickness +
        0.00001 +
        h *
          T.MathUtils.smoothstep(Math.abs(y), 0.002, 0.01) *
          (1 - T.MathUtils.smoothstep(r, 0.965, 1)),
    );
    uv.push(u, v);
  }
  point(center);
  const n = edge.length;
  for (let j = 0; j < 52; j++)
    for (let i = 0; i < n; i++) {
      point(center.clone().lerp(edge[i], (j + 1) / 52));
      const l = j * n + i + 1,
        r = j * n + ((i + 1) % n) + 1;
      if (j === 0) faces.push(0, l, r);
      else faces.push(l - n, l, r, l - n, r, r - n);
    }
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
  g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
  g.setIndex(faces);
  g.computeVertexNormals();
  const cheese = new T.Mesh(g, top);
  cheese.receiveShadow = true;
  crust.add(cheese, toppings(t, sign));
  return crust;
}

export function makeWheel(t: WheelTest) {
  const root = new T.Group();
  root.name = "wheel_test";
  root.rotation.x = -Math.PI / 2;
  root.visible = false;
  let near: T.Mesh | undefined, far: T.Mesh | undefined;
  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    if (!near || !far) {
      const top = bakedSurface();
      near = half(t, 1, top);
      far = half(t, -1, top);
      root.add(board(), near, far);
    }
    const [, , , a, b] = t.samples[frame];
    near.position.y = a;
    far.position.y = -b;
    return wheelMotion(t, frame);
  }
  return { root, apply };
}
