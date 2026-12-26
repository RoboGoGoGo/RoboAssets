import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { createCatalog } from "../src/catalog.ts";
import {
  initial,
  press,
  advance,
  readout,
  bindDevice,
  pose,
  operation,
} from "../../browser/devices.ts";

const manifest = JSON.parse(
  gunzipSync(readFileSync("public/catalog/index.gz")),
);
const catalog = createCatalog(manifest);
function device(id) {
  const item = catalog.byName.get(id);
  const packet = JSON.parse(
    readFileSync("public/catalog/" + manifest.version + "/" + id + ".json"),
  );
  const native = JSON.parse(
    inflateSync(Buffer.from(packet.native, "base64").subarray(6)),
  ).asset;
  return bindDevice(item, native);
}
function perform(d, actions, q = {}) {
  return actions.reduce((s, k) => press(d, s, k, q), initial());
}
test("active filter and every operating profile have executable controls", () => {
  const models = manifest.items.filter((m) => m.quality && operation(m));
  const cards = catalog.search({ feature: "operate" }, new Set()).result;
  assert.equal(models.length, 301);
  assert.equal(cards.length, 141);
  assert(cards.every((m) => operation(m)));
  for (const item of models) {
    const d = device(item.name);
    assert(d.actions.length > 0);
    for (const k of Object.values(d.bindings)) assert(d.actions.includes(k));
    const q = { valve: 1 };
    if (!d.actions.includes(d.start)) continue;
    const keys =
      d.kind === "timer" ? ["+1 s"] : d.kind === "microwave" ? ["2"] : [];
    const ready = perform(d, keys);
    const started = press(d, ready, d.start, q);
    assert(started.running, d.id);
    for (const name of d.guarded) {
      const open = { ...q, [name]: 1 };
      assert(!press(d, ready, d.start, open).running, d.id);
      assert(!advance(d, started, 0.1, open).running, d.id);
    }
    const working = advance(d, started, 0.25, q);
    assert.notEqual(readout(d, working, q), "OFF", d.id);
    assert(!press(d, working, "Stop", q).running, d.id);
    if (d.duration) assert(!advance(d, working, 100, q).running, d.id);
    for (const v of Object.values(pose(d, working, q)))
      assert(v >= 0 && v <= 1);
  }
});
test("physical keys, legends, keyboard shift and calculator operations", () => {
  const keyboard = device("keyboard");
  assert.equal(perform(keyboard, ["A", "Space", "⇧", "B"]).text, "a B");
  assert.equal(
    device("pbr_satechi_slim_wireless_keypad").bindings.sculpt_14,
    "7",
  );
  assert.equal(
    device("pbr_satechi_bluetooth_extended_keypad").bindings.sculpt_6,
    "F13",
  );
  assert.equal(
    device("pbr_keychron_b0_max_ultra_slim_wireless_number_pad_with").bindings
      .turn_9,
    "knob",
  );
  assert.equal(device("cash_keypad_72mm").bindings.key_0_0, "7");
  const calculator = device("calculator");
  assert.equal(calculator.bindings.key_0_0, "Clear");
  assert.equal(perform(calculator, ["7", "*", "8", "="]).text, "56");
  assert.equal(perform(calculator, ["9", "√"]).text, "3");
  assert.equal(perform(calculator, ["9", "/", "0", "="]).text, "Error");
  assert.throws(() => perform(calculator, ["missing"]));
});
test("timing, automatic cutoffs, cooling and switching", () => {
  const micro = device("microwave");
  assert(!perform(micro, ["Start"]).running);
  const heat = perform(micro, ["1", "0", "Start"]);
  assert.equal(readout(micro, advance(micro, heat, 3, {}), {}), "00:07");
  assert(!advance(micro, heat, 10, {}).running);
  assert.throws(() => advance(micro, heat, -1, {}));
  const kettle = device("electric_kettle");
  assert(advance(kettle, perform(kettle, ["Boil"]), 3, {}).value > 0);
  const fridge = device("refrigerator");
  const cold = advance(fridge, perform(fridge, ["Cool"]), 10, {});
  assert(cold.value < 0);
  assert(advance(fridge, cold, 1, { door: 1 }).value > cold.value);
  const blender = device("bench_blender");
  const spin = advance(blender, perform(blender, ["Blend"]), 0.2, {});
  assert(pose(blender, spin, {}).shaft > 0);
  assert.equal(
    pose(blender, advance(blender, spin, 0.1, { lid: 0.5 }), {}).control,
    0,
  );
  const gas = device("gas_hob");
  assert(!perform(gas, ["Heat"]).running);
  assert(perform(gas, ["Heat"], { valve: 0.5 }).running);
});
test("dispense, stop, resume, empty, tare and reset", () => {
  const d = device("espresso_machine");
  const part = advance(d, perform(d, ["Pull shot"]), 3, {});
  const pause = press(d, part, "Stop", {});
  assert.equal(advance(d, pause, 4, {}).value, 12);
  const finish = advance(d, press(d, pause, "Pull shot", {}), 10, {});
  assert.equal(finish.value, 40);
  assert(!finish.running);
  assert.equal(press(d, finish, "Empty cup", {}).value, 0);
  const scale = device("espresso_scale");
  assert.equal(
    readout(scale, perform(scale, ["Add 100 g", "Tare", "Add 100 g"]), {}),
    "100 g",
  );
  assert.equal(readout(scale, initial(), {}), "0 g");
});
