import { test } from "node:test";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import assert from "node:assert/strict";
import { decodeAsset } from "../src/assets.ts";
import { mechanism } from "../src/fixture.ts";

const catalog = JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz")));
function load(item) {
  return decodeAsset(
    JSON.parse(
      readFileSync(`public/catalog/${catalog.version}/${item.name}.json`),
    ),
    item,
  );
}

// RoboPhysics 75cfa42. Start from rest with dt=0.002, drive the first
// fixture for 125 steps and then apply zero effort for another 50.
// Use L2 for the gripper, roller and Morse key, L0 otherwise.
test("single joint positions match native pulse and release", () => {
  for (const [name, force, loaded, released] of [
    ["refrigerator", 1, 0.01938285207403055, 0.032943899640800064],
    ["laptop", 1, 0.30937507305547934, 0.24255324576867515],
    ["writing_desk", 5, 0.03424704007385889, 0.049773972132808354],
    ["parallel_gripper", 1, 0.03161272489312724, 0.03679508140724322],
    ["kestrel_twin_paddle_key", 0.03, 0.028850155828472376, 0],
    ["pipit_cherry_pitter", 14, 0.047, 0],
    ["finch_wire_egg_slicer", 0.04, 0.4790066244400087, 0.48883754496473497],
    [
      "arden_countertop_pasta_roller",
      0.32,
      1.6632064839774547,
      1.6939524201686431,
    ],
    ["sora_swivel_salt_cellar", 0.1, 1.3045797698783026, 1.4403258967123822],
    ["morse_key", 2, 0.002437783244899311, 0],
  ]) {
    const item = catalog.items.find((i) => i.name === name);
    const asset = load(item);
    const m = mechanism(asset, item.behavior, asset.model.joints[0]);
    let state = { q: 0, v: 0 };
    for (let i = 0; i < 125; i++) state = m.step(state.q, state.v, force);
    assert.ok(Math.abs(state.q - loaded) < 1e-9, name);
    for (let i = 0; i < 50; i++) state = m.step(state.q, state.v, 0);
    assert.ok(Math.abs(state.q - released) < 1e-9, name);
  }
});

test("every non-rig joint responds to its suggested effort and stays within its stops", () => {
  let count = 0;
  let presets = 0;
  let livingJoints = 0;
  let habitatJoints = 0;
  let craftJoints = 0;
  let operateJoints = 0;
  let cabinetJoints = 0;
  for (const item of catalog.items) {
    if (item.motion !== "articulated") continue;
    const asset = load(item);
    if (asset.rig) continue;
    if (item.name === "espresso_machine")
      assert(asset.model.joints.some((j) => j.name === "water_tank"));
    presets++;
    if (item.quality.definition === "collection/operate.py")
      operateJoints += asset.model.joints.length;
    if (item.quality.definition === "collection/craft_cases.py")
      craftJoints += asset.model.joints.length;
    if (item.quality.definition === "collection/habitat_cases.py")
      habitatJoints += asset.model.joints.length;
    if (item.quality.definition === "collection/living_cases.py")
      livingJoints += asset.model.joints.length;
    if (item.supplement === "consoles100" || item.supplement === "towers100")
      cabinetJoints += asset.model.joints.length;
    for (const joint of asset.model.joints) {
      count++;
      const m = mechanism(asset, item.behavior, joint);
      const key = item.name + "." + joint.name;
      assert.ok(m.inertia > 0, key);
      let state = { q: 0, v: 0 };
      for (let i = 0; i < 1000; i++) {
        state = m.step(state.q, state.v, i < 125 ? m.suggested : 0);
        if (i === 124) assert.ok(state.q > 0, key);
        assert.ok(
          state.q >= 0 && state.q <= joint.travel && Number.isFinite(state.v),
          key,
        );
      }
    }
  }
  assert.equal(cabinetJoints, 1020);
  assert.equal(livingJoints, 1430);
  assert.equal(habitatJoints, 1440);
  assert.equal(craftJoints, 2460);
  assert.equal(operateJoints, 6800);
  assert.equal(presets, 5904);
  assert.equal(count, 18567);
});
