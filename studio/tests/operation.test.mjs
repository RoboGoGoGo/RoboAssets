import { test } from "node:test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import {
  stitchPose,
  toolPose,
  toolLinks,
  travelLimits,
} from "../src/operation.ts";
import { motionMatrix, vector } from "../src/geometry.ts";
import { decodeAsset } from "../src/assets.ts";
const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
const packet = (item) =>
  JSON.parse(
    readFileSync(`public/catalog/${catalog.version}/${item.name}.json`),
  );

test("all Operate tools complete a bounded cycle without disturbing storage", () => {
  let count = 0;
  for (const item of catalog.items.filter(
    (i) => i.quality?.definition === "collection/operate.py",
  )) {
    const { joints } = packet(item);
    const start = { drawer_1: 0.4, load_bed: 1 };
    const action = toolLinks(joints);
    assert(action.length > 0, item.name);
    for (let k = 0; k <= 20; k++) {
      const pose = toolPose(joints, start, k / 20);
      assert.equal(pose.drawer_1, 0.4);
      for (const j of action) {
        const value = pose[j.name] ?? 0;
        assert(value >= 0 && value <= 1);
        if (k === 10) {
          assert(value > 0.4, item.name);
          if (joints.some((q) => q.name === "load_bed"))
            assert.equal(pose.load_bed, 0);
        }
      }
    }
    assert.deepEqual(toolPose(joints, start, 1), start);
    count++;
  }
  assert.equal(count, 2000);
});

test("sewing moves the fabric between needle strokes and respects the end stop", () => {
  const start = {
    machine_x: 73,
    machine_front: 81,
    drawer_2: 0.7,
    stitch_length: 1,
  };
  const down = stitchPose(start, 0.4);
  assert.equal(down.needle, 1);
  assert.equal(down.fabric_feed, 0);
  assert.equal(down.presser_foot, 0);
  const next = stitchPose(start, 1);
  assert.equal(next.needle, 0);
  assert.equal(next.fabric_feed, 5 / 60);
  assert.equal(next.machine_x, 73);
  assert.equal(next.drawer_2, 0.7);
  assert.equal(stitchPose(start, 13).fabric_feed, 1);
});

test("all sewing setups clear the desk and supplies at the placement limits", () => {
  const desks = catalog.items.filter((i) => i.family === "sewing_desks");
  assert.equal(desks.length, 100);
  for (const item of desks) {
    const asset = decodeAsset(packet(item), item);
    const { left, right, forward } = travelLimits(item.name);
    const parts = asset.model.parts;
    const machine = parts.filter((p) => p.name.startsWith("machine_"));
    const joints = new Map(asset.joints.map((j) => [j.name, j]));
    for (const name of [
      "needle",
      "handwheel",
      "presser_foot",
      "fabric_feed",
      "thread_spool",
      "tension",
      "stitch_width",
      "stitch_length",
    ]) {
      const j = joints.get(name);
      assert(j && j.members.every((n) => n.startsWith("machine_")));
    }
    const supplies = parts.filter(
      (p) =>
        !p.name.startsWith("machine_") &&
        p.center[2] + p.size[2] / 2 > 0.754001,
    );
    for (const p of machine) {
      for (const q of supplies) {
        const [dx, dy, dz] = p.center.map(
          (v, i) => (p.size[i] + q.size[i]) / 2,
        );
        const [x, y, z] = p.center;
        const [u, v, w] = q.center;
        const pull = q.link.startsWith("supply_spool_")
          ? joints.get(q.link).travel
          : 0;
        assert(
          x + right / 1000 <= u - dx ||
            x + left / 1000 >= u + dx ||
            y <= v - pull - dy ||
            y - forward / 1000 >= v + dy ||
            Math.abs(z - w) >= dz - 1e-8,
          item.name + " " + p.name + " " + q.name,
        );
      }
    }
    const needle = asset.model.joints.find((j) => j.name === "needle");
    const tip = vector(needle.handle);
    assert(tip.clone().applyMatrix4(motionMatrix(needle, 1)).y < tip.y - 0.03);
  }
});

test("cycles retract fully extended tools and keep the press clear of the loading bed", () => {
  const slide = [{ name: "lower_probe" }];
  assert.equal(toolPose(slide, { lower_probe: 1 }, 0.5).lower_probe, 0);
  const press = [{ name: "load_bed" }, { name: "tamp" }];
  const start = { load_bed: 0.8, tamp: 1 };
  for (let i = 0; i <= 100; i++) {
    const q = toolPose(press, start, i / 100);
    if (q.load_bed > 0 && q.load_bed < 0.8) assert.equal(q.tamp, 0);
  }
  assert.deepEqual(toolPose(press, start, 1), start);
});
