import { test } from "node:test";
import { createHash } from "node:crypto";
import { padPath, padNote } from "../src/padPaths.ts";
import { produce } from "../src/produce.ts";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { dropProxy } from "../src/assets.ts";
import { gripTarget, simulateGrip } from "../src/grip.ts";
import { gripPads } from "../src/gripPads.ts";
import { vector } from "../src/geometry.ts";
import products from "../data/product-checks.json" with { type: "json" };
import { modelInfo } from "../src/modelInfo.ts";

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
const items = new Map(catalog.items.map((i) => [i.name, i]));
const settings = { opening: 0.085, force: 10, padFriction: 0.8, height: 0.08 };
function target(name, edits, reviewed = false, expectedDigest) {
  const { native, rig, joints, file } = JSON.parse(
    readFileSync(`public/catalog/${catalog.version}/${name}.json`),
  );
  if (expectedDigest)
    assert.equal(
      digest(inflateSync(Buffer.from(file, "base64"))),
      expectedDigest,
      name,
    );
  const { asset: model } = JSON.parse(
    inflateSync(Buffer.from(native, "base64").subarray(6)),
  );
  const proxy = dropProxy(items.get(name), {
    model,
    rig,
    joints: joints ?? [],
  });
  return (
    proxy && gripTarget(reviewed ? surfaceModel(model) : model, proxy, edits)
  );
}

test("a grip uses the edited dimensions, mass and collision friction", () => {
  const tool = target("rubber_mallet_280mm");
  assert.ok(Math.abs(tool.span - 0.0251797458) < 1e-9);
  const t = target("rubber_mallet_280mm", {
    scale: 2,
    friction: { proxy: 0 },
    surfaces: {},
  });
  assert.equal(t.span, 2 * tool.span);
  assert.equal(t.mass, tool.mass * 8);
  assert.equal(t.friction, 0);
  const { frames, capacity } = simulateGrip(tool, settings);
  assert.ok(Math.abs(capacity - 20 * Math.sqrt(0.89 * 0.8)) < 1e-8);
  assert.equal(frames[280].state, "holding");
  assert.ok(Math.abs(frames[280].height - 0.08) < 1e-10);
  assert.equal(frames[281].state, "released");
  assert.equal(frames.at(-1).height, 0);
  const weak = simulateGrip(t, settings);
  assert.equal(weak.frames[280].state, "lost");
  assert.ok(weak.frames.every((f) => f.height === 0));
  assert.equal(target("olive_oil"), undefined);
  assert.throws(() => simulateGrip(tool, { ...settings, force: NaN }));
});

test("the pads meet both sites in the viewer and open on release", () => {
  const pads = gripPads();
  try {
    for (const name of [
      "rubber_mallet_280mm",
      "picardie_675",
      "aftercare_tube_44mm",
    ]) {
      const t = target(name);
      const { frames } = simulateGrip(t, settings);
      for (const i of [50, 120, 280]) {
        const f = frames[i];
        pads.place(t, f);
        const ends = [t.left, t.right];
        for (const [idx, node] of pads.group.children.entries()) {
          const actual = node.getWorldPosition(vector([0, 0, 0]));
          const expected = vector(ends[idx]);
          expected.y += f.height;
          assert.ok(actual.distanceTo(expected) < 1e-8, name);
        }
      }
      pads.place(t, frames.at(-1));
      assert.equal(pads.group.children[1].position.x, settings.opening / 2);
      pads.place(
        t,
        simulateGrip(t, { ...settings, opening: t.span / 2 }).frames[0],
      );
      assert.equal(pads.group.visible, false);
    }
  } finally {
    pads.dispose();
  }
});

test("restored products only enter guided lift with a level pair, and every release lands", () => {
  const counts = {
    unsupported: 0,
    blocked: 0,
    holding: 0,
    lost: 0,
    slipping: 0,
  };
  for (const name of Object.keys(products)) {
    const t = target(name);
    if (!t) {
      counts.unsupported++;
      continue;
    }
    const { frames, fits } = simulateGrip(t, settings);
    counts[frames[280].state]++;
    if (!fits) {
      assert.ok(simulateGrip(t, { ...settings, opening: t.span + 0.01 }).fits);
    }
    assert.equal(frames.at(-1).height, 0, name);
    assert.equal(frames.at(-1).velocity, 0, name);
  }
  assert.deepEqual(counts, {
    unsupported: 16,
    blocked: 1097,
    holding: 700,
    lost: 15,
    slipping: 1,
  });
});

test("the same static grip slips under greater lift acceleration", () => {
  const blender = target("pbr_dash_chef_series_hand_blender");
  const end = (height) =>
    simulateGrip(blender, { ...settings, height }).frames[280];
  assert.equal(end(0.02).state, "holding");
  assert.equal(end(0.08).state, "slipping");
  assert.ok(Math.abs(end(0.08).height - 0.078781) < 1e-6);
  assert.equal(end(0.16).state, "lost");
});

import { surfaceModel, surfaceGGG } from "../src/surfaceGrasps.ts";
import pairs from "../../src/roboassets/data/surface-grasps.json" with { type: "json" };

const digest = (buffer) => createHash("sha256").update(buffer).digest("hex");

test("stock search matches grip spans and masses in Studio's released models", () => {
  const hashes = new Map();
  const report = readFileSync("../docs/reviews/pad-clearance.csv", "utf8")
    .trim()
    .split("\n");
  for (const line of report.slice(1)) {
    const [key, , scope, , status, , opening, , , hash] = line.split(",");
    const specimen = scope === "specimen";
    assert.equal(
      padPath(key, specimen),
      status === "aligned" ? Number(opening) : status,
      key,
    );
    if (specimen) {
      assert.equal(
        digest(readFileSync(`public/produce/${key}.glb`)),
        hash,
        key,
      );
      assert(produce[key].grip_width_mm <= 85);
    } else hashes.set(key, hash);
  }
  for (const [name, item] of items) {
    const fit = item.quality?.fit;
    if (fit?.grip == null) continue;
    assert.equal(hashes.has(name), fit.grip <= 85, name);
    const grip = target(name, undefined, true, hashes.get(name));
    hashes.delete(name);
    assert(grip, name);
    assert(Math.abs(fit.grip - grip.span * 1000) <= 0.000501, name);
    assert(Math.abs(fit.mass - grip.mass * 1000) <= 0.00501, name);
  }
  assert.equal(hashes.size, 0);
});

test("pad openings follow the unscaled model and exact whole-food choice", () => {
  assert.equal(padPath("berry_strainer_165mm"), 8.8);
  assert.equal(padPath("berry_strainer_165mm", false, 0.9), undefined);
  assert.equal(padPath("cherry", true), 85);
  assert.equal(padPath("calabrese", true), "blocked");
  assert.equal(padPath("pbr_camping_mug"), 85);
  assert.equal(padPath("pbr_camping_mug", true), undefined);
  assert.equal(padPath("toString"), undefined);
  assert.match(padNote(8.8, 8.8 / 1000), /clear the mesh/);
  assert.match(padNote(8.8, 0.085), /Checked opening.*8.8 mm/);
  assert.match(padNote(undefined, 0.085), /unverified/);
});

test("mesh contacts support guided lifts and editable GGG without modifying stock", () => {
  assert.equal(Object.keys(pairs).length, 1845);
  for (const [name, [part, left, right]] of Object.entries(pairs)) {
    const { native } = JSON.parse(
      readFileSync(`public/catalog/${catalog.version}/${name}.json`),
    );
    const data = Buffer.from(native, "base64");
    const { asset: model } = JSON.parse(inflateSync(data.subarray(6)));
    const fixed = surfaceModel(model);
    assert.notEqual(fixed, model, name);
    const proxy = dropProxy(items.get(name), { model: fixed, joints: [] });
    assert.equal(proxy?.name, part, name);
    const trial = gripTarget(fixed, proxy);
    assert.ok(trial?.span > 0, name);
    assert.deepEqual(
      fixed.sites.slice(-2).map((s) => s.offset),
      [left, right],
    );
    const text = JSON.parse(new TextDecoder().decode(surfaceGGG(data)));
    assert.deepEqual(text.inline.asset, JSON.parse(JSON.stringify(fixed)));
    assert.deepEqual(model, JSON.parse(inflateSync(data.subarray(6))).asset);
  }
});

test("the release and the grip test agree on every grocery, including acceleration", () => {
  const counts = { blocked: 0, holding: 0, slipping: 0 };
  for (const info of Object.values(modelInfo)) {
    if (info.state !== "packaged") continue;
    const { native } = JSON.parse(
      readFileSync(`public/catalog/${catalog.version}/${info.model}.json`),
    );
    const raw = JSON.parse(
      inflateSync(Buffer.from(native, "base64").subarray(6)),
    );
    const model = surfaceModel(raw.asset);
    const proxy = dropProxy(items.get(info.model), { model, joints: [] });
    const grip = gripTarget(model, proxy);
    assert.ok(Math.abs(grip.span * 1000 - info.grip_width_mm) < 0.00051);
    const { frames, liftForce } = simulateGrip(grip, settings);
    const state = frames[280].state;
    counts[state]++;
    if (state === "blocked") assert.equal(liftForce, Infinity);
    else if (state === "slipping") {
      const force = Math.ceil(liftForce);
      assert.equal(force, 11);
      const retry = simulateGrip(grip, { ...settings, force });
      assert.equal(retry.frames[280].state, "holding");
      assert.equal(retry.frames.at(-1).state, "released");
    } else assert.ok(liftForce <= settings.force);
  }
  assert.deepEqual(counts, { blocked: 32, holding: 164, slipping: 4 });
});
