import * as T from "three";
import trials from "../data/press-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import type { Vec3 } from "./catalog";
import { jointMatrix, vector } from "./geometry.ts";

export type PressTest = (typeof trials)[keyof typeof trials];

export function pressTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const t = trials[name as keyof typeof trials];
  const parts = new Set(
    model.parts.filter((p) => p.visible).map((p) => p.name),
  );
  if (Object.values(t.links).every((j) => j.members.every((p) => parts.has(p))))
    return t;
}

export function pressMotion(t: PressTest, frame: number) {
  const [angle, swivel, slide] = t.samples[frame];
  const axis = (i: number) => vector(t.rotation.map((row) => row[i]) as Vec3);
  const mount = new T.Matrix4()
    .makeBasis(axis(0), axis(2), axis(1).negate())
    .setPosition(vector(t.translation as Vec3));
  const matrices = new Map<string, T.Matrix4>();
  function link(j: Joint, q: number, parent = mount) {
    const m = parent.clone().multiply(jointMatrix(j, q));
    for (const id of j.members) matrices.set(id, m);
    return m;
  }
  const arm = link(t.links.lever as Joint, angle);
  link(t.links.piston as Joint, swivel, arm);
  link(t.links.basket as Joint, slide);
  return (id: string) => matrices.get(id) ?? mount;
}

// Divide the measured displacement between unequal strands. Use the
// actual watertight mesh volume so their total still matches the readout.
function volume(g: T.BufferGeometry) {
  const idx = g.getIndex()!,
    p = g.getAttribute("position");
  const a = new T.Vector3(),
    b = new T.Vector3(),
    c = new T.Vector3();
  let v = 0;
  for (let i = 0; i < idx.count; i += 3) {
    a.fromBufferAttribute(p, idx.getX(i));
    b.fromBufferAttribute(p, idx.getX(i + 1));
    c.fromBufferAttribute(p, idx.getX(i + 2));
    v += a.dot(b.cross(c));
  }
  return Math.abs(v) / 6;
}

function strand(index: number) {
  // One short, irregular ribbon per opening. Y=0 sits on the underside
  // of the basket. Elongation is visual and makes no fracture prediction.
  const g = new T.CylinderGeometry(0.92, 0.9, 1, 16, 25);
  const p = g.getAttribute("position"),
    rgb = [];
  const phase = 2.4 * index + 0.61;
  const shade = new T.Color(
    [0xfff6d3, 0xfff3bd, 0xfff4c8, 0xfff8d8][index % 4],
  );
  for (let j = 0; j < p.count; j++) {
    const x = p.getX(j),
      z = p.getZ(j),
      f = 0.5 - p.getY(j);
    const rough =
      Math.sin(x * 6 + f * 60 + phase) * Math.cos(phase + z * 5 - f * 16);
    const swell = 1 - Math.exp(-f * 15);
    const radius =
      (1 +
        swell *
          (0.29 + 0.225 * rough + 0.18 * Math.cos(6 * z + phase + f * 22))) *
      (1 - 0.52 * f ** 9);
    const curl = phase + 3.4 * f;
    p.setXYZ(
      j,
      x * radius + f * 0.54 * Math.cos(curl),
      -f + 0.014 * swell * rough + 0.024 * f ** 8 * Math.sin(phase + x * 4),
      z * radius + f * 0.51 * Math.sin(curl),
    );
    rgb.push(
      ...shade
        .clone()
        .multiplyScalar(0.73 + 0.24 * swell + 0.1 * rough)
        .toArray(),
    );
  }
  g.setAttribute("color", new T.Float32BufferAttribute(rgb, 3));
  g.computeVertexNormals();
  const mesh = new T.Mesh(
    g,
    new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.48 }),
  );
  mesh.name = "garlic_" + index;
  mesh.castShadow = mesh.receiveShadow = true;
  const weight =
    1 + 0.37 * Math.sin(phase * 7.11) + 0.28 * Math.cos(phase * 0.62);
  return { mesh, weight, unit: volume(g) };
}

export function makePress(t: PressTest) {
  const root = new T.Group();
  root.name = "pressed_garlic";
  root.visible = false;
  root.scale.setScalar(0.001);
  const { depth, radius, holes, retained, outletY, thickness } = t.paste;
  const color = new T.MeshStandardMaterial({
    color: 0xf7e5bb,
    roughness: 0.55,
  });
  const puck = new T.Mesh(
    new T.CylinderGeometry(radius, radius, 1, 72, 1),
    color,
  );
  puck.geometry.translate(0, 0.5, 0);
  puck.position.y = thickness;
  const positions = puck.geometry.getAttribute("position");
  const upper = Array.from({ length: positions.count }, (_, i) => i).filter(
    (i) => positions.getY(i) > 0.5,
  );
  const bore = new T.CylinderGeometry(0.9, 0.9, 1, 12);
  bore.translate(0, -0.5, 0);
  const plugs = new T.Group();
  plugs.position.y = thickness;
  root.add(puck, plugs);
  const food = holes.map(([u, v], i) => {
    const plug = new T.Mesh(bore, color);
    plug.position.set(-u, 0, v);
    plugs.add(plug);
    const part = strand(i);
    part.mesh.position.set(-u, 0, v);
    root.add(part.mesh);
    return part;
  });
  const total = food.reduce((sum, p) => sum + p.weight, 0);
  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    const [, , slide, h, slope, displaced] = t.samples[frame];
    root.position.y = outletY * 0.001 + slide;
    for (const i of upper)
      positions.setY(i, Math.min(depth, h + positions.getX(i) * slope));
    positions.needsUpdate = true;
    puck.geometry.computeVertexNormals();
    puck.geometry.computeBoundingSphere();
    plugs.visible = displaced > 0;
    plugs.scale.y = thickness * Math.min(1, displaced / retained);
    for (const p of food) {
      p.mesh.visible = displaced > retained;
      p.mesh.scale.y =
        (Math.max(0, displaced - retained) * p.weight) / (p.unit * total);
    }
    return pressMotion(t, frame);
  }
  return { root, apply };
}
