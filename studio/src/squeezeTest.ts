import * as T from "three";
import { unzipSync } from "fflate";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import trials from "../data/squeeze-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import type { Vec3 } from "./catalog";
import { digest } from "./checksum.ts";
import { jointMatrix, vector } from "./geometry.ts";

export type SqueezeTest = (typeof trials)[keyof typeof trials];

export function squeezeTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const t = trials[name as keyof typeof trials];
  const keys = new Set(model.parts.filter((p) => p.visible).map((p) => p.name));
  if (Object.values(t.links).every((j) => j.members.every((m) => keys.has(m))))
    return t;
}

export async function decodeSqueeze(
  t: SqueezeTest,
  mesh: Uint8Array,
  raw: Uint8Array,
) {
  if ((await digest(raw)) !== t.archive || (await digest(mesh)) !== t.mesh)
    throw Error("Squeeze recording does not match the selected infuser.");
  const files = unzipSync(raw);
  const binary = files["tea.bin"];
  if (
    binary?.byteLength !== t.samples.length * t.count * 14 ||
    !files["glass.glb"]
  )
    throw Error("Incomplete squeeze recording.");
  return {
    glb: files["glass.glb"],
    tea: new DataView(binary.buffer, binary.byteOffset, binary.byteLength),
  };
}

export async function loadSqueeze(
  t: SqueezeTest,
  asset: Asset,
  signal: AbortSignal,
) {
  const response = await fetch(
    "/tools/" + asset.name + ".zip?v=" + t.archive.slice(0, 12),
    { signal },
  );
  if (!response.ok) throw Error("Failed to fetch the squeeze recording.");
  return decodeSqueeze(
    t,
    asset.glb,
    new Uint8Array(await response.arrayBuffer()),
  );
}

export function squeezeMotion(t: SqueezeTest, frame: number) {
  const [left, right, slide, a, b] = t.samples[frame];
  // Map the fixed support into glTF coordinates. The arms ride on the
  // translating spring eye and rotate independently around their own pins.
  const axis = (i: number) => vector(t.rotation.map((row) => row[i]) as Vec3);
  const mount = new T.Matrix4()
    .makeBasis(axis(0), axis(2), axis(1).negate())
    .setPosition(vector(t.translation as Vec3));
  const matrices = new Map<string, T.Matrix4>();
  function link(j: Joint, value: number, parent = mount) {
    const m = parent.clone().multiply(jointMatrix(j, value));
    for (const name of j.members) matrices.set(name, m);
    return m;
  }
  link(t.links.left as Joint, left);
  link(t.links.right as Joint, right);
  const coil = link(t.links.coil as Joint, slide);
  link(t.links.left_arm as Joint, a, coil);
  link(t.links.right_arm as Joint, b, coil);
  return (name: string) => matrices.get(name) ?? mount;
}

// Creased and curled shapes are kept inside the rigid capsule used by the
// contact solver. Their long axis is Z in MuJoCo, Y in the browser.
function clump(t: SqueezeTest, index: number) {
  const geometry = new T.SphereGeometry(1, 18, 15);
  const p = geometry.getAttribute("position");
  const colors = [];
  const tone = new T.Color(
    [0x4a3c26, 0x60592d, 0x56361f, 0x373222, 0x756244][index % 5],
  );
  for (let i = 0; i < p.count; ++i) {
    const x = p.getX(i),
      y = p.getY(i),
      z = p.getZ(i);
    const theta = Math.atan2(z, x);
    const twist = theta + 0.72 * y;
    const crease = Math.sin(
      (4 + (index % 3)) * twist + index * 7 + Math.cos(3 * y),
    );
    const ripple = Math.cos(8 * y + 2 * theta + index);
    const k =
      t.radius * (0.8 + 0.14 * crease + 0.06 * ripple) * Math.hypot(x, z);
    p.setXYZ(
      i,
      k * Math.cos(twist),
      y * (t.radius + t.half),
      k * Math.sin(twist),
    );
    const color = tone
      .clone()
      .multiplyScalar(0.96 + 0.42 * crease + 0.18 * ripple);
    colors.push(color.r, color.g, color.b);
  }
  geometry.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  geometry.computeVertexNormals();
  return geometry;
}

export function makeSqueeze(t: SqueezeTest, glass: T.Object3D, tea: DataView) {
  const root = new T.Group();
  root.name = "squeeze_fixture";
  root.visible = false;
  root.add(glass);
  const [w, d, h] = t.pads;
  const pad = new RoundedBoxGeometry(2 * w, 2 * h, 2 * d, 3, 0.0005);
  const finish = new T.MeshStandardMaterial({
    color: 0x396173,
    roughness: 0.66,
  });
  const pads = [new T.Mesh(pad, finish), new T.Mesh(pad, finish)];
  const dried = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.87,
  });
  const leaves = Array.from(
    { length: t.count },
    (_, i) => new T.Mesh(clump(t, i), dried),
  );
  leaves.forEach((leaf, i) => {
    leaf.name = "tea_" + i;
  });
  for (const mesh of [...pads, ...leaves]) {
    mesh.castShadow = mesh.receiveShadow = true;
    root.add(mesh);
  }
  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    const [, , , , , x1, z1, x2, z2] = t.samples[frame];
    pads[0].position.set(x1 - t.start, t.level + z1, 0);
    pads[1].position.set(t.start - x2, t.level + z2, 0);
    let at = frame * t.count * 14;
    function read() {
      const v = tea.getInt16(at, true);
      at += 2;
      return v;
    }
    for (const leaf of leaves) {
      const x = read(),
        y = read(),
        z = read(),
        w = read(),
        qx = read(),
        qy = read(),
        qz = read();
      leaf.position.set(x, z, -y).multiplyScalar(0.00001);
      leaf.quaternion.set(qx, qz, -qy, w).normalize();
    }
    return squeezeMotion(t, frame);
  }
  return { root, apply };
}
