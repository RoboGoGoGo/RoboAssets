import { test } from "node:test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { createAssembly } from "../src/assembly.ts";
import { decodeAsset, interactionPoints } from "../src/assets.ts";
import { motionMatrix, vector } from "../src/geometry.ts";

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
const rest = {
  fractions: {},
  explode: 0,
  mode: "solid",
  selected: "",
  isolate: false,
};
function load(name) {
  const packet = JSON.parse(
    readFileSync(`public/catalog/${catalog.version}/${name}.json`),
  );
  return decodeAsset(
    packet,
    catalog.items.find((i) => i.name === name),
  );
}
async function instantiate(name) {
  const asset = load(name);
  const { scene } = await new GLTFLoader().parseAsync(
    asset.glb.slice().buffer,
    "",
  );
  const assembly = createAssembly(asset, scene);
  assembly.apply(rest);
  return { asset, assembly };
}
function near(actual, expected, tolerance = 1e-6) {
  assert(
    Math.abs(actual - expected) < tolerance,
    `Expected ${actual} ≈ ${expected}`,
  );
}

test("native Z-up handle, barcode and hinge pivot map into glTF Y-up space", () => {
  const fridge = load("refrigerator");
  const hinge = fridge.joints[0];
  const pivot = vector(hinge.pivot);
  const transform = motionMatrix(hinge, 1);
  near(pivot.clone().applyMatrix4(transform).distanceTo(pivot), 0);
  const handle = vector(fridge.model.joints[0].handle);
  const open = handle.clone().applyMatrix4(transform);
  assert(open.z > handle.z + 0.4);
  near(open.distanceTo(pivot), handle.distanceTo(pivot));
  near(open.y, handle.y);
  assert(transform.equals(motionMatrix(hinge, 2)));
  const scan = interactionPoints(load("corn_flakes").model).find((p) =>
    p.actions.includes("scan"),
  );
  near(scan.position[1], 0.0335);
  near(vector(scan.position).z, -0.0335);
});

test("mill motion and collider preview agree at the 45 mm travel limit and reset exactly", async () => {
  const { asset, assembly } = await instantiate("cnc_mill");
  const member = assembly.group.getObjectByName(asset.joints[0].members[0]);
  const initial = member.matrix.clone();
  const position = assembly.markers[0].clone();
  assembly.apply({ ...rest, fractions: { feed: 1 } });
  near(member.matrix.elements[14] - initial.elements[14], -0.045);
  near(assembly.markers[0].distanceTo(position) / assembly.scale, 0.045);
  assembly.apply({ ...rest, mode: "collision" });
  const before = assembly.bounds.clone();
  assembly.apply({ ...rest, mode: "collision", fractions: { feed: 1 } });
  assert(!assembly.bounds.isEmpty() && !before.isEmpty());
  assert.equal(member.visible, false);
  const collider = [...assembly.names].find(
    ([mesh, key]) =>
      mesh.visible &&
      asset.model.parts.some((p) => p.link === "feed" && p.name === key),
  );
  assert(collider);
  const z = collider[0].matrix.elements[14];
  assembly.apply({ ...rest, mode: "collision" });
  near(collider[0].matrix.elements[14] - z, 0.045);
  assembly.apply(rest);
  assert(member.matrix.equals(initial));
  assembly.dispose();
});

test("independent slides, wireframe, selection and exploded offsets are reversible", async () => {
  const { asset, assembly } = await instantiate("freezer_bay");
  const [left, right] = asset.joints.map((j) =>
    assembly.group.getObjectByName(j.members[0]),
  );
  const origin = left.matrix.clone(),
    other = right.matrix.clone();
  assembly.apply({ ...rest, fractions: { left: 0.5 }, mode: "wire" });
  near(left.matrix.elements[12] - origin.elements[12], 0.357);
  assert(right.matrix.equals(other));
  assert(left.material.wireframe);
  assembly.apply({ ...rest, selected: right.name, isolate: true });
  assert(!left.visible && right.visible);
  assert(assembly.bounds.equals(assembly.selectedBounds));
  assembly.apply({ ...rest, explode: 1 });
  const expanded = assembly.bounds.getSize(new T.Vector3()).length();
  assembly.apply(rest);
  assert(assembly.bounds.getSize(new T.Vector3()).length() < expanded);
  assert(
    !left.material.wireframe &&
      left.matrix.equals(origin) &&
      right.matrix.equals(other),
  );
  assembly.dispose();
});

test("a repeated placement is selectable independently of identical neighbors", async () => {
  const { asset, assembly } = await instantiate("guest_suite");
  const id = asset.instances.find((i) => i.name.endsWith("_2")).name;
  const original = assembly.bounds.clone();
  assembly.apply({ ...rest, selected: id, isolate: true });
  assert(!assembly.bounds.isEmpty());
  assert(assembly.bounds.equals(assembly.selectedBounds));
  assert(!assembly.bounds.equals(original));
  assembly.group.traverseVisible((node) => {
    if (node.isMesh) assert.equal(assembly.names.get(node), id);
  });
  assembly.apply(rest);
  assert(assembly.bounds.equals(original));
  assembly.dispose();
});
