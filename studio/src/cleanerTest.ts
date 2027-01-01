import * as T from "three";
import { unzipSync } from "fflate";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import trials from "../data/cleaner-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import { digest } from "./checksum.ts";
import { jointMatrix, toolMount } from "./geometry.ts";

export type CleanerTest = (typeof trials)[keyof typeof trials];

export function cleanerTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const t = trials[name as keyof typeof trials];
  const visible = new Set(
    model.parts.filter((p) => p.visible).map((p) => p.name),
  );
  if (t.drive.members.every((id) => visible.has(id))) return t;
}

const poseBytes = 7 * Float32Array.BYTES_PER_ELEMENT;

export async function decodeCleaner(
  t: CleanerTest,
  mesh: Uint8Array,
  archive: Uint8Array,
) {
  if ((await digest(archive)) !== t.archive || (await digest(mesh)) !== t.mesh)
    throw Error("Cleaner recording does not match the selected press.");
  const raw = unzipSync(archive)["residue.bin"];
  if (raw?.byteLength !== t.samples.length * t.residue * poseBytes)
    throw Error("Incomplete press recording.");
  return new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
}

export async function loadCleaner(
  t: CleanerTest,
  asset: Asset,
  signal: AbortSignal,
) {
  const response = await fetch(
    "/tools/" + asset.name + ".zip?v=" + t.archive.slice(0, 12),
    { signal },
  );
  if (!response.ok) throw Error("Could not fetch the press recording.");
  return decodeCleaner(
    t,
    asset.glb,
    new Uint8Array(await response.arrayBuffer()),
  );
}

export function makeCleaner(t: CleanerTest, poses: DataView) {
  const mount = toolMount(t);
  const [x, y, z] = t.halfMm.map((v) => v * 0.002);
  const root = new T.InstancedMesh(
    new RoundedBoxGeometry(x, z, y, 2, 0.00018),
    new T.MeshStandardMaterial({ roughness: 0.63 }),
    t.residue,
  );
  const colors = [0xe1c681, 0xf0d995, 0xf3e3b0, 0xddc58a].map(
    (c) => new T.Color(c),
  );
  for (let i = 0; i < t.residue; ++i)
    root.setColorAt(i, colors[(i * 7 + Math.floor(i / 6)) % colors.length]);
  root.name = "press_residue";
  root.applyMatrix4(mount);
  root.visible = false;
  root.castShadow = root.receiveShadow = true;
  const q = new T.Quaternion();
  const pose = new T.Matrix4();
  const lever = new T.Matrix4();
  const moving = new Set(t.drive.members);
  const transform = (id: string) => (moving.has(id) ? lever : mount);
  return {
    root,
    apply(frame?: number) {
      root.visible = frame !== undefined;
      if (frame === undefined) return;
      lever
        .copy(mount)
        .multiply(jointMatrix(t.drive as Joint, t.samples[frame][0]));
      // Each free body's position and orientation are measured in the laid-down
      // asset frame. Convert Z-up metres and wxyz quaternions to glTF Y-up.
      for (let i = 0; i < t.residue; ++i) {
        const offset = (frame * t.residue + i) * poseBytes;
        const read = (n: number) => poses.getFloat32(offset + 4 * n, true);
        q.set(read(4), read(6), -read(5), read(3)).normalize();
        pose
          .makeRotationFromQuaternion(q)
          .setPosition(read(0), read(2), -read(1));
        root.setMatrixAt(i, pose);
      }
      root.instanceMatrix.needsUpdate = true;
      root.computeBoundingSphere();
      return transform;
    },
  };
}
