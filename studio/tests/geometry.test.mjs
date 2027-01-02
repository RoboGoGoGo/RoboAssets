import { test } from "node:test";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { isRoadVehicle } from "../src/catalog.ts";
import { createDrive, roadWheels, travel } from "../src/vehicle.ts";
import { createAssembly } from "../src/assembly.ts";
import {
  decodeAsset,
  fractionAt,
  interactionPoints,
  pythonCode,
} from "../src/assets.ts";
import { controlGroups, noteName } from "../src/controlGroups.ts";
import { controls, deltaPositions, jointFractions } from "../src/delta.ts";
import { collider, motionMatrix, vector } from "../src/geometry.ts";
import { capacity, modelInfo } from "../src/modelInfo.ts";
import { posedPoints, preset, sampleAt } from "../src/pose.ts";
import { leverMotion, plateRise, toolTest } from "../src/toolTests.ts";
import {
  squeezeTest,
  decodeSqueeze,
  squeezeMotion,
} from "../src/squeezeTest.ts";
import { cleanerTest, decodeCleaner } from "../src/cleanerTest.ts";
import { mechanism, playback, toolPreview } from "../src/toolPreview.ts";
import { wheelMotion, wheelTest } from "../src/wheelTest.ts";
import { pressMotion, pressTest } from "../src/pressTest.ts";
import { tongsTest, decodeTongs, tongsMotion } from "../src/tongsTest.ts";
import { peelTest, skinProfile } from "../src/peelTest.ts";
import { slideTest, stripProfile } from "../src/slideTest.ts";

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
const all = [...catalog.items, ...catalog.configurations];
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
  const item = all.find((i) => i.name === name);
  return decodeAsset(
    packet,
    item.kind === "environment" ? { ...item, robot: "preset" } : item,
  );
}
test("stamped utensils preserve their raised grips and the open gaps between fork tines", async () => {
  for (const name of ["dinner_fork", "butter_spreader"]) {
    const { asset, assembly } = await instantiate(name);
    const { model } = asset;
    assert(model.compound);
    assert.match(pythonCode(all.find((m) => m.name === name)), /fidelity="L1"/);
    const proxy = model.parts.find((p) => p.collision);
    const info = modelInfo[name];
    assert.equal(info.grip_points_mm.length, 2);
    assembly.apply({ ...rest, mode: "collision" });
    const [piece] = [...assembly.names].find(
      ([mesh, id]) => mesh.visible && id === proxy.name,
    );
    const mesh = new T.Mesh(piece.geometry);
    mesh.position.copy(vector(proxy.center));
    mesh.updateMatrixWorld();
    const hit = (origin, axis) =>
      new T.Raycaster(vector(origin), vector(axis)).intersectObject(mesh)[0];
    for (const [x, y, z] of info.grip_points_mm) {
      assert(z > 6);
      const sign = Math.sign(x);
      const point = hit([0.04 * sign, y / 1000, z / 1000], [-sign, 0, 0]);
      near(point.point.x, x / 1000, 0.000002);
      assert(!hit([0.04 * sign, y / 1000, 0.002], [-sign, 0, 0]));
    }
    if (name === "dinner_fork") {
      for (const x of [-0.009, -0.003, 0.003, 0.009])
        assert(hit([x, 0.075, 0.04], [0, 0, -1]));
      for (const x of [-0.006, 0, 0.006])
        assert(!hit([x, 0.075, 0.04], [0, 0, -1]));
    }
    mesh.material.dispose();
    assembly.dispose();
  }
});
test("each released Picardie has a hollow collider, matching capacity and translucent skin", () => {
  const glasses = Object.values(modelInfo).filter(
    (m) => m.design === "picardie",
  );
  assert.equal(glasses.length, 6);
  for (const info of glasses) {
    const { model, glb } = load(info.model);
    const part = model.parts.find((p) => p.collision);
    const geometry = collider(part, model.radial);
    assert.equal(geometry.type, "LatheGeometry");
    assert.equal(geometry.parameters.segments, model.radial.sides);
    const cup = new T.Mesh(geometry);
    const rays = new T.Raycaster(
      new T.Vector3(0.004, 0.3, 0.001),
      new T.Vector3(0, -1, 0),
    );
    const [hit] = rays.intersectObject(cup);
    near(hit.point.y + part.center[2], model.radial.sections[0][0]);
    const source = Buffer.from(glb);
    const tree = JSON.parse(
      source.toString("utf8", 20, 20 + source.readUInt32LE(12)),
    );
    assert.equal(tree.materials[0].alphaMode, "BLEND");
    assert(tree.materials[0].pbrMetallicRoughness.baseColorTexture);
    const item = all.find((entry) => entry.name === info.model);
    assert.match(pythonCode(item), /fidelity="L1"/);
    assert.match(
      capacity(info),
      new RegExp("^" + info.nominal_ml + " ml rated"),
    );
    assert.equal(
      capacity(info, 2),
      +(info.interior_ml * 8).toFixed(1) + " ml to the scaled rim",
    );
    geometry.dispose();
    cup.material.dispose();
  }
});
async function instantiate(name) {
  const asset = load(name);
  // Node has no browser image decoder. Load the original mesh and node
  // transforms here. The browser test exercises the embedded textures.
  const loader = new GLTFLoader().register(() => ({
    name: "geometryOnly",
    loadTexture: async () => new T.Texture(),
  }));
  const { scene } = await loader.parseAsync(asset.glb.slice().buffer, "");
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

test("IDEALISK moves only the lever group and resets to its stock pose", async () => {
  const name = "ikea_80584512";
  const fixed = load("ikea_80620341").model;
  assert.equal(toolTest(fixed.name, fixed), undefined);
  assert.equal(toolTest(name, fixed), undefined);
  const { asset, assembly } = await instantiate(name);
  const check = toolTest(name, asset.model);
  assert.equal(check.joint.members.length, 6);
  const withoutPlate = asset.model.parts.filter(
    (p) => p.name !== check.joint.members.at(-1),
  );
  assert.equal(
    toolTest(name, { ...asset.model, parts: withoutPlate }),
    undefined,
  );
  assert.equal(
    createHash("sha256")
      .update(readFileSync("public/tools/" + name + ".ggg"))
      .digest("hex"),
    check.sha256,
  );
  assert.equal(check.samples.length, 81);
  for (const i of [0, check.release, 80])
    near(plateRise(check, i), i === check.release ? 9.62 : 0, 0.01);
  const originals = [...assembly.names]
    .filter(([node]) => node.visible)
    .map(([node, key]) => [node, key, node.matrix.clone()]);
  assert.equal(new Set(originals.map(([, key]) => key)).size, 17);
  for (const [i, value] of check.samples.entries()) {
    assert(value >= 0 && value <= 1);
    assembly.apply({ ...rest, toolFrame: i });
    const motion = leverMotion(check, i);
    for (const [node, key, matrix] of originals) {
      const expected = check.joint.members.includes(key)
        ? matrix.clone().premultiply(motion)
        : matrix;
      assert(node.matrix.equals(expected), key);
    }
  }
  assembly.apply({ ...rest, toolFrame: check.release });
  assembly.apply(rest);
  for (const [node, key, matrix] of originals)
    assert(node.matrix.equals(matrix), key);
  assembly.dispose();
});

for (const [name, specimen, count, blade] of [
  ["ikea_00578322", "russet_burbank", 3, "sculpt_2"],
  ["oxo_y_peeler", "telegraph", 13, "sculpt_6"],
  ["pbr_swivel_peeler", "bolero", 13, "sculpt_6"],
  ["ikea_90578191", "covington", 7, "sculpt_5"],
  ["ikea_40578259", "royal_chantenay", 4, "sculpt_2"],
])
  test(`${name} draws a strip of skin from ${specimen} around its pivot`, async () => {
    const { asset, assembly } = await instantiate(name);
    const t = peelTest(name, asset.model);
    assert.equal(t.specimen, specimen);
    assert(!peelTest(name, { ...asset.model, sites: [] }));
    assert(!peelTest(name, { ...asset.model, compound: false }));
    const bytes = new Uint8Array(
      readFileSync("public/produce/" + t.specimen + ".glb"),
    );
    assert.equal(createHash("sha256").update(bytes).digest("hex"), t.surface);
    const loader = new GLTFLoader().register(() => ({
      name: "geometryOnly",
      loadTexture: async () => new T.Texture(),
    }));
    const { scene } = await loader.parseAsync(bytes.buffer, "");
    assembly.addPeel(t, scene);
    const strip = assembly.group.getObjectByName("precut_skin");
    const cut = assembly.group.getObjectByName("exposed_flesh");
    // The prepared upper surface must lie immediately under the whole track.
    assembly.group.updateMatrixWorld(true);
    const ray = new T.Raycaster();
    for (let i = 0; i <= 32; i++) {
      for (const z of [-0.004, 0, 0.004]) {
        const a = t.start + i * t.step;
        const v = new T.Vector3(
          t.center[0] + t.radius * Math.sin(a),
          t.center[2] + t.radius * Math.cos(a),
          z,
        );
        const start = assembly.group.localToWorld(
          v.clone().add(new T.Vector3(0, 0.003, 0)),
        );
        ray.set(start, new T.Vector3(0, -1, 0));
        const hit = ray.intersectObject(scene)[0];
        const gap = v.y - assembly.group.worldToLocal(hit.point).y;
        assert(gap > 0 && gap < 0.00008, "Skin gap in mm " + gap * 1000);
      }
    }
    assert.equal(strip.parent.visible, false);
    const verts = strip.geometry.getAttribute("position");
    const uv = strip.geometry.getAttribute("uv");
    const parts = [...assembly.names]
      .filter(([node]) => node.visible)
      .map(([node, key]) => [key, node, node.matrix.clone()]);
    assert.equal(parts.length, count);
    const pivot = vector(t.pivot),
      c = vector(t.center);
    const tip = interactionPoints(asset.model).findIndex(
      (s) => s.name === "edge",
    );
    const point = assembly.group.worldToLocal(assembly.markers[tip].clone());
    let peak = 0;
    assert.equal(t.samples.length, 87);
    for (const [frame, [mm, , turn, lift]] of t.samples.entries()) {
      assembly.apply({ ...rest, toolFrame: frame });
      assert(strip.parent.visible);
      const angle = t.angle - (0.001 * mm) / t.radius;
      const axis = c
        .clone()
        .add(
          new T.Vector3(Math.sin(angle), Math.cos(angle), 0).multiplyScalar(
            t.radius + t.offset,
          ),
        );
      for (const [key, node, original] of parts) {
        const transform = node.matrix
          .clone()
          .multiply(original.clone().invert());
        near(pivot.clone().applyMatrix4(transform).distanceTo(axis), 0);
        const direction = t.yaw
          ? new T.Vector3(0, 0, -1)
          : new T.Vector3(Math.cos(t.roll), Math.sin(t.roll), 0);
        const x = direction.transformDirection(transform);
        const moving = t.swivel.members.includes(key);
        near(x.z, 0);
        near(
          Math.atan2(x.y, x.x),
          (moving ? -turn : 0) - angle - t.samples[frame][4],
          0.00004,
        );
        if (key === blade) {
          const current = point
            .clone()
            .applyMatrix4(transform)
            .applyMatrix4(assembly.group.matrixWorld);
          near(current.distanceTo(assembly.markers[tip]), 0);
        }
      }
      const path = skinProfile(t, frame);
      const last = path.at(-1),
        prev = path.at(-2);
      const rise =
        Math.hypot((last.x + prev.x) / 2 - c.x, (last.y + prev.y) / 2 - c.y) -
        t.radius -
        t.height / 2;
      near(lift, rise * 1000, 0.0001);
      peak = Math.max(peak, lift);
      for (const [i, p] of path.entries()) {
        const q = new T.Vector3().fromBufferAttribute(verts, i * 2);
        assert(q.z <= t.width / 2 && q.z > 0.0015);
        near(q.z, cut.geometry.getAttribute("position").getZ(i * 2));
        near(Math.hypot(q.x - p.x, q.y - p.y), t.height / 2);
        if (i) {
          near(Math.hypot(p.x - path[i - 1].x, p.y - path[i - 1].y), t.pitch);
          // The texture should not wrap across a seam on the visible skin.
          assert(Math.abs(uv.getX(2 * i) - uv.getX(2 * i - 2)) < 0.1);
        }
      }
    }
    near(peak, t.tipMm, 0.03);
    assembly.apply(rest);
    assert(!strip.parent.visible);
    for (const [, node, original] of parts)
      assert(node.matrix.equals(original));
    assembly.dispose();
  });

test("the plane draws across a fixed strip and returns to its initial pose on exit", async () => {
  for (const name of ["cheese_plane", "pbr_koncis_cheese_plane"]) {
    const { asset, assembly } = await instantiate(name);
    const model = asset.model;
    const test = slideTest(name, model);
    assert.equal(slideTest(name, { ...model, sites: [] }), undefined);
    assert.equal(slideTest(name, { ...model, compound: false }), undefined);
    const strip = assembly.group.getObjectByName("precut_strip");
    assert.equal(strip.parent.visible, false);
    const originals = [...assembly.names]
      .filter(([node]) => node.visible)
      .map(([node]) => [node, node.matrix.clone()]);
    const blade = interactionPoints(model).findIndex((s) => s.name === "blade");
    assert.equal(originals.length, 2);
    const marker = assembly.markers[blade].clone();
    const start = assembly.group.position.clone();
    const vertices = strip.geometry.getAttribute("position");
    let peak = 0;
    assert.equal(test.samples.length, 87);
    for (const [frame, [mm, force]] of test.samples.entries()) {
      assembly.apply({ ...rest, toolFrame: frame });
      assert(strip.parent.visible);
      assert(Math.abs(force) <= test.peakN + 0.00001);
      assert(mm >= 0 && mm < 32.01);
      const sections = stripProfile(test, frame);
      assert.equal(sections.length, 25);
      near(sections[0].y, test.y);
      near(sections[0].z, test.height / 2 + 0.00001);
      for (let i = 1; i < sections.length; i++) {
        near(
          Math.hypot(
            sections[i].y - sections[i - 1].y,
            sections[i].z - sections[i - 1].z,
          ),
          test.pitch,
          1e-10,
        );
      }
      peak = Math.max(peak, sections.at(-1).z);
      for (const [node, original] of originals) {
        assert(
          node.matrix.equals(
            original
              .clone()
              .premultiply(new T.Matrix4().makeTranslation(0, 0, mm / 1000)),
          ),
        );
      }
      near(assembly.markers[blade].z - marker.z, (mm / 1000) * assembly.scale);
      near(assembly.bounds.min.y, assembly.base);
      for (let i = 0; i < vertices.count; i++) {
        assert(Number.isFinite(vertices.getZ(i)));
        assert(vertices.getY(i) > -0.00005);
      }
    }
    assert(peak > test.height);
    near(test.samples.at(-1)[0], test.stroke * 1000, 0.002);
    assembly.apply(rest);
    assert(!strip.parent.visible);
    assert(start.equals(assembly.group.position));
    assert(marker.equals(assembly.markers[blade]));
    for (const [node, original] of originals)
      assert(node.matrix.equals(original));
    assembly.dispose();
  }
});

test("all road models have paired wheels and reversible steering", () => {
  const road = all.filter(isRoadVehicle);
  assert.equal(road.length, 70);
  assert(!road.some((item) => item.name === "flat_deck_module"));
  for (const { name } of road) {
    const asset = load(name);
    const gear = roadWheels(asset);
    const pose = { x: 0, y: 0, yaw: 0 };
    assert.equal(
      gear.wheels.length,
      name.startsWith("tandem_") || name === "intercity_coach" ? 6 : 4,
    );
    assert(gear.wheels.every((w) => w.parts.length === 3));
    travel(gear, pose, 4, 0.35);
    const [left, right] = gear.wheels;
    assert(left.steering > right.steering && right.steering > 0);
    assert(Math.abs(left.roll) < Math.abs(right.roll));
    assert(gear.wheels.slice(2).every((w) => w.steering === 0));
    if (name === "family_sedan") {
      near(pose.x, -3.64896593257416);
      near(pose.y, -1.69290184574041);
      near(pose.yaw, 0.50771739016138);
      near(left.roll, -11.81796051125639);
    }
    travel(gear, pose, -4, 0.35);
    for (const value of Object.values(pose)) near(value, 0);
    for (const w of gear.wheels) near(w.roll, 0);
  }
});

test("driving steers the complete front wheel, lights the brakes and resets the rig", async () => {
  const { asset, assembly } = await instantiate("family_sedan");
  const root = assembly.group.children[0];
  const tire = root.getObjectByName("body_1");
  const rim = root.getObjectByName("body_2");
  const tail = root.getObjectByName("body_22");
  const original = tail.material;
  const restTire = tire.matrix.clone();
  const restRim = rim.matrix.clone();
  const drive = createDrive(asset, root, () => {});
  drive.reset(true);
  drive.input("forward", true);
  drive.input("left", true);
  for (let i = 0; i < 10; i++) drive.tick(0.05);
  assert(root.rotation.y > 0);
  assert(!tire.matrix.equals(restTire));
  assert(!rim.matrix.equals(restRim));
  const delta = tire.matrix.clone().multiply(restTire.clone().invert());
  const moved = delta.multiply(restRim);
  moved.elements.forEach((v, i) => near(v, rim.matrix.elements[i]));
  const pose = { ...drive.pose };
  drive.input("brake", true);
  drive.tick(0.05);
  assert.deepEqual(drive.pose, pose);
  assert(tail.material.emissiveIntensity > 1);
  drive.reset(false);
  assert(tire.matrix.equals(restTire));
  assert(rim.matrix.equals(restRim));
  assert.equal(tail.material, original);
  assert.equal(root.rotation.y, 0);
  drive.dispose();
  assembly.dispose();
});

test("wood and stone share tiles per assembly and stay attached during motion", async () => {
  const { asset, assembly } = await instantiate("writing_desk");
  const mesh = (name) => assembly.group.getObjectByName(name);
  const oak = mesh("top").material.map;
  const stone = mesh("pedestal_cap").material.map;
  assert(oak.isDataTexture && stone.isDataTexture && oak !== stone);
  const drawer = mesh("pedestal_drawer_0_panel");
  assert.equal(drawer.material.map, oak);
  assert.equal(mesh("pedestal_drawer_0_rail_a").material.map, oak);
  for (const tile of [oak, stone]) {
    assert(tile.generateMipmaps);
    assert.equal(tile.wrapS, T.RepeatWrapping);
    assert.equal(tile.wrapT, T.RepeatWrapping);
    assert(new Set(tile.image.data).size > 32);
  }
  const uv = drawer.geometry.getAttribute("uv");
  assert.equal(uv.count, drawer.geometry.getAttribute("position").count);
  assert(uv.array.every(Number.isFinite));
  const original = uv.array.slice();
  const pose = drawer.matrix.clone();
  const joint = asset.joints.find((j) => j.members.includes(drawer.name));
  assembly.apply({ ...rest, fractions: { [joint.name]: 1 } });
  assert(!pose.equals(drawer.matrix));
  assert.deepEqual(drawer.geometry.getAttribute("uv").array, original);
  let disposed = 0;
  oak.addEventListener("dispose", () => disposed++);
  assembly.dispose();
  assert.equal(disposed, 1);
});

test("room patterns use qualified names and offset adjacent floorboards", async () => {
  const { assembly } = await instantiate("vacuum_apartment");
  const boards = [];
  assembly.group.traverse((node) => {
    if (node.userData.name?.startsWith("studio_oak_floor.fixed_"))
      boards.push(node);
  });
  assert(boards.length > 1);
  const [a, b] = boards;
  assert(a.material.map?.isDataTexture);
  assert.equal(a.material.map, b.material.map);
  assert.notDeepEqual(
    a.geometry.attributes.uv.array,
    b.geometry.attributes.uv.array,
  );
  assembly.dispose();
});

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
  const { asset, assembly } = await instantiate("studio_lounge");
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

test("signed multi-link controls track the picker contacts through lift, extension and wrist roll", async () => {
  const { asset, assembly } = await instantiate("shelf_picker_robot");
  const names = interactionPoints(asset.model).map((p) => p.name);
  const contact = (side) =>
    assembly.markers[names.indexOf(side + "_contact")].clone();
  const open = contact("left");
  const pose = asset.rig.poses.pick;
  const fractions = Object.fromEntries(
    asset.joints.map((j) => [j.name, fractionAt(j, pose[j.name])]),
  );
  assert(fractionAt(asset.joints.find((j) => j.name === "lift")) > 0);
  assembly.apply({ ...rest, fractions });
  const change = contact("left").sub(open).divideScalar(assembly.scale);
  near(change.x, -0.017);
  near(change.y, 0.428);
  near(change.z, 0.4);
  near(contact("right").distanceTo(contact("left")) / assembly.scale, 0.088);
  const wrist = asset.joints.find((j) => j.name === "wrist_roll");
  assembly.apply({
    ...rest,
    fractions: { ...fractions, wrist_roll: fractionAt(wrist, Math.PI / 2) },
  });
  near(
    Math.abs(contact("left").y - contact("right").y) / assembly.scale,
    0.088,
  );
  assembly.apply(rest);
  near(contact("left").distanceTo(open), 0);
  assembly.dispose();
});

test("the three delta controls recover all 17 calibrated joint values", () => {
  const asset = load("delta_picker_robot");
  const { controller, poses } = asset.rig;
  const fields = controls(asset);
  assert.equal(fields.length, 3);
  for (const [title, xyz] of Object.entries(controller.targets)) {
    const fractions = jointFractions(
      asset,
      Object.fromEntries(fields.map((a, i) => [a.name, fractionAt(a, xyz[i])])),
    );
    assert.equal(Object.keys(fractions).length, 17);
    for (const j of asset.joints)
      near(
        fractions[j.name] * j.travel + j.lower,
        poses[title][j.name] ?? 0,
        1e-9,
      );
  }
  assert.throws(() => deltaPositions(controller, [0, 0, 1]), /workspace/);
});

test("room previews move both the dog body and its local members and reset exactly", async () => {
  const { asset, assembly } = await instantiate("studio_lounge");
  const names = new Map();
  assembly.group.traverse((n) => names.set(n.userData.name ?? n.name, n));
  const body = names.get("robot_dog");
  const foot = names.get("robot_dog.front_left_foot");
  const root = body.matrix.clone(),
    local = foot.matrix.clone();
  const initial = assembly.bounds.clone();
  assert(asset.roomViews.some(({ title }) => title === "Crouch"));
  const crouch = { ...rest, roomView: "Crouch", selected: "robot_dog" };
  assembly.apply(crouch);
  assert(!body.matrix.equals(root));
  assert(!foot.matrix.equals(local));
  assert(assembly.selectedBounds.min.y > assembly.bounds.min.y);
  const moved = foot.matrixWorld.clone();
  assembly.apply({ ...crouch, roomView: "Inspect" });
  assembly.apply(crouch);
  assert(foot.matrixWorld.equals(moved));
  assembly.apply(rest);
  assert(body.matrix.equals(root) && foot.matrix.equals(local));
  assert(assembly.bounds.equals(initial));
  assembly.dispose();
});

test("test pieces follow exact hand presets and the inspector tracks the same points as the scene", async () => {
  let shown = 0;
  for (const item of all.filter((row) => row.mount)) {
    const { asset, assembly } = await instantiate(item.name);
    try {
      const pieces = assembly.group.children.filter(
        (p) => p.isMesh && !assembly.names.has(p),
      );
      const active = () => pieces.filter((p) => p.visible);
      assert.equal(active().length, 0);
      for (const [key, sample] of Object.entries(asset.rig.samples)) {
        const fractions = preset(asset, key);
        assert.equal(sampleAt(asset, fractions), key);
        assembly.apply({ ...rest, fractions });
        assert.equal(active().length, 1);
        assert.equal(active()[0].name, sample.name);
        assert.equal(assembly.sample, active()[0]);
        near(active()[0].position.distanceTo(vector(sample.center)), 0);
        if (sample.profile) {
          const stock = load(sample.name);
          assert(stock.native.length > 0);
          const mesh = active()[0].geometry;
          const positions = mesh.getAttribute("position");
          let inner = Infinity;
          for (let i = 0; i < positions.count; i++)
            inner = Math.min(
              inner,
              Math.hypot(positions.getX(i), positions.getZ(i)),
            );
          near(inner, Math.min(...sample.profile.map(([r]) => r)));
        }
        const points = posedPoints(asset, fractions);
        for (const [i, point] of points.entries()) {
          const world = vector(point.position).applyMatrix4(
            assembly.group.matrixWorld,
          );
          near(world.distanceTo(assembly.markers[i]), 0);
        }
        if (key === "pinch") {
          const position = (name) =>
            vector(points.find((p) => p.name === name).position);
          near(
            position("thumb_contact").distanceTo(position("index_contact")),
            0.024,
          );
        }
        for (const overrides of [
          { hideSample: true },
          { explode: 0.01 },
          { mode: "collision" },
          { isolate: true },
          { fractions: {} },
        ]) {
          assembly.apply({ ...rest, fractions, ...overrides });
          assert.equal(active().length, 0);
          assert.equal(assembly.sample, undefined);
        }
        shown++;
      }
    } finally {
      assembly.dispose();
    }
  }
  assert.equal(shown, 31 * (1 + Object.keys(catalog.mounts).length));
});

test("grouped controls cover both mounted hands, steerable wheels and every note once", () => {
  for (const name of [
    "wheeled_humanoid",
    "dexterous_left_hand",
    "dexterous_right_hand",
    "polar_loading_robot_with_dexterous_left_hand",
    "cylindrical_robot_with_dexterous_right_hand",
    "stage_piano",
  ]) {
    const fields = controls(load(name));
    const groups = controlGroups(name, fields);
    const keys = (list) => list.map((j) => j.name).sort();
    assert.deepEqual(keys(groups.flatMap((g) => g.fields)), keys(fields));
    assert(groups.every((g) => g.fields.length > 0));
    if (name === "stage_piano") {
      assert.deepEqual(
        groups.map((g) => g.name),
        ["C2 – B2", "C3 – B3", "C4 – B4", "C5 – B5", "C6 – C7"],
      );
      assert.equal(noteName(groups[2].fields[1].name), "C♯4");
      continue;
    }
    const mounted = name === "wheeled_humanoid";
    const fingers = groups.filter((g) => g.hand !== undefined);
    assert.equal(fingers.length, mounted ? 10 : 5);
    assert(fingers.every((g) => g.fields.length === 4));
    if (mounted)
      assert.deepEqual(
        groups.filter((g) => !g.hand).map((g) => g.fields.length),
        [4, 6, 6, 8],
      );
  }
});

test("brushed metal uses one still-frame roughness texture and releases it during motion", async () => {
  const { assembly } = await instantiate("espresso_tamper");
  const metal = assembly.group.getObjectByName("body_0").material;
  const grain = metal.roughnessMap;
  assert(grain.isDataTexture);
  assert.equal(metal.map, null);
  const value = metal.roughness;
  let disposed = 0;
  grain.addEventListener("dispose", () => disposed++);
  for (let i = 0; i < 3; i++) {
    assembly.metalDetail(false);
    assert.equal(metal.roughnessMap, null);
    near(metal.roughness, value * 0.8);
    assembly.metalDetail(true);
    assert.equal(metal.roughnessMap, grain);
    near(metal.roughness, value);
  }
  assembly.metalDetail(false);
  assembly.dispose();
  assert.equal(disposed, 1);
});

test("part finishes, floor contact and handle travel survive scaling and reset", async () => {
  const { assembly, asset } = await instantiate("dresser");
  const mesh = (name) => assembly.group.getObjectByName(name);
  const panel = mesh("drawer_3_panel"),
    other = mesh("drawer_2_panel");
  const m = panel.material,
    neighbor = other.material;
  const size = assembly.bounds.getSize(new T.Vector3());
  const floor = assembly.bounds.min.y;
  const edits = {
    scale: 1.25,
    surfaces: { drawer_3_panel: { finish: "metal", color: "#4a859a" } },
    friction: {},
  };
  assembly.apply({ ...rest, edits });
  near(assembly.bounds.min.y, floor);
  near(
    assembly.bounds
      .getSize(new T.Vector3())
      .distanceTo(size.multiplyScalar(1.25)),
    0,
  );
  assert.notEqual(panel.material, m);
  assert.equal(panel.material.color.getHexString(), "4a859a");
  assert.equal(other.material, neighbor);
  assert.equal(panel.material.map, m.map);
  const origin = panel.getWorldPosition(new T.Vector3());
  const j = asset.joints.find((j) => j.name === "drawer_3");
  assembly.apply({ ...rest, edits, fractions: { drawer_3: 1 } });
  near(
    panel.getWorldPosition(new T.Vector3()).distanceTo(origin),
    j.travel * 1.25 * assembly.scale,
  );
  assembly.apply(rest);
  assert.equal(panel.material, m);
  near(assembly.group.scale.x, assembly.scale);
  near(assembly.bounds.min.y, floor);
  assembly.dispose();
});

test("IDEALISK keeps its three pivots aligned through a two-pad squeeze", async () => {
  const name = "ikea_46956800";
  const { asset, assembly } = await instantiate(name);
  const t = squeezeTest(name, asset.model);
  assert(t && !squeezeTest(name, { ...asset.model, parts: [] }));
  assert(!squeezeTest(name, { ...asset.model, compound: false }));
  const raw = readFileSync("public/tools/" + name + ".zip");
  const bad = Buffer.from(raw);
  bad[100] ^= 1;
  await assert.rejects(decodeSqueeze(t, asset.glb, bad), /does not match/);
  await assert.rejects(
    decodeSqueeze(t, load("ikea_00578322").glb, raw),
    /does not match/,
  );
  const { glb, tea } = await decodeSqueeze(t, asset.glb, raw);
  const { scene } = await new GLTFLoader()
    .register(() => ({
      name: "geometryOnly",
      loadTexture: async () => new T.Texture(),
    }))
    .parseAsync(new Uint8Array(glb).buffer, "");
  assembly.addSqueeze(t, scene, tea);
  const fixture = assembly.group.getObjectByName("squeeze_fixture");
  const leaves = fixture.children.filter((n) => n.name.startsWith("tea_"));
  assert.equal(leaves.length, 32);
  assert.equal(t.samples.length, 169);
  const data = modelInfo[name];
  assert.equal(data.basket.strands_per_half, 132);
  assert.equal(data.mechanism.paired_with, "right");
  const axis = vector(t.links.left.pivot);
  const anchor = axis.clone().applyMatrix4(squeezeMotion(t, 0)("sculpt_0"));
  const original = new Map();
  for (const [mesh, id] of assembly.names)
    if (mesh.visible) original.set(id, mesh.matrix.clone());
  let max = 0;
  for (const [frame, row] of t.samples.entries()) {
    assembly.apply({ ...rest, toolFrame: frame });
    assert(fixture.visible);
    const transform = squeezeMotion(t, frame);
    for (const [id, arm] of [
      ["sculpt_5", "sculpt_6"],
      ["sculpt_11", "sculpt_12"],
    ]) {
      near(axis.clone().applyMatrix4(transform(id)).distanceTo(anchor), 0);
      // The two swaged heads have different depths. Test the pin axis
      // 7.45 mm toward the handle and 11.98 mm from the centre line.
      const rivet = axis
        .clone()
        .addScaledVector(vector(t.links.coil.axis), 0.00745);
      rivet.x += id === "sculpt_5" ? -0.01198 : 0.01198;
      near(
        rivet
          .clone()
          .applyMatrix4(transform(id))
          .distanceTo(rivet.clone().applyMatrix4(transform(arm))),
        0,
        0.000002,
      );
    }
    for (const [mesh, id] of assembly.names)
      if (mesh.visible) {
        const actual = mesh.matrix
          .clone()
          .multiply(original.get(id).clone().invert());
        for (let i = 0; i < 16; i++)
          near(actual.elements[i], transform(id).elements[i]);
      }
    for (const leaf of leaves) {
      near(leaf.quaternion.length(), 1);
      assert(leaf.position.y > 0.009);
    }
    assert.equal(
      leaves.filter((m) => m.position.y < 0.094 - t.half - t.radius).length,
      row[9],
    );
    max = Math.max(max, row[0]);
  }
  near(max, t.links.left.travel, 0.001);
  assert.equal(t.samples.at(-1)[9], 32);
  assert(
    leaves.every(
      (m) =>
        m.position.y < 0.035 && Math.hypot(m.position.x, m.position.z) < 0.03,
    ),
  );
  assembly.apply(rest);
  assert(!fixture.visible);
  for (const [mesh, id] of assembly.names)
    if (mesh.visible) assert.deepEqual(mesh.matrix, original.get(id));
  assembly.dispose();
});

for (const name of ["pbr_serving_tongs", "pbr_tillampad_grill_tongs"])
  test(`${name} uses one pivot, two pads and a free tomato in each transfer`, async () => {
    const { asset, assembly } = await instantiate(name);
    const test = tongsTest(name, asset.model);
    assert(test && !tongsTest(name, { ...asset.model, parts: [] }));
    const raw = readFileSync("public/tools/" + name + ".zip");
    const invalid = Buffer.from(raw);
    invalid[100] ^= 1;
    await assert.rejects(
      decodeTongs(test, asset.glb, invalid),
      /does not match/,
    );
    await assert.rejects(
      decodeTongs(test, load("ikea_46956800").glb, raw),
      /does not match/,
    );
    const runs = await decodeTongs(test, asset.glb, raw);
    assert.equal(runs.size, 12);
    assert.equal(test.default, "campari");
    for (const [key, t] of runs) {
      const item = t.trials.find((i) => i.key === key);
      const mesh = readFileSync("public/produce/" + key + ".glb");
      assert.equal(
        createHash("sha256").update(mesh).digest("hex"),
        item.surface,
      );
      const { scene } = await new GLTFLoader()
        .register(() => ({
          name: "geometryOnly",
          loadTexture: async () => new T.Texture(),
        }))
        .parseAsync(new Uint8Array(mesh).buffer, "");
      assembly.setTongs(t, scene);
      const all = assembly.group.children.filter(
        (n) => n.name === "tongs_fixture",
      );
      assert.equal(all.length, 1);
      const [fixture] = all;
      const driver = fixture.getObjectByName("lock_driver");
      const wire = name === "pbr_tillampad_grill_tongs";
      assert.equal(driver.children.length, wire ? 2 : 1);
      if (wire) {
        near(driver.children[0].position.z, -t.collar.offset);
        near(driver.children[1].position.z, t.collar.offset);
      }
      for (const frame of [0, 40, 120, 195, 278, 400]) {
        assembly.apply({ ...rest, toolFrame: frame, toolVariety: key });
        assert(fixture.visible);
        const r = t.samples[frame];
        const anchor = vector(r.slice(0, 3));
        near(driver.position.x, r[0]);
        near(driver.position.y, r[2] + (wire ? t.collar.z : 0));
        near(
          driver.position.z,
          -r[1] - (wire ? t.collar.y - r[8] : t.eye + r[8]),
        );
        const transform = tongsMotion(t, frame);
        for (const joint of [t.links.left, t.links.right]) {
          const pivot = vector(joint.pivot).applyMatrix4(
            transform(joint.members[0]),
          );
          near(pivot.distanceTo(anchor), 0, 1e-7);
        }
        near(scene.position.distanceTo(vector(r.slice(9, 12))), 0);
        near(scene.quaternion.length(), 1);
        if (frame === 195) near(scene.position.y, 0.065, 0.0004);
        if (frame === 400) near(scene.position.x, 0.105, 0.0005);
      }
      assembly.apply(rest);
      assert(!fixture.visible);
    }
    assembly.dispose();
  });

for (const name of [
  "pizza_wheel",
  "ikea_20578260",
  "pbr_havstulpan_pizza_cutter",
]) {
  test(`${name} rolls about its axle and releases the board on exit`, async () => {
    const { asset, assembly } = await instantiate(name);
    const t = wheelTest(name, asset.model);
    assert(t && !wheelTest(name, { ...asset.model, sites: [] }));
    assert(!wheelTest(name, { ...asset.model, compound: false }));
    assert.equal(toolPreview(name, asset.model), t);
    assert.equal(playback(t).label, "Roll test");
    assert.equal(mechanism(t).suffix, ".wheel.ggg");
    const body = readFileSync("public/tools/" + name + ".ggg");
    assert.equal(createHash("sha256").update(body).digest("hex"), t.sha256);
    const root = assembly.group.getObjectByName("wheel_test");
    assert(root && !root.visible && !root.children.length);
    const originals = [...assembly.names]
      .filter(([node]) => node.visible)
      .map(([node, key]) => [node, key, node.matrix.clone()]);
    const height = assembly.group.position.y;
    const pivot = vector(t.wheel.pivot);
    const wheel = t.wheel.members[0];
    assert(originals.some(([, key]) => key === wheel));
    assert.equal(t.samples.length, 191);
    for (const [i, [x, z, angle, front, back]] of t.samples.entries()) {
      const motion = wheelMotion(t, i);
      const axle = pivot.clone().applyMatrix4(motion(wheel));
      near(axle.x, x - t.stroke / 2);
      near(axle.y, t.radius + z);
      near(axle.z, 0);
      near(axle.distanceTo(pivot.clone().applyMatrix4(motion("handle"))), 0);
      const radial = vector([0, 1, 0]).transformDirection(motion(wheel));
      const reference = vector([0, 1, 0]).transformDirection(motion("handle"));
      near(radial.dot(reference), Math.cos(angle));
      near(radial.cross(reference).z, Math.sin(angle));
      assert(Math.abs(x - t.radius * angle) * 1000 <= t.slipMm + 0.001);
      if (i % 19) continue;
      assembly.apply({ ...rest, toolFrame: i });
      assert(root.visible);
      near(root.getObjectByName("near_half").position.y, front);
      near(root.getObjectByName("far_half").position.y, -back);
      for (const [node, key, matrix] of originals) {
        assert(
          node.matrix.equals(matrix.clone().premultiply(motion(key))),
          key,
        );
      }
    }
    assembly.apply(rest);
    assert(!root.visible);
    near(assembly.group.position.y, height);
    for (const [node, key, matrix] of originals)
      assert(node.matrix.equals(matrix), key);
    assembly.dispose();
  });
}

test("KONCIS keeps the ram on its moving pin and the garlic on the removable basket", async () => {
  const name = "ikea_30578194",
    { asset, assembly } = await instantiate(name);
  const t = pressTest(name, asset.model);
  assert(t && !pressTest(name, { ...asset.model, parts: [] }));
  assert(!pressTest(name, { ...asset.model, compound: false }));
  const body = readFileSync("public/tools/" + name + ".ggg");
  assert.equal(createHash("sha256").update(body).digest("hex"), t.sha256);
  const food = assembly.group.getObjectByName("pressed_garlic");
  assert(food && !food.visible);
  const pieces = food.children.filter((c) => c.name.startsWith("garlic_"));
  assert.equal(pieces.length, 52);
  // Sum the signed tetrahedra of the displayed strands, after scaling.
  const volumes = pieces.map(({ geometry: g }) => {
    const a = new T.Vector3(),
      b = new T.Vector3(),
      c = new T.Vector3();
    const index = g.index.array,
      p = g.attributes.position;
    let total = 0;
    for (let i = 0; i < index.length; i += 3) {
      a.fromBufferAttribute(p, index[i]);
      b.fromBufferAttribute(p, index[i + 1]);
      c.fromBufferAttribute(p, index[i + 2]);
      total += a.dot(b.cross(c));
    }
    return Math.abs(total) / 6;
  });
  const { lever, piston, basket } = t.links;
  let previous = 0;
  assert.equal(t.samples.length, 281);
  for (const [i, [q, , slide, , , swept]] of t.samples.entries()) {
    const transform = pressMotion(t, i);
    const pin = vector(piston.pivot);
    near(
      pin
        .clone()
        .applyMatrix4(transform(piston.members[0]))
        .distanceTo(pin.clone().applyMatrix4(transform(lever.members[0]))),
      0,
      1e-7,
    );
    const rim = transform(basket.members[0]);
    const base = pressMotion(t, 0)(basket.members[0]);
    near(rim.elements[13] - base.elements[13], slide, 1e-8);
    assert(slide < 1e-6 || q > 2.75);
    assert(swept >= previous);
    previous = swept;
    if (i % 5) continue;
    assembly.apply({ ...rest, toolFrame: i });
    assert(food.visible);
    near(food.position.y, t.paste.outletY * 0.001 + slide);
    const shown = pieces.reduce(
      (s, p, j) => s + (p.visible ? volumes[j] * p.scale.y : 0),
      0,
    );
    near(shown, Math.max(0, swept - t.paste.retained), 1e-6);
  }
  near(food.position.y, t.paste.outletY * 0.001 + 0.054, 2e-6);
  near((previous - t.paste.retained) * 0.001, 1.9814, 0.0001);
  assembly.apply({ ...rest, toolFrame: 0 });
  assert(pieces.every((p) => !p.visible));
  assembly.apply(rest);
  assert(!food.visible);
  assembly.dispose();
});

test("OXO reverses on one pin and frees 44 independent pieces in the chamber", async () => {
  const name = "pbr_garlic_press";
  const { asset, assembly } = await instantiate(name);
  const t = toolPreview(name, asset.model);
  assert(t && t === cleanerTest(name, asset.model));
  assert(!cleanerTest(name, { ...asset.model, parts: [] }));
  assert(!cleanerTest(name, { ...asset.model, compound: false }));
  assert.deepEqual(playback(t), { label: "Press test", load: "cleaner" });
  assert.equal(mechanism(t).suffix, ".press.ggg");
  assert.equal(
    createHash("sha256")
      .update(readFileSync("public/tools/" + name + ".ggg"))
      .digest("hex"),
    t.sha256,
  );
  const raw = readFileSync("public/tools/" + name + ".zip");
  await assert.rejects(
    decodeCleaner(t, asset.glb, raw.subarray(2)),
    /does not match/,
  );
  await assert.rejects(
    decodeCleaner(t, asset.glb.subarray(2), raw),
    /does not match/,
  );
  await assert.rejects(
    decodeCleaner({ ...t, residue: 43 }, asset.glb, raw),
    /Incomplete/,
  );
  const data = await decodeCleaner(t, asset.glb, raw);
  assembly.addCleaner(t, data);
  const pieces = assembly.group.getObjectByName("press_residue");
  assert(pieces && !pieces.visible && pieces.count === 44);
  const matrix = new T.Matrix4();
  const position = new T.Vector3();
  const pin = vector(t.drive.pivot);
  const arm = assembly.group.getObjectByName(t.drive.members[0]);
  const start = arm.matrix.clone();
  const target = pin.clone().applyMatrix4(pieces.matrix);
  for (const [frame, [angle, count]] of t.samples.entries()) {
    assembly.apply({ ...rest, toolFrame: frame });
    assert(pieces.visible);
    near(
      pin
        .clone()
        .applyMatrix4(start.clone().invert())
        .applyMatrix4(arm.matrix)
        .distanceTo(target),
      0,
    );
    assert(count >= 0 && count <= 44);
    assert(angle > -0.001 && angle < t.drive.travel + 0.001);
    for (let i = 0; i < 44; ++i) {
      pieces.getMatrixAt(i, matrix);
      near(matrix.determinant(), 1);
      position.setFromMatrixPosition(matrix);
      const offset = (frame * 44 + i) * 28;
      const xyz = [0, 4, 8].map((n) => data.getFloat32(offset + n, true));
      near(position.distanceTo(vector(xyz)), 0);
      position.applyMatrix4(pieces.matrix);
      assert(position.distanceTo(vector(t.chamber)) < 0.05);
    }
  }
  assert.deepEqual(t.samples.at(-1).slice(1), [44, 44]);
  assembly.apply(rest);
  assert(!pieces.visible);
  assert.deepEqual(arm.matrix.elements, start.elements);
  assembly.dispose();
});
