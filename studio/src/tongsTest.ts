import * as T from "three";
import { unzipSync } from "fflate";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import trials from "../data/tongs-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import type { Vec3 } from "./catalog";
import { digest } from "./checksum.ts";
import { jointMatrix, vector } from "./geometry.ts";
import { produce, specimenFile } from "./produce.ts";

type TongsTest = (typeof trials)[keyof typeof trials];
export type TongsRun = TongsTest & {
  key: string;
  samples: number[][];
};

export function tongsTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || !model?.compound || model.name !== name)
    return;
  const t = trials[name as keyof typeof trials];
  const visible = new Set(
    model.parts.filter((p) => p.visible).map((p) => p.name),
  );
  if (
    Object.values(t.links).every((j) => j.members.every((m) => visible.has(m)))
  )
    return t;
}

// The archive contains only motion. Reuse the exact same native-size GLBs
// as the individual tomato pages and the kitchen inventory.
export async function decodeTongs(
  t: TongsTest,
  mesh: Uint8Array,
  bytes: Uint8Array,
) {
  if ((await digest(bytes)) !== t.archive || (await digest(mesh)) !== t.mesh)
    throw Error("Tongs recording does not match this tool.");
  const files = unzipSync(bytes);
  const rows = new Map<string, TongsRun>();
  for (const { key, surface } of t.trials) {
    const binary = files[key + ".bin"];
    const width = 16;
    if (
      binary?.byteLength !== t.frames * width * 4 ||
      produce[key]?.sha256.glb !== surface ||
      produce[key].food !== "tomato"
    )
      throw Error("Mismatched tomato recording.");
    const data = new DataView(
      binary.buffer,
      binary.byteOffset,
      binary.byteLength,
    );
    const samples = Array.from({ length: t.frames }, (_, i) =>
      Array.from({ length: width }, (_, j) =>
        data.getFloat32((i * width + j) * 4, true),
      ),
    );
    rows.set(key, { ...t, key, samples });
  }
  return rows;
}

export async function loadTongs(
  t: TongsTest,
  asset: Asset,
  signal: AbortSignal,
) {
  const response = await fetch(
    "/tools/" + asset.name + ".zip?v=" + t.archive.slice(0, 12),
    { signal },
  );
  if (!response.ok) throw Error("Failed to load the tongs test.");
  return decodeTongs(
    t,
    asset.glb,
    new Uint8Array(await response.arrayBuffer()),
  );
}

export async function loadTomato(run: TongsRun, signal: AbortSignal) {
  return new Uint8Array(await specimenFile(run.key, "glb", signal));
}

export function tongsMotion(t: TongsRun, frame: number) {
  const [x, y, z, slide, left, right] = t.samples[frame];
  const axis = (i: number) => vector(t.rotation.map((row) => row[i]) as Vec3);
  const mount = new T.Matrix4()
    .makeBasis(axis(0), axis(2), axis(1).negate())
    .setPosition(vector(t.translation as Vec3).add(vector([x, y, z])));
  const parts = new Map<string, T.Matrix4>();
  function link(j: Joint, q: number) {
    const pose = mount.clone().multiply(jointMatrix(j, q));
    for (const member of j.members) parts.set(member, pose);
  }
  link(t.links.release as Joint, slide);
  link(t.links.left as Joint, left);
  link(t.links.right as Joint, right);
  return (name: string) => parts.get(name) ?? mount;
}

export function makeTongs(t: TongsRun, fruit: T.Object3D) {
  const root = new T.Group();
  root.name = "tongs_fixture";
  root.visible = false;
  const [w, d, h] = t.pads;
  const finish = new T.MeshStandardMaterial({
    color: 0x37617a,
    roughness: 0.53,
  });
  const pad = new RoundedBoxGeometry(2 * w, 2 * h, 2 * d, 3, 0.00045);
  const a = new T.Mesh(pad, finish),
    b = new T.Mesh(pad, finish);
  const driver = new T.Group();
  driver.name = "lock_driver";
  if ("collar" in t) {
    const [x, y, z] = t.collar.half;
    const shoe = new RoundedBoxGeometry(2 * x, 2 * z, 2 * y, 2, 0.00012);
    for (const side of [-1, 1]) {
      const mesh = new T.Mesh(shoe, finish);
      mesh.position.z = side * t.collar.offset;
      driver.add(mesh);
    }
  } else {
    driver.add(
      new T.Mesh(new T.CylinderGeometry(t.radius, t.radius, 0.016, 40), finish),
    );
  }
  root.add(fruit, a, b, driver);
  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    // The lock driver and pads move with the hinge. The fruit is an independent
    // free body in world coordinates, including after the jaws let go.
    const [x, y, z, , , , da, db, slide, fx, fy, fz, qw, qx, qy, qz] =
      t.samples[frame];
    a.position.set(x - t.wide - w + da, z, -y - t.land);
    b.position.set(x + t.wide + w - db, z, -y - t.land);
    if ("collar" in t)
      driver.position.set(x, z + t.collar.z, -y - t.collar.y + slide);
    else driver.position.set(x, z, -y - t.eye - slide);
    fruit.position.set(fx, fz, -fy);
    fruit.quaternion.set(qx, qz, -qy, qw).normalize();
    return tongsMotion(t, frame);
  }
  return { root, apply };
}
