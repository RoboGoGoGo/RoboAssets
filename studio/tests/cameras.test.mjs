import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import * as T from "three";
import {
  observe,
  defaults,
  frustumGuide,
  parseSettings,
  neutral,
} from "../src/observation.ts";
import { sensorFrame, imagePixels } from "../src/sensorFrame.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { readKitchen, decodeKitchen, arrangePlan } from "../src/kitchen.ts";
import { decodeTrials, workcell } from "../src/kitchenTasks.ts";
import { releaseObject } from "../src/lighting.ts";

test("Pinhole visibility, occlusion, metric depth and lens collisions", () => {
  const root = new T.Group();
  const part = (name, width, z) => {
    const o = new T.Mesh(
      new T.BoxGeometry(width, width, 0.1),
      new T.MeshStandardMaterial(),
    );
    o.name = name;
    o.position.z = z;
    root.add(o);
    return o;
  };
  part("target", 0.4, -2);
  const blocker = part("blocker", 0.4, -1);
  const observer = observe(root, "target");
  const capture = (options = {}) => {
    const snapshot = observer.snapshot("target");
    snapshot.lenses.Station = {
      eye: new T.Vector3(),
      aim: new T.Vector3(0, 0, -1),
      up: new T.Vector3(0, 1, 0),
      fov: 90,
    };
    return sensorFrame(snapshot, {
      ...defaults,
      camera: "Station",
      ...options,
    });
  };
  const hidden = capture(),
    k = 320 * 100 + 160;
  assert.equal(hidden.metrics.occlusion, 1);
  assert.equal(hidden.metrics.pixels, 0);
  assert.equal(hidden.names[hidden.instance[k]], "blocker");
  assert(Math.abs(hidden.depth[k] - 0.95) < 1e-5);
  blocker.visible = false;
  const clear = capture();
  assert.equal(clear.metrics.pixels, 400);
  assert.equal(clear.metrics.occlusion, 0);
  assert(Math.abs(clear.depth[k] - 1.95) < 1e-5);
  assert.notDeepEqual(
    imagePixels(clear, "Depth"),
    imagePixels(clear, "Segmentation"),
  );
  const randomized = capture({ seed: 9 });
  assert.deepEqual(capture({ seed: 9 }).color, randomized.color);
  assert.notDeepEqual(randomized.calibration, clear.calibration);
  assert.deepEqual(capture().color, clear.color);
  const remove = frustumGuide(root, clear.camera);
  assert.equal(root.children.length, 3);
  remove();
  assert.equal(root.children.length, 2);
  blocker.position.z = 0;
  blocker.visible = true;
  assert.deepEqual(capture().metrics.collisions, ["blocker"]);
  blocker.position.z = -0.06;
  assert.deepEqual(capture().metrics.collisions, ["blocker"]);
  releaseObject(root);
});

test("Reject stale targets and invalid calibration edits", () => {
  const s = {
    ...defaults,
    camera: "Station",
    target: "milk",
    adjust: { Station: neutral },
  };
  const read = (v) => parseSettings(v, ["Station"], ["milk"]);
  assert.deepEqual(read(JSON.parse(JSON.stringify(s))), s);
  for (const edit of [
    { width: 60000 },
    { seed: -2 },
    { target: "other" },
    { adjust: { Station: { ...neutral, pitch: 120 } } },
  ])
    assert.throws(() => read({ ...s, ...edit }));
});
const withLoader = async (fn) => {
  const prev = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    await fn();
  } finally {
    globalThis.self = prev;
    globalThis.createImageBitmap = bitmap;
  }
};
test("Townhouse camera mounts follow the gripper, reopen storage and reset", () =>
  withLoader(async () => {
    const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
    const recipe = readKitchen(
      lib,
      new URLSearchParams(
        "seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&fronts=white_oak&uppers=white_oak&counter=quartz&floor=limestone&tile=mist&hardware=black&appliances=graphite&page=8",
      ),
    );
    const plan = lib.plans.find(
      (p) => p.template === recipe.template && p.size === recipe.size,
    );
    const room = await buildRoom(
      lib,
      arrangePlan(plan, recipe),
      recipe.finishes,
    );
    const rig = observe(room.root);
    const capture = (camera, target) =>
      sensorFrame(rig.snapshot(target), { ...defaults, camera });
    const initial = capture("Wrist", "cortado_mug");
    const before = capture("Station", "whole_milk");
    room.pose("refrigerator_panel_ready / door", 1);
    const after = capture("Station", "whole_milk");
    assert.equal(before.metrics.pixels, 0);
    assert(after.metrics.pixels > 50);
    assert.deepEqual(before.calibration, after.calibration);
    room.pose("refrigerator_panel_ready / door", 0);
    room.reach("Grasp");
    const grasp = capture("Wrist", "cortado_mug");
    assert(grasp.metrics.pixels > 1000 && grasp.metrics.gripper > 100);
    assert.notDeepEqual(grasp.calibration, initial.calibration);
    assert.equal(grasp.metrics.collisions.length, 0);
    room.reach("Parked");
    assert.deepEqual(capture("Wrist", "cortado_mug").depth, initial.depth);
    releaseObject(room.root);
  }));
test("Recorded transport keeps fixed cameras stationary while gripper moves", () =>
  withLoader(async () => {
    const bundle = decodeTrials(readFileSync("public/kitchen-tasks.zip"));
    const trial = bundle.trials.milk;
    const cell = await workcell(bundle, trial);
    const rig = observe(cell.group, trial.item, true);
    const start = rig.snapshot(trial.item);
    cell.pose(trial.frames.findIndex((f) => f[0] === "Transfer"));
    const moved = rig.snapshot(trial.item);
    assert.deepEqual(start.lenses.Station, moved.lenses.Station);
    assert.notDeepEqual(start.lenses.Gripper, moved.lenses.Gripper);
    const frame = sensorFrame(moved, { ...defaults, camera: "Gripper" });
    assert(frame.metrics.pixels > 0 && frame.metrics.gripper > 0);
    releaseObject(cell.group);
  }));

test("Fixed kitchens carry both cameras through authored poses in the scaled viewer", () =>
  withLoader(async () => {
    const { gunzipSync } = await import("node:zlib");
    const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
    const { createAssembly } = await import("../src/assembly.ts");
    const { decodeAsset } = await import("../src/assets.ts");
    const catalog = JSON.parse(
      gunzipSync(readFileSync("public/catalog/index.gz")),
    );
    for (const name of ["home_kitchen", "galley_kitchen", "corner_kitchen"]) {
      const packet = JSON.parse(
        readFileSync(`public/catalog/${catalog.version}/${name}.json`),
      );
      const asset = decodeAsset(
        packet,
        catalog.items.find((i) => i.name === name),
      );
      const { scene } = await new GLTFLoader().parseAsync(
        asset.glb.slice().buffer,
        "",
      );
      const assembly = createAssembly(asset, scene);
      const rig = observe(scene);
      const start = rig.snapshot("cortado_mug");
      assembly.apply({
        fractions: {},
        explode: 0,
        mode: "solid",
        selected: "",
        isolate: false,
        roomView: "Grasp pose",
      });
      const grasp = rig.snapshot("cortado_mug");
      assert.deepEqual(grasp.lenses.Station, start.lenses.Station);
      for (const camera of ["Wrist", "Head"]) {
        assert.notDeepEqual(grasp.lenses[camera], start.lenses[camera]);
        const { metrics } = sensorFrame(grasp, { ...defaults, camera });
        assert(metrics.pixels > 50 && metrics.gripper > 0);
        assert.deepEqual(metrics.collisions, []);
      }
      assembly.dispose();
    }
  }));
