import { instrumentFor } from "../../browser/instruments/index.ts";
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { category, createCatalog, itemTitle, shapes } from "../src/catalog.ts";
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
  assert.equal(
    models.filter((m) => m.quality.status === "active").length,
    1193,
  );
  assert.equal(models.length, 2560);
  assert.equal(cards.length, 829);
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
test("espresso follows the cup, cartridge and remaining dose", () => {
  const d = device("espresso_machine");
  const out = { water_tank: 1 };
  let s = perform(d, ["Pull shot"]);
  s = advance(d, s, 3, {});
  assert.equal(s.coffee.reservoir, 988);
  const pause = advance(d, s, 2, { water_tank: 0.08 });
  assert(!pause.running && pause.value === 12);
  assert.equal(press(d, pause, "Refill tank", {}).coffee.reservoir, 988);
  assert(!press(d, pause, "Pull shot", out).running);
  for (const action of ["Remove cup", "Move cup aside"]) {
    s = press(d, s, action, {});
    assert(!s.running && s.value === 12);
    assert(!press(d, s, "Pull shot", {}).running);
    s = press(d, s, "Place cup", {});
  }
  s = press(d, s, "Empty tank", out);
  assert(!press(d, s, "Pull shot", {}).running);
  s = press(d, s, "Refill tank", out);
  assert.equal(s.coffee.reservoir, 1000);
  s = advance(d, press(d, s, "Pull shot", {}), 25, {});
  assert.equal(s.coffee.reservoir, 972);
  assert.equal(s.value, 40);
  assert(!s.running);
  s = press(d, s, "Empty cup", {});
  for (let i = 0; i < 25; i++) {
    s = advance(d, press(d, s, "Pull shot", {}), 20, {});
    assert.equal(s.value, i === 24 ? 12 : 40);
    assert(!s.running);
    s = press(d, s, "Empty cup", {});
  }
  assert(!s.coffee.reservoir && !press(d, s, "Pull shot", {}).running);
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
test("archive operation is independent of release status and packaging stays sealed", () => {
  const archived = catalog.search(
    { reuse: "archive", feature: "operate" },
    new Set(),
  ).result;
  assert.equal(archived.length, 1315);
  assert(archived.every((m) => m.quality.status !== "active" && operation(m)));
  for (const id of [
    "scan_asus_80211ac_dualband_gigabit_wireless_router_rtac68r",
    "ikea_60638380",
    "ikea_70405361",
    "pbr_satechi_dual_vertical_laptop_stand",
    "pbr_camera_lens",
  ])
    assert.equal(device(id), undefined, id);
  assert.equal(device("startech_hb30a4aib").kind, "network");
  assert.equal(
    device("pbr_satechi_m1_bluetooth_mouse").bindings.sculpt_11,
    "Scroll",
  );
});
test("marked keys run simulated checkout, call, label and scan tasks", () => {
  const checkout = device("card_terminal");
  assert.equal(checkout.bindings.key_3_3, "OK");
  assert.equal(
    readout(checkout, perform(checkout, ["5", "3", "1", "DEL", "OK"]), {}),
    "Paid 0.53",
  );
  const phone = device("desk_phone");
  assert.equal(perform(phone, ["Call"]).running, false);
  assert(perform(phone, ["1", "2", "3", "Call"]).running);
  assert(!perform(phone, ["1", "2", "3", "Call", "End"]).running);
  const printer = device("pbr_label_maker");
  assert.equal(printer.bindings.box_5, "A");
  assert.equal(perform(printer, ["A", "B", "Print"]).receipt, "AB");
  const scanner = device("pbr_barcode_scanner");
  assert.equal(scanner.bindings.box_9, "Scan");
  assert.equal(perform(scanner, ["Scan", "Scan"]).value, 2);
  assert.equal(perform(device("parcel_scanner"), ["7", "Scan"]).receipt, "7");
  const keyboard = device("pbr_mechanical_keyboard");
  assert.equal(keyboard.bindings.box_6, "Space");
  assert.equal(perform(keyboard, ["A", "Space", "⇧", "C"]).text, "a C");
});
test("battery, link, queue and recorder tasks retain progress and stop", () => {
  const cells = device("camera_cell_charger_120mm");
  assert.equal(cells.bindings.body_6, "Connect");
  assert.deepEqual(cells.emitters, ["body_8", "body_9"]);
  const charger = device("pbr_satechi_qi2_trio_wireless_charging_pad");
  assert.equal(charger.bindings.sculpt_5, "Connect");
  const half = advance(charger, perform(charger, ["Connect"]), 25, {});
  const paused = press(charger, half, "Stop", {});
  assert.equal(advance(charger, paused, 5, {}).value, 50);
  const full = advance(charger, press(charger, paused, "Connect", {}), 33, {});
  assert(!full.running);
  assert.equal(full.value, 100);
  assert.equal(press(charger, full, "New battery", {}).value, 0);
  const hub = device("desktop_usb_hub_110mm");
  assert.equal(
    perform(hub, ["Connect", "Send packet", "Disconnect cable", "Send packet"])
      .value,
    1,
  );
  const printer = device("pbr_laser_printer");
  const done = advance(printer, perform(printer, ["Add page", "Print"]), 4, {});
  assert.equal(done.value, 2);
  assert(!done.running);
  const mic = device("pbr_desk_microphone");
  assert.equal(
    readout(
      mic,
      press(mic, advance(mic, perform(mic, ["Record"]), 3, {}), "Stop", {}),
      {},
    ),
    "3 s",
  );
});
test("working light, fan, meter, projector, audio and game controls", () => {
  const light = device("pbr_fado_globe");
  assert.equal(light.emitter, "oval_2");
  assert.equal(readout(light, perform(light, ["Power on", "Dim"]), {}), "50%");
  assert.equal(device("bench_floodlight_135mm").emitters.length, 6);
  const fan = device("tripod_propeller_fan");
  assert.deepEqual(fan.rotor.blades, ["plate_3", "plate_4", "plate_5"]);
  assert.equal(
    advance(fan, perform(fan, ["Run fan", "Faster"]), 1, {}).turns,
    0.72,
  );
  assert.equal(
    device("standard_beam_projector").bindings.cylinder_15,
    "Power on",
  );
  const probe = device("digital_meter");
  assert.equal(
    perform(probe, ["Measure", "Sample", "HOLD", "Sample"]).value,
    1,
  );
  const audio = device("plinth_subwoofer");
  assert.equal(
    readout(
      audio,
      perform(audio, ["Power on", "Volume +", "Mute", "Mute"]),
      {},
    ),
    "Volume · 55%",
  );
  const pad = device("pbr_game_controller");
  assert.equal(perform(pad, [pad.bindings.box_22]).text, "B");
});
test("only the smart bulb kit exposes color controls", () => {
  const kit = device("ikea_s29654971");
  assert.equal(
    readout(kit, perform(kit, ["Power on", "Blue"]), {}),
    "Blue · 75%",
  );
  assert(!device("pbr_fado_globe").actions.includes("Blue"));
});
test("every electronics preset has a review and each bank resolves on the published geometry", () => {
  const { designs, issues } = JSON.parse(
    readFileSync("data/electronics-review.json"),
  );
  const checked = catalog.designs.filter((i) => category(i) === "electronics");
  assert.deepEqual(
    new Set(checked.map((i) => i.name)),
    new Set(Object.keys(designs)),
  );
  for (const item of checked) {
    assert(issues[designs[item.name]], item.name);
    if (designs[item.name] === "package") assert(!operation(item), item.name);
    if (
      [
        "portable_receivers",
        "lab_instruments",
        "instrument_amplifiers",
        "portable_stereos",
        "field_meters",
        "bench_instruments",
        "studio_audio",
        "audio_processors",
        "projection_units",
        "air_circulators",
        "studio_keyboards",
      ].includes(item.family)
    ) {
      const d = device(item.name);
      assert(Object.keys(d.bindings).length, item.name);
      if (item.family === "portable_receivers") assert(d.display, item.name);
    }
  }
});
test("shortlist preserves the active and archived scopes", () => {
  const feature = "electronics_review";
  const active = catalog.search({ feature }, new Set()).result;
  const held = catalog.search({ feature, reuse: "archive" }, new Set()).result;
  assert.equal(active.length, 193);
  assert.equal(held.length, 2);
  assert.equal(held.filter((i) => i.quality.status === "grasp").length, 2);
  assert.equal(held.filter((i) => i.quality.status === "review").length, 0);
  assert(
    [...active, ...held].every(
      (i) => category(i) === "electronics" && operation(i),
    ),
  );
});
test("shape review is specific to a named device and retains physical findings", () => {
  const items = catalog.search(
    { feature: "distinct_electronics" },
    new Set(),
  ).result;
  assert.equal(items.length, 46);
  assert.equal(new Set(items.map(itemTitle)).size, items.length);
  assert.equal(
    new Set(items.map((m) => shapes[m.name].distinction)).size,
    items.length,
  );
  for (const m of items) {
    assert(operation(m));
    assert.equal(m.quality.review, "grasp");
    assert.equal(category(m), "electronics");
  }
  assert.equal(
    catalog.search({ q: "side-dial CRT" }, new Set()).result[0].name,
    "prop_television_01",
  );
  for (const id of [
    "pbr_satechi_c1_usb_c_wired_mouse",
    "scan_razer_taipan_white_ambidextrous_gaming_mouse",
    "scan_razer_blackwidow_stealth_2014_keyboard",
  ]) {
    assert.equal(catalog.byName.get(id).quality.status, "active");
    assert.equal(catalog.byName.get(id).quality.review, "grasp");
  }
});
test("Kestrel paddle timing, independent travel, signal history and stop", () => {
  const d = device("kestrel_twin_paddle_key");
  assert.equal(d.emitter, "signal");
  let s = perform(d, [d.bindings.dot_pad]);
  assert.deepEqual(pose(d, s, {}), { dot: 1, dash: 0 });
  s = advance(d, s, 0.3, {});
  assert(!s.running);
  s = press(d, s, d.bindings.dash_pad, {});
  assert.deepEqual(pose(d, s, {}), { dot: 0, dash: 1 });
  assert(advance(d, s, 0.89, {}).running);
  assert(!advance(d, s, 0.9, {}).running);
  assert.equal(readout(d, s, {}), ".-");
  assert.deepEqual(pose(d, press(d, s, "Stop", {}), {}), { dot: 0, dash: 0 });
  assert.deepEqual(press(d, s, "Clear", {}), initial());
});
test("Oriole power and dimming preserve the aim and red filter", () => {
  const d = device("oriole_darkroom_safelight");
  assert.equal(d.emitter, "diffuser");
  const s = perform(d, [d.bindings.switch, "Dim"]);
  assert.equal(s.tone, "Safelight");
  assert.equal(s.brightness, 50);
  assert.deepEqual(pose(d, s, { tilt: 0.7 }), { tilt: 0.7, control: 1 });
  assert.deepEqual(pose(d, press(d, s, "Stop", {}), { tilt: 0.7 }), {
    tilt: 0.7,
    control: 0,
  });
});
test("Tandem exchanges turns, pauses both clocks and flags exactly once", () => {
  const d = device("tandem_chess_clock");
  assert.equal(d.display, "display");
  let s = perform(d, [d.bindings.left_pad]);
  assert.deepEqual(pose(d, s, {}), { left: 1, right: 0, pause: 0 });
  s = advance(d, s, 12, {});
  assert.equal(readout(d, s, {}), "05:00 ▶ 04:48");
  s = advance(d, press(d, s, d.bindings.right_pad, {}), 7, {});
  assert.equal(readout(d, s, {}), "04:53 ◀ 04:48");
  s = press(d, s, d.bindings.pause, {});
  assert.deepEqual(pose(d, s, {}), { left: 0, right: 0, pause: 1 });
  assert.deepEqual(advance(d, s, 100, {}), s);
  s = advance(d, press(d, s, d.bindings.pause, {}), 293, {});
  assert(!s.running);
  assert.equal(s.message, "Left time expired");
  assert.deepEqual(press(d, s, "Left paddle", {}), s);
  assert.deepEqual(press(d, s, "Reset clock", {}), initial());
});
test("Ferry advances only after a ticket has actually been pulled", () => {
  const d = device("ferry_queue_dispenser");
  const pull = d.bindings.stub,
    take = d.bindings.paper;
  assert.equal(readout(d, perform(d, [take]), {}), "A 001");
  assert.equal(
    readout(d, perform(d, [pull, "Return ticket", take]), {}),
    "A 001",
  );
  let s = perform(d, [pull]);
  assert.equal(pose(d, s, {}).ticket, 1);
  s = press(d, s, take, {});
  assert.equal(s.receipt, "A 001");
  assert.equal(readout(d, s, {}), "A 002");
  assert.equal(pose(d, s, {}).ticket, 0);
  assert.deepEqual(press(d, s, "Clear", {}), initial());
});

test("Rill steps and spins in either direction without jumping on stop or rate change", () => {
  const d = device("rill_photo_turntable");
  assert.equal(d.bindings.rate_key, "Cycle speed");
  let s = perform(d, ["Reverse", "Step 15°"]);
  assert.equal(readout(d, s, {}), "345° CW 3 RPM");
  assert.equal(pose(d, s, {}, "index_key").index, 1);
  assert.equal(pose(d, s, {}).index, 0);
  s = press(d, s, "Run", {});
  s = advance(d, s, 5, {});
  assert.equal(readout(d, s, {}), "255° CW 3 RPM");
  s = press(d, s, "Cycle speed", {});
  s = press(d, s, "Reverse", {});
  assert.equal(readout(d, s, {}), "255° CCW 6 RPM");
  s = advance(d, s, 5, {});
  assert.equal(readout(d, s, {}), "075° CCW 6 RPM");
  s = press(d, s, "Stop", {});
  assert.equal(advance(d, s, 200, {}), s);
  assert(Math.abs(pose(d, s, {}).platter - 75 / 360) < 1e-12);
  s = perform(d, ["Cycle speed", "Cycle speed", "Run"], { platter: 0.5 });
  assert.equal(readout(d, advance(d, s, 5, {}), {}), "180° CCW 12 RPM");
  s = press(d, s, "Step 15°", {});
  assert(!s.running);
  assert.equal(readout(d, s, {}), "195° CCW 12 RPM");
});

test("Meridian sample stops, test stroke and pointer share the measured value", () => {
  const d = device("meridian_cell_tester");
  for (const [i, k, v] of [
    [0, "Low cell", 0.85],
    [1, "NiMH", 1.2],
    [2, "AA", 1.5],
  ]) {
    const s = perform(d, [k, "Test"]);
    assert.equal(pose(d, s, {}).test, 1);
    assert.equal(pose(d, s, {}).sample, i / 2);
    const peak = advance(d, s, 0.3, {});
    assert.equal(readout(d, peak, {}), k + " · " + v.toFixed(2) + " V");
    assert.equal(pose(d, peak, {}).needle, v / 1.5);
    for (const released of [
      advance(d, peak, 1.7, {}),
      press(d, peak, "Stop", {}),
      press(d, peak, "Next cell", {}),
    ]) {
      assert(!released.running);
      assert.equal(pose(d, released, {}).test, 0);
      assert.equal(pose(d, released, {}).needle, 0);
    }
  }
});

test("Rook keeps the rollers synchronized through warmup, reversal and a partial feed", () => {
  const d = device("rook_badge_laminator");
  const s = perform(d, ["Feed"]);
  const heat = advance(d, s, 1, {});
  assert.equal(readout(d, heat, {}), "Heat 50%");
  assert.equal(pose(d, heat, {}).feed, 0);
  const halfway = advance(d, heat, 4, {});
  assert.equal(readout(d, halfway, {}), "Feed 45 mm");
  const paused = press(d, halfway, "Stop", {});
  const f = pose(d, advance(d, paused, 3, {}), {});
  assert.equal(f.feed, 0.5);
  assert.equal(f.upper, f.feed);
  assert.equal(f.lower, f.feed);
  const reverse = press(d, paused, "Reverse", {});
  assert.equal(pose(d, reverse, {}, "reverse_cap").reverse, 1);
  assert.equal(readout(d, advance(d, reverse, 1, {}), {}), "Reverse 30 mm");
  assert.equal(readout(d, advance(d, reverse, 4, {}), {}), "Ready");
  const end = advance(d, s, 8, {});
  assert(!end.running);
  assert.equal(readout(d, end, {}), "At output");
  assert.equal(pose(d, end, {}).feed, 1);
  assert(!press(d, end, "Feed", {}).running);
});

test("Porter keeps the catch engaged until the correct sequence and refuses to lock an open door", () => {
  const d = device("porter_key_cabinet");
  let s = perform(d, ["3", "4", "1", "Open / close"]);
  assert.equal(readout(d, s, {}), "LOCKED");
  assert.equal(pose(d, s, { release: 1, door: 1 }).door, 0);
  for (const k of ["1", "Erase", "3", "1", "4"]) s = press(d, s, k, {});
  assert.equal(readout(d, s, {}), "READY");
  assert.equal(pose(d, s, {}).release, 1);
  s = press(d, s, "Open / close", {});
  s = press(d, s, "Lock", {});
  assert.equal(pose(d, s, {}).door, 1);
  assert.equal(readout(d, s, {}), "OPEN");
  s = press(d, press(d, s, "Open / close", {}), "Lock", {});
  assert.equal(readout(d, s, {}), "LOCKED");
  assert.equal(pose(d, s, {}).release, 0);
});
test("Gull holds a tared reading while the hook moves", () => {
  const d = device("gull_hanging_scale");
  let s = perform(d, ["Power", "Tare"], { hook: 0.2 });
  assert.equal(readout(d, s, { hook: 0.5 }), "1.50 kg");
  s = press(d, s, "Hold", { hook: 0.5 });
  assert.equal(readout(d, s, { hook: 1 }), "H 1.50 kg");
  assert.equal(pose(d, s, { hook: 1 }).hook, 1);
  s = press(d, s, "Units", {});
  assert.equal(readout(d, s, {}), "H 1500 g");
  s = press(d, s, "Hold", { hook: 0 });
  assert.equal(readout(d, s, { hook: 0 }), "-1000 g");
  assert.equal(readout(d, press(d, s, "Power", {}), {}), "OFF");
});
test("Relay blocks the other side during motion and while paused", () => {
  const d = device("relay_parcel_hatch");
  let s = perform(d, ["Raise front", "Raise rear"]);
  s = advance(d, s, 0, {}); // Studio checks interlocks before the first tick.
  assert(s.running);
  s = advance(d, s, 0.5, {});
  assert.equal(pose(d, s, {}).front, 0.25);
  assert.equal(pose(d, s, {}).rear, 0);
  s = press(d, s, "Stop", {});
  s = press(d, s, "Raise rear", {});
  assert(!s.running);
  assert.equal(advance(d, s, 3, {}), s);
  s = advance(d, press(d, s, "Lower front", {}), 2, {});
  assert.equal(readout(d, s, {}), "SHUT");
  s = advance(d, press(d, s, "Raise rear", {}), 2, {});
  assert.equal(readout(d, s, {}), "R OPEN");
  assert.equal(pose(d, s, { front: 1 }).front, 0);
  assert.equal(pose(d, s, {}).rear, 1);
});

test("Strait sync copies port once and the two levers stay independent", () => {
  const d = device("strait_twin_throttle");
  let s = perform(d, ["Port +10%", "Port +10%", "Sync", "Starboard +10%"]);
  assert.equal(readout(d, s, {}), "20 | 30");
  for (let i = 0; i < 12; i++) s = press(d, s, "Port +10%", {});
  assert.deepEqual(pose(d, s, {}, "idle_cap"), {
    port: 1,
    starboard: 0.3,
    match: 0,
    idle: 1,
  });
  assert.equal(readout(d, press(d, s, "Idle", {}), {}), "0 | 0");
});

test("Bower identifies only centered targets within the focus band", () => {
  const d = device("bower_inspection_scope");
  let s = perform(d, ["Power"]);
  assert.equal(readout(d, s, {}), "LOWER");
  assert.equal(readout(d, s, { focus: 1 }), "RAISE");
  for (const [scan, name] of [
    [0, "BARS"],
    [0.25, "ALIGN"],
    [0.5, "DOTS"],
    [1, "CROSS"],
  ]) {
    const q = { scan, focus: 0.75 };
    assert.equal(readout(d, s, q), name);
    const held = press(d, s, "Hold", q);
    assert.equal(readout(d, held, {}), "H " + name);
    s = press(d, held, "Hold", {});
  }
  assert.equal(readout(d, press(d, s, "Power", {}), {}), "OFF");
});

test("Kite latches the first player and clears the pointer", () => {
  const d = device("kite_response_console");
  const colors = ["Red", "Amber", "Blue"];
  for (const [i, first] of colors.entries()) {
    const s = perform(d, [first, ...colors]);
    assert.equal(readout(d, s, {}), first);
    assert.equal(pose(d, s, {}).needle, (i + 1) / 3);
    const reset = press(d, s, "Clear", {});
    assert.equal(pose(d, reset, {}, "clear_cap").clear, 1);
    assert.equal(pose(d, reset, {}).needle, 0);
    assert.equal(readout(d, reset, {}), "Ready");
  }
});

test("Gale holds the meter independently of rotor speed", () => {
  const d = device("gale_cup_anemometer");
  let s = perform(d, ["Power", "Wind"]);
  s = advance(d, s, 0.5, {});
  assert.equal(pose(d, s, {}).rotor, 0.25);
  for (const k of ["Hold", "Wind", "Units"]) s = press(d, s, k, {});
  assert.equal(readout(d, s, {}), "H 3.6 km/h");
  s = advance(d, s, 1, {});
  assert.equal(pose(d, s, {}).rotor, 0.5);
  assert.equal(readout(d, press(d, s, "Hold", {}), {}), "9.0 km/h");
  const off = press(d, s, "Power", {});
  assert.equal(advance(d, off, 20, {}), off);
  assert.equal(readout(d, off, {}), "OFF");
});

test("Tern requires closure and cancels interrupted heat and cooling cycles", () => {
  const d = device("tern_impulse_sealer");
  let s = perform(d, ["Open / close", "Go / stop"]);
  assert.equal(s.running, false);
  assert.equal(pose(d, s, {}).arm, 1);
  for (const k of ["Open / close", "Seconds", "Go / stop"])
    s = press(d, s, k, {});
  assert.equal(advance(d, s, 0, {}).mode, "heat");
  assert.equal(press(d, s, "Seconds", {}).channel, s.channel);
  assert.equal(press(d, s, "Go / stop", {}).running, false);
  const cool = advance(d, s, 1.5, {});
  assert.equal(readout(d, cool, {}), "COOL");
  assert.equal(press(d, cool, "Open / close", {}).running, false);
  assert.equal(readout(d, advance(d, cool, 1, {}), {}), "DONE");
});

test("Pinion preserves the reference when the plate moves during Hold", () => {
  const d = device("pinion_angle_plate");
  const q = { tilt: 0.5 };
  let s = perform(d, ["Power", "Relative"], q);
  assert.equal(readout(d, s, { tilt: 0 }), "Δ -45.0°");
  s = press(d, s, "Hold", { tilt: 1 });
  assert.equal(readout(d, s, q), "H Δ 45.0°");
  assert.equal(pose(d, s, q).tilt, 0.5);
  s = press(d, s, "Hold", q);
  assert.equal(readout(d, s, q), "Δ 0.0°");
  assert.equal(readout(d, press(d, s, "Relative", q), q), "45.0°");
});

test("Mallow resumes interrupted indexing and stops on lid opening", () => {
  const d = device("mallow_pet_feeder");
  let s = advance(d, perform(d, ["Next bowl"]), 0.25, {});
  s = press(d, s, "Stop", {});
  assert.equal(readout(d, s, {}), "PAUSED");
  const angle = pose(d, s, {}).tray;
  s = press(d, s, "Open / close", {});
  s = press(d, s, "Next bowl", {});
  assert.equal(s.running, false);
  assert.equal(pose(d, s, {}).tray, angle);
  s = press(d, s, "Open / close", {});
  for (const index of [2, 3, 1, 2]) {
    s = advance(d, press(d, s, "Next bowl", {}), 1.1, {});
    assert.equal(readout(d, s, {}), "BOWL " + index);
  }
  s = press(d, s, "Next bowl", {});
  assert.equal(press(d, s, "Open / close", {}).running, false);
});

test("Brook meters a short tap and releases at the supply limit", () => {
  const d = device("brook_paw_fountain");
  let s = advance(d, perform(d, ["Tap"]), 1, {});
  assert.equal(readout(d, s, {}), "21 mL");
  assert.equal(pose(d, s, {}).valve, 0);
  s = advance(d, press(d, s, "Hold down", {}), 1, {});
  assert.equal(readout(d, s, {}), "90 mL");
  const rest = press(d, s, "Release", {});
  assert.equal(advance(d, rest, 1, {}), rest);
  s = advance(d, s, 300, {});
  assert.equal(s.memory, 15000);
  assert.equal(s.running, false);
});

test("Cove cancels dialing and changes camera and mic states independently", () => {
  const d = device("cove_entry_intercom");
  let s = perform(d, ["Call", "End call"]);
  assert.equal(readout(d, advance(d, s, 3, {}), {}), "READY");
  s = advance(d, press(d, s, "Call", {}), 2, {});
  assert.equal(readout(d, s, {}), "TALK");
  s = press(d, s, "Privacy", {});
  assert.equal(readout(d, s, {}), "VOICE");
  s = press(d, s, "Mic", {});
  assert.equal(readout(d, s, {}), "MUTED");
  assert.equal(pose(d, s, {}).shutter, 1);
  assert.equal(readout(d, press(d, s, "End call", {}), {}), "PRIVATE");
});

test("Aspen keeps independent arm poses and stops at its timer limit", () => {
  const d = device("aspen_towel_warmer");
  let s = perform(d, ["Heat", "Time", "Power"]);
  const q = { lower: 1, middle: 0.67, upper: 0.2 };
  s = advance(d, s, 1799, q);
  assert.equal(readout(d, s, q), "HI 0:01");
  assert.equal(pose(d, s, q).middle, 0.67);
  s = advance(d, s, 1, q);
  assert.equal(s.running, false);
  assert.equal(readout(d, s, q), "DONE");
  assert.equal(pose(d, s, q).lower, 1);
});

test("Mica prevents a trapped basket and cancels on opening", () => {
  const d = device("mica_jewelry_cleaner");
  let s = perform(d, ["Lift / lower"]);
  assert.equal(pose(d, s, {}).basket, 0);
  s = perform(d, [
    "Open / close",
    "Lift / lower",
    "Open / close",
    "Run / stop",
  ]);
  assert.deepEqual(pose(d, s, {}), { lid: 1, basket: 1, time: 0, start: 0 });
  assert.equal(s.running, false);
  s = perform(d, ["Time", "Run / stop"]);
  assert.equal(readout(d, advance(d, s, 180, {}), {}), "DONE");
  assert.equal(press(d, s, "Open / close", {}).running, false);
});

test("Badger stops for an open collection tray or elapsed time", () => {
  const d = device("badger_boot_cleaner");
  let s = perform(d, ["Start / stop"]);
  assert.equal(advance(d, s, 30, {}).running, false);
  s = advance(d, s, 0.5, {});
  assert.equal(pose(d, s, {}).brush, 0.75);
  const open = press(d, s, "Open / close", {});
  assert.equal(open.running, false);
  assert.equal(press(d, open, "Start / stop", {}).running, false);
  assert.equal(pose(d, open, {}).tray, 1);
});

test("Plover locks at each quarter, even after cancellation and a full revolution", () => {
  const d = device("plover_turnstile");
  let s = perform(d, ["Push through"]);
  assert.equal(s.running, false);
  s = perform(d, ["Admit", "Push through"]);
  s = press(d, advance(d, s, 1, {}), "Cancel", {});
  assert.equal(pose(d, advance(d, s, 10, {}), {}).rotor, 0.125);
  assert.equal(readout(d, s, {}), "000");
  for (let count = 1; count <= 5; count++) {
    for (const k of ["Admit", "Admit", "Push through"]) s = press(d, s, k, {});
    s = advance(d, s, 7, {});
    assert.equal(pose(d, s, {}).rotor, (((count - 1) % 4) + 1) / 4);
    assert.equal(readout(d, s, {}), "00" + count);
    assert.equal(press(d, s, "Push through", {}).running, false);
  }
});

test("Puff counts piston displacement only on compression and vents without retracting", () => {
  const d = device("puff_pressure_trainer");
  const cycle = "Pump / refill";
  let s = perform(d, [cycle, cycle]);
  assert.equal(readout(d, s, {}), "11.6 kPa");
  assert.equal(pose(d, s, {}).stroke, 0);
  s = press(d, s, "Units", {});
  assert.equal(readout(d, s, {}), "1.69 psi");
  s = perform(d, Array(21).fill(cycle));
  assert.equal(readout(d, s, {}), "100.0 kPa");
  s = press(d, s, "Vent", {});
  assert.equal(readout(d, s, {}), "0.0 kPa");
  assert.equal(pose(d, s, {}).stroke, 1);
});

test("Lyra distinguishes manual misalignment, indexes in both directions and cycles light levels", () => {
  const d = device("lyra_slide_viewer");
  let s = perform(d, ["Power", "Level", "Right", "Left", "Left"]);
  assert.equal(readout(d, s, {}), "1 / 100%");
  s = press(d, s, "Level", {});
  assert.equal(readout(d, s, {}), "1 / 25%");
  s = instrumentFor(d.id).move(s, "carriage", 0.45);
  assert.equal(readout(d, s, {}), "- / 25%");
  assert.equal(pose(d, press(d, s, "Left", {}), {}).carriage, 1 / 3);
  assert.equal(pose(d, press(d, s, "Right", {}), {}).carriage, 2 / 3);
});

test("Puff follows partial strokes without refilling on repeated positions", () => {
  const d = device("puff_pressure_trainer"),
    move = instrumentFor(d.id).move;
  let s = initial();
  for (const v of [0.3, 0.5, 0.5, 0.1]) s = move(s, "stroke", v);
  assert.equal(readout(d, s, {}), "5.8 kPa");
  assert.equal(readout(d, move(s, "stroke", 0.6), {}), "11.6 kPa");
});

test("Cinder interlocks both the handle and manual lift through all three phases", () => {
  const d = device("cinder_bell_kiln");
  let s = perform(d, ["Lift / lower", "Run / stop"]);
  assert.equal(s.running, false);
  s = perform(d, ["Program", "Run / stop"]);
  for (const [dt, phase] of [
    [14, "WARM"],
    [1, "HOLD"],
    [12, "COOL"],
  ]) {
    s = advance(d, s, dt, {});
    assert.equal(readout(d, s, {}), phase);
    for (const next of [
      press(d, s, "Lift / lower", {}),
      instrumentFor(d.id).move(s, "hood", 0.8),
    ])
      assert.equal(pose(d, next, {}).hood, 0);
  }
  const done = advance(d, s, 20, {});
  assert.equal(readout(d, done, {}), "DONE");
  assert.equal(pose(d, press(d, done, "Lift / lower", {}), {}).hood, 1);
  assert.equal(press(d, s, "Run / stop", {}).running, false);
});

test("Ibis counts full crossings at long frame intervals and resumes at the stopped phase", () => {
  const d = device("ibis_gate_timer");
  const start = perform(d, ["Release / stop"]);
  let s = advance(d, start, 4, {});
  assert.equal(readout(d, s, {}), "7");
  let fine = start;
  for (let i = 0; i < 100; i++) fine = advance(d, fine, 0.04, {});
  assert.equal(fine.channel, s.channel);
  assert(Math.abs(fine.value - s.value) < 1e-8);
  s = press(d, s, "Release / stop", {});
  assert.equal(advance(d, s, 7, {}).value, s.value);
  s = press(d, s, "Clear", {});
  assert.equal(s.channel, 0);
  s = advance(d, press(d, s, "Release / stop", {}), 1, {});
  assert.equal(s.channel, 2);
  assert.equal(advance(d, s, 200, {}).value, 0.5);
  const vertical = instrumentFor(d.id).move(start, "swing", 0.5);
  assert.equal(press(d, vertical, "Release / stop", {}).running, false);
});

test("Milpa requires lever clearance for the whole plate arc", () => {
  const d = device("milpa_tortilla_press");
  const move = instrumentFor(d.id).move;
  const open = "Open / close",
    arm = "Lift / press";
  assert.equal(perform(d, [open]).memory, 0);
  assert.equal(move(move(initial(), "lever", 0.95), "lid", 0.2).memory, 0);
  let s = perform(d, [arm, open, arm]);
  assert.deepEqual(pose(d, s, {}), { lever: 1, lid: 1 });
  s = move(s, "lid", 0.1);
  assert.equal(move(s, "lever", 0.99).value, 1);
  assert.equal(readout(d, perform(d, [arm, open, open, arm]), {}), "PRESSED");
});

test("Sencha starts its countdown after lowering, locks the tray and raises on cancellation", () => {
  const d = device("sencha_tea_steeper"),
    start = "Start / stop",
    serve = "Serve / return";
  assert.equal(perform(d, [serve, start]).running, false);
  let s = advance(d, perform(d, ["Minutes", start]), 0.75, {});
  assert.equal(pose(d, s, {}).basket, 0.5);
  assert.equal(readout(d, s, {}), "3:00");
  assert.equal(press(d, s, serve, {}).memory, 0);
  const early = advance(d, press(d, s, start, {}), 0.75, {});
  assert.equal(early.running, false);
  assert.equal(early.value, 0);
  s = advance(d, s, 180, {});
  assert.equal(readout(d, s, {}), "0:01");
  assert.equal(s.value, 1);
  s = advance(d, s, 1.5, {});
  assert.equal(s.value, 0.5);
  s = advance(d, s, 1, {});
  assert.equal(s.running, false);
  assert.equal(readout(d, s, {}), "DONE");
  assert.equal(press(d, s, serve, {}).memory, 1);
});

test("Flicker latches the exact closing frame and rolls over at midnight", () => {
  const d = device("flicker_timecode_slate");
  let s = perform(d, ["FPS", "Open / clap", "Run / stop"]);
  s = advance(d, s, 3661 + 24 / 25, {});
  s = instrumentFor(d.id).move(s, "stick", 0);
  assert.equal(s.running, false);
  assert.equal(readout(d, advance(d, s, 1, {}), {}), "01:01:01:24");
  assert.equal(press(d, s, "FPS", {}).channel, 1);
  s = advance(d, press(d, s, "Run / stop", {}), 1 / 25, {});
  assert.equal(readout(d, s, {}), "01:01:02:00");
  assert.equal(readout(d, advance(d, s, 86400 - 3662, {}), {}), "00:00:00:00");
});

test("Fresno keeps four independent flags while changing light level and tone", () => {
  const d = device("fresno_panel_light");
  const q = { left: 1, right: 0.45, top: 0.12, bottom: 0.83 };
  const s = perform(d, ["Power", "Level", "Tone", "Level"], q);
  assert.equal(readout(d, s, q), "COOL 25%");
  assert.equal(d.emitter, "panel");
  assert.equal(instrumentFor(d.id).illuminated(s), true);
  assert.deepEqual(pose(d, s, q), { ...q, level: 0, tone: 0, power: 0 });
  assert.equal(readout(d, press(d, s, "Power", q), q), "OFF");
});

test("Swift remembers reversed marks, interrupts and returns without overshoot", () => {
  const d = device("swift_arc_camera"),
    move = instrumentFor(d.id).move;
  let s = press(d, move(initial(), "sweep", 0.9), "Store A", {});
  s = press(d, move(s, "sweep", 0.1), "Store B", {});
  s = advance(d, press(d, s, "Go", {}), 1.4, {});
  assert(Math.abs(pose(d, s, {}).sweep - 0.3) < 1e-8);
  s = press(d, s, "Stop", {});
  assert.equal(advance(d, s, 10, {}).value, s.value);
  s = advance(d, press(d, s, "Go", {}), 10, {});
  assert.equal(s.value, 0.9);
  assert.equal(advance(d, press(d, s, "Go", {}), 6, {}).value, 0.1);
  assert.equal(move(press(d, s, "Go", {}), "sweep", 0.33).running, false);
});

test("Turner rejects misalignment and repeated reads until the card clears", () => {
  const d = device("turner_counter_scanner"),
    move = instrumentFor(d.id).move;
  let s = perform(d, ["Read"]);
  assert.equal(s.channel, 0);
  for (const [value, count] of [
    [0.97, 0],
    [0.98, 1],
    [1, 1],
    [0.77, 1],
    [1, 1],
    [0, 1],
    [1, 2],
  ]) {
    s = press(d, move(s, "card", value), "Read", {});
    assert.equal(s.channel, count);
  }
  assert.equal(readout(d, s, {}), "CR-08");
  assert.equal(readout(d, advance(d, s, 0.61, {}), {}), "2");
  assert.equal(press(d, s, "Clear", {}).channel, 0);
});

test("Ducat distinguishes all eight token combinations and ignores partial extensions", () => {
  const d = device("ducat_change_trainer");
  for (let mask = 0; mask < 8; mask++) {
    const keys = ["5 cents", "10 cents", "25 cents"].filter(
      (_, i) => mask & (1 << i),
    );
    const s = perform(d, keys);
    assert.equal(
      readout(d, s, {}),
      keys.reduce((v, k) => v + parseInt(k), 0) + " CENTS",
    );
  }
  const partial = instrumentFor(d.id).move(initial(), "quarter", 0.96);
  assert.equal(readout(d, partial, {}), "0 CENTS");
  assert.equal(readout(d, press(d, partial, "25 cents", {}), {}), "25 CENTS");
});

test("Larch measures independent axes and holds a volume while the jaws move", () => {
  const d = device("larch_parcel_gauge");
  const q = { width: 0.4, depth: 0.5, height: 0.5 };
  assert.equal(readout(d, initial(), q), "280x180x190");
  let s = perform(d, ["Hold", "Volume"], q);
  assert.equal(readout(d, s, {}), "H 9.58 L");
  s = press(d, s, "Hold", {});
  assert.equal(readout(d, s, {}), "7.20 L");
});

test("Selvedge blocks crossing leaves until each grip returns", () => {
  const d = device("selvedge_folding_board");
  const move = instrumentFor(d.id).move;
  let s = initial();
  for (const [action, key, other] of [
    ["Left wing", "left", "right"],
    ["Right wing", "right", "hem"],
    ["Hem", "hem", "left"],
  ]) {
    s = move(s, key, 0.3);
    assert.equal(pose(d, move(s, other, 1), {})[other], 0);
    s = press(d, s, action, {});
    assert.equal(readout(d, s, {}), "FLAT");
    s = press(d, s, action, {});
    assert.equal(pose(d, s, {})[key], 1);
    s = press(d, s, action, {});
  }
});

test("Vireo latches repeat calls until the flag's lower stop", () => {
  const d = device("vireo_service_call"),
    ins = instrumentFor(d.id);
  let s = perform(d, ["Call", "Call"]);
  assert.equal(pose(d, s, {}).flag, 1);
  assert.equal(readout(d, s, {}), "HELP");
  s = ins.move(s, "flag", 0.03);
  assert.ok(ins.illuminated(s));
  s = press(d, s, "Acknowledge", {});
  assert.equal(pose(d, s, {}).flag, 0);
  assert.equal(ins.illuminated(s), false);
  assert.equal(readout(d, s, {}), "READY");
});

test("Vellum holds the right clip and rule position across a power cycle", () => {
  const d = device("vellum_tracing_board"),
    ins = instrumentFor(d.id);
  let s = perform(d, [
    "Left clip",
    "Right clip",
    "Power",
    "Brightness",
    "Left clip",
    "Forward 10 mm",
  ]);
  assert.equal(readout(d, s, {}), "100% 0 MM");
  for (let i = 0; i < 31; i++) s = press(d, s, "Back 10 mm", {});
  assert.equal(pose(d, s, {}).rule, 1);
  s = press(d, s, "Power", {});
  assert.equal(ins.illuminated(s), false);
  assert.deepEqual(ins.pose(s, {}), { left: 0, right: 1, rule: 1 });
  s = ins.move(s, "rule", 0.25);
  s = press(d, s, "Power", {});
  assert.equal(readout(d, s, {}), "100% 70 MM");
});

test("Secant converts a held inside angle to two equal cuts from square", () => {
  const d = device("secant_angle_rule");
  let s = perform(d, ["Hold", "Miter"], { angle: 2 / 3 });
  assert.equal(readout(d, s, { angle: 0.75 }), "H M 30.0°");
  s = press(d, s, "Hold", { angle: 1 });
  assert.equal(readout(d, s, { angle: 0.75 }), "M 22.5°");
  assert.equal(readout(d, s, { angle: 1 }), "M 0.0°");
  assert.equal(readout(d, press(d, s, "Miter", {}), { angle: 0.75 }), "135.0°");
});

test("Sienna opens, partially folds and restacks individual leaves", () => {
  const d = device("sienna_pigment_fan");
  let s = perform(d, ["Fan all", "Azure"]);
  assert.equal(readout(d, s, {}), "4 / 5 AT STOP");
  s = instrumentFor(d.id).move(s, "azure", 0.62);
  assert.equal(pose(d, s, {}).azure, 0.62);
  s = press(d, s, "Fan all", {});
  assert.equal(readout(d, s, {}), "24 CHIPS");
  s = press(d, s, "Fan all", {});
  assert.deepEqual(instrumentFor(d.id).pose(s, {}), {
    indigo: 0,
    azure: 0,
    pine: 0,
    ochre: 0,
    madder: 0,
  });
});

test("Mavis decodes all 64 cells and advances through the alphabet with rollover", () => {
  const d = device("mavis_braille_cell");
  const letters = "⠁⠃⠉⠙⠑⠋⠛⠓⠊⠚⠅⠇⠍⠝⠕⠏⠟⠗⠎⠞⠥⠧⠺⠭⠽⠵";
  for (let mask = 0; mask < 64; mask++) {
    const selected = [..."123456"].filter((n) => mask & (2 ** (Number(n) - 1)));
    const s = perform(
      d,
      selected.map((n) => "Dot " + n),
    );
    const i = letters.indexOf(String.fromCodePoint(0x2800 + mask));
    assert.equal(
      readout(d, s, {}),
      mask
        ? (i < 0 ? "" : String.fromCharCode(97 + i) + " ") + selected.join("")
        : "BLANK",
    );
    const q = pose(d, s, {});
    for (const n of "123456")
      assert.equal(q["dot_" + n], Number(selected.includes(n)));
  }
  let s = initial();
  for (const chr of letters + "⠁") {
    s = press(d, s, "Next letter", {});
    assert.equal(s.value, chr.codePointAt(0) - 0x2800);
  }
  assert.equal(readout(d, press(d, s, "Clear", {}), {}), "BLANK");
});

test("Rally totals all combinations and drops a score when a target is lifted", () => {
  const d = device("rally_knockdown_game");
  for (let mask = 0; mask < 32; mask++) {
    const s = perform(
      d,
      ["Far left", "Left", "Center", "Right", "Far right"].filter(
        (_, i) => mask & (1 << i),
      ),
    );
    const total =
      (mask & 1 ? 2 : 0) +
      (mask & 2 ? 3 : 0) +
      (mask & 4 ? 5 : 0) +
      (mask & 8 ? 3 : 0) +
      (mask & 16 ? 2 : 0);
    assert.equal(readout(d, s, {}), total + " / 15");
    const lifted = instrumentFor(d.id).move(s, "target_3", 0.98);
    assert.equal(readout(d, lifted, {}), total - (mask & 4 ? 5 : 0) + " / 15");
  }
});

test("Sirocco can interrupt the drive, override one vane and close from mixed positions", () => {
  const d = device("sirocco_wall_register");
  let s = advance(d, perform(d, ["Open"]), 2, {});
  assert.equal(readout(d, s, {}), "OPEN 43.0°");
  s = instrumentFor(d.id).move(s, "vane_2", 1);
  assert.equal(s.running, false);
  assert.equal(pose(d, s, {}).vane_2, 1);
  s = advance(d, press(d, s, "Close", {}), 2, {});
  assert.equal(pose(d, s, {}).vane_2, 0.5);
  assert.equal(pose(d, s, {}).vane_4, 0);
  s = advance(d, press(d, s, "Stop", {}), 8, {});
  assert.equal(pose(d, s, {}).vane_2, 0.5);
  s = advance(d, press(d, s, "Open", {}), 7, {});
  assert.equal(readout(d, s, {}), "86.0°");
  s = advance(d, press(d, s, "Close", {}), 4, {});
  assert.equal(readout(d, s, {}), "0.0°");
});

test("Tundra runs staggered timers and stops just the adjusted outlet", () => {
  const d = device("tundra_boot_dryer");
  const move = instrumentFor(d.id).move;
  let s = advance(d, perform(d, ["Right timer"]), 600, {});
  s = press(d, s, "Left timer", {});
  assert.equal(readout(d, s, {}), "L 30 R 20");
  const moved = move(s, "left", 0.7);
  assert.equal(readout(d, moved, {}), "L -- R 20");
  assert.equal(pose(d, moved, {}).left, 0.7);
  s = advance(d, s, 1200, {});
  assert.equal(readout(d, s, {}), "L 10 R --");
  assert(s.running);
  assert(!advance(d, s, 600, {}).running);
  assert(!press(d, s, "Left timer", {}).running);
});

test("Otter reopens while closing, honors a presence signal and holds the clear interval", () => {
  const d = device("otter_pet_passage"),
    ins = instrumentFor(d.id);
  let s = advance(d, perform(d, ["Treadle"]), 6, {});
  assert.equal(readout(d, s, {}), "OPEN");
  assert.equal(ins.move(s, "left", 0).port, 1);
  s = advance(d, press(d, s, "Treadle", {}), 3.75, {});
  assert.equal(s.port, 0.25);
  assert.equal(readout(d, s, {}), "CLOSING");
  s = advance(d, press(d, s, "Treadle", {}), 1, {});
  assert.deepEqual(ins.pose(s, {}), { left: 1, right: 1, plate: 1 });
  s = advance(d, press(d, s, "Hold open", {}), 1, {});
  s = advance(d, press(d, s, "Treadle", {}), 120, {});
  assert.equal(readout(d, s, {}), "HELD");
  s = advance(d, press(d, s, "Auto", {}), 4, {});
  assert.equal(readout(d, s, {}), "CLOSED");
});

test("Tangelo reverses only after stopping and the spout moves independently", () => {
  const d = device("tangelo_citrus_juicer");
  let s = advance(d, perform(d, ["Run / stop", "Reverse"]), 1, {});
  assert.equal(pose(d, s, {}).rotor, 0.75);
  assert.equal(readout(d, s, {}), "45 RPM FWD");
  for (const key of ["Run / stop", "Reverse", "Tip spout", "Run / stop"])
    s = press(d, s, key, {});
  s = advance(d, s, 0.5, {});
  assert.equal(pose(d, s, {}).rotor, 0.375);
  assert.equal(pose(d, s, {}).spout, 1);
  assert.equal(readout(d, s, {}), "45 RPM REV");
  assert(!instrumentFor(d.id).move(s, "rotor", 0.7).running);
});

test("Russet couples all eleven rollers and cuts heat when the crumb pan moves", () => {
  const d = device("russet_roller_toaster");
  let s = advance(d, perform(d, ["Speed", "Run / stop", "Heat"]), 2, {});
  for (let i = 0; i < 11; i++) assert.equal(pose(d, s, {})["feed_" + i], 0.4);
  assert.equal(readout(d, s, {}), "HOT 12");
  s = instrumentFor(d.id).move(s, "crumbs", 0.05);
  assert(!s.running && !s.connected);
  assert(!press(d, s, "Run / stop", {}).running);
  s = press(d, s, "Crumb pan", {});
  assert.equal(readout(d, s, {}), "OFF 12");
});

test("Chirp rings only at checkout, flashes and clears on the charging pad", () => {
  const d = device("chirp_pickup_pager"),
    ins = instrumentFor(d.id);
  let s = perform(d, ["Call"]);
  assert.equal(readout(d, s, {}), "DOCK");
  s = press(d, ins.move(s, "pager", 0.85), "Call", {});
  assert(!s.running);
  s = press(d, ins.move(s, "pager", 1), "Call", {});
  assert(ins.illuminated(s));
  assert(!ins.illuminated(advance(d, s, 0.6, {})));
  assert(ins.illuminated(advance(d, s, 1.1, {})));
  assert(!press(d, s, "End", {}).running);
  assert(!ins.move(s, "pager", 0).running);
});

test("Dulce counts only aligned doses under the graduate capacity", () => {
  const d = device("dulce_syrup_station");
  let s = perform(d, ["Vanilla", "Cocoa", "Cocoa", "Slide cup", "Vanilla"]);
  assert.equal(readout(d, s, {}), "40 ML");
  const misaligned = instrumentFor(d.id).move(s, "cup", 0.85);
  assert.equal(press(d, misaligned, "Vanilla", {}).starboard, 10);
  for (let i = 0; i < 7; i++) s = press(d, s, "Vanilla", {});
  assert.equal(readout(d, s, {}), "100 ML");
  assert.equal(s.port, 30);
  assert.equal(s.starboard, 70);
});

test("Clover disables the valve until immersed and shuts off on lift or limit", () => {
  const d = device("clover_steam_trainer"),
    move = instrumentFor(d.id).move;
  let s = perform(d, ["Turn valve"]);
  assert(!s.running);
  s = move(move(s, "wand", 0.6), "valve", 0.5);
  s = advance(d, s, 10, {});
  assert.equal(readout(d, s, {}), "35.0 C");
  s = move(s, "wand", 0.45);
  assert.equal(pose(d, s, {}).valve, 0);
  assert.equal(readout(d, advance(d, s, 10, {}), {}), "35.0 C");
  s = advance(d, move(move(s, "wand", 1), "valve", 1), 100, {});
  assert.equal(readout(d, s, {}), "90.0 C");
  assert(!s.running);
  assert(!press(d, s, "Turn valve", {}).running);
});

test("Largo holds its cue, reels track travel in both directions and stop at each end", () => {
  const d = device("largo_reel_deck");
  assert(advance(d, perform(d, ["Play"]), 0, {}).running);
  let s = advance(d, perform(d, ["Play"]), 2, {});
  assert.equal(readout(d, s, {}), "002");
  assert.equal(pose(d, s, {}).feed, 0.48);
  s = advance(d, press(d, s, "Stop", {}), 5, {});
  assert.equal(s.elapsed, 2);
  s = advance(d, press(d, s, "Fast forward", {}), 1, {});
  assert.equal(s.elapsed, 8);
  const jog = instrumentFor(d.id).move(s, "takeup", 0.2);
  assert(!jog.running);
  assert.equal(jog.elapsed, 5);
  assert.equal(pose(d, s, {}).takeup, pose(d, s, {}).feed);
  s = advance(d, s, 12, {});
  assert(!s.running);
  assert.equal(readout(d, s, {}), "060");
  assert(!press(d, s, "Play", {}).running);
  s = advance(d, press(d, s, "Rewind", {}), 9, {});
  assert.equal(readout(d, s, {}), "006");
  s = advance(d, s, 1, {});
  assert(!s.running);
  assert.equal(s.elapsed, 0);
  assert(!press(d, s, "Rewind", {}).running);
});

test("Linnet times the speaker and closes the channel during handoff", () => {
  const d = device("linnet_conference_mic");
  const live = perform(d, ["Talk / mute"]);
  assert.equal(readout(d, advance(d, live, 12, {}), {}), "ON 18");
  assert(!advance(d, live, 30, {}).running);
  assert(!press(d, live, "Talk / mute", {}).running);
  const side = press(d, live, "Aim across", {});
  assert.equal(pose(d, side, {}).aim, 1);
  assert.equal(readout(d, side, {}), "OFF");
  assert(!instrumentFor(d.id).move(live, "aim", 0.3).running);
  assert.equal(pose(d, press(d, side, "Aim across", {}), {}).aim, 0);
});

test("Estuary disconnects between positions and retains trim while muted", () => {
  const d = device("estuary_monitor_router"),
    i = instrumentFor(d.id);
  let s = perform(d, ["Route", "Trim", "Trim"]);
  assert.equal(readout(d, s, {}), "B 50");
  assert(i.illuminated(s));
  s = i.move(s, "bus", 0.5);
  assert.equal(readout(d, s, {}), "OPEN");
  assert(!i.illuminated(s));
  s = press(d, i.move(s, "bus", 1), "Mute", {});
  assert.equal(readout(d, s, {}), "D CUT");
  assert(!i.illuminated(s));
  s = press(d, press(d, s, "Route", {}), "Mute", {});
  assert.equal(readout(d, s, {}), "A 50");
  assert.equal(pose(d, s, {}).gain, 0.5);
});

test("Lagoon only counts engaged turns, holds and cancels on release", () => {
  const d = device("lagoon_record_cleaner");
  assert(!perform(d, ["Run"]).running);
  let s = advance(d, perform(d, ["Set brush", "Run"]), 5, {});
  assert.equal(readout(d, s, {}), "31%");
  assert.equal(pose(d, s, {}).disc, 0.25);
  s = advance(d, press(d, s, "Stop", {}), 6, {});
  assert.equal(readout(d, s, {}), "HOLD");
  assert.equal(press(d, s, "Set brush", {}).turns, 0);
  s = advance(d, press(d, s, "Run", {}), 12, {});
  assert.equal(readout(d, s, {}), "DONE");
  assert.equal(pose(d, s, {}).disc, 0);
  assert(!s.running);
  assert.equal(press(d, s, "Run", {}).turns, 0);
});

test("Cress times partial openings and closes after the selected interval", () => {
  const d = device("cress_irrigation_timer");
  let s = perform(d, ["Seconds", "Run / close", "Seconds"]);
  assert.equal(pose(d, s, {}).valve, 1);
  s = advance(d, s, 12, {});
  assert.equal(readout(d, s, {}), "8 RUN");
  s = instrumentFor(d.id).move(s, "valve", 0.2);
  assert.equal(pose(d, s, {}).valve, 0.2);
  s = advance(d, s, 8, {});
  assert(!s.running);
  assert.equal(pose(d, s, {}).valve, 0);
  assert.equal(readout(d, s, {}), "20 SEC");
  assert.equal(pose(d, press(d, s, "Turn valve", {}), {}).valve, 0.5);
});

test("Sorrel retracts the light cycle when a tray moves", () => {
  const d = device("sorrel_nursery_light");
  const s = perform(d, ["Time", "Light", "Adjust height"]);
  assert.equal(pose(d, s, {}).lift, 1);
  assert.equal(readout(d, advance(d, s, 7, {}), {}), "ON 23");
  assert(!advance(d, s, 30, {}).running);
  let out = instrumentFor(d.id).move(s, "tray", 0.1);
  assert(!out.running);
  assert(!press(d, out, "Light", {}).running);
  out = press(d, out, "Move tray", {});
  assert(press(d, out, "Light", {}).running);
});

test("Nimbus requires alternating complete tips and zero preserves the stop", () => {
  const d = device("nimbus_rain_gauge"),
    ins = instrumentFor(d.id);
  let s = perform(d, ["Tip", "Zero"]);
  assert.equal(pose(d, s, {}).bucket, 1);
  for (const x of [1, 0.01, 0.5, 1, 1]) s = ins.move(s, "bucket", x);
  assert.equal(s.turns, 0);
  for (const x of [0, 0, 0.5, 1, 0]) s = ins.move(s, "bucket", x);
  assert.equal(readout(d, s, {}), "3 TIPS");
});

test("Ginkgo records one shift, verifies insertion and stops at twelve hours", () => {
  const d = device("ginkgo_time_recorder");
  const ins = instrumentFor(d.id);
  assert(!perform(d, ["Clock in"]).running);
  let s = advance(
    d,
    perform(d, ["Slide card", "Clock in", "Slide card", "Clock out"]),
    75,
    {},
  );
  assert(s.running);
  assert.equal(pose(d, s, {}).minutes, 0.25);
  assert.equal(pose(d, s, {}).hours, 75 / 720);
  assert.equal(readout(d, advance(d, s, 650, {}), {}), "OUT 720 MIN");
  s = ins.move(s, "minutes", 0.5);
  assert.equal(s.elapsed, 90);
  s = press(d, ins.move(s, "ticket", 1), "Clock out", {});
  assert.equal(readout(d, s, {}), "OUT 90 MIN");
  assert(!press(d, s, "Clock in", {}).running);
});

test("Whittle requires seated chip drawer and a fresh pencil stroke after interruption", () => {
  const d = device("whittle_pencil_sharpener");
  const live = advance(d, perform(d, ["Feed pencil"]), 0.5, {});
  assert.equal(pose(d, live, {}).cutter, 0.75);
  assert(!advance(d, live, 3, {}).running);
  assert.equal(readout(d, advance(d, live, 3, {}), {}), "DONE");
  const out = press(d, live, "Move drawer", {});
  assert(!out.running);
  assert.equal(readout(d, press(d, out, "Move drawer", {}), {}), "WITHDRAW");
  assert(!perform(d, ["Move drawer", "Feed pencil"]).running);
});

test("Marten brings each numbered tab upright from either side", () => {
  const d = device("marten_rotary_index");
  let s = perform(d, ["Previous card"]);
  for (let i = 0; i < 8; i++) {
    s = press(d, s, "Next card", {});
    assert.equal(readout(d, s, {}), "CARD " + (i + 1));
    assert.equal(pose(d, s, {}).index, ((8 - i) % 8) / 8);
  }
  assert.equal(
    readout(d, instrumentFor(d.id).move(s, "index", 0.06), {}),
    "TURN",
  );
});

test("Quill requires both stops, keeps the spine seated and cancels on release", () => {
  const d = device("quill_spine_binder");
  assert.equal(d.display, "display");
  for (const key of ["Seat or lift", "Clamp"])
    assert(!perform(d, [key, "Bind"]).running);
  const s = perform(d, ["Seat or lift", "Clamp", "Bind", "Seat or lift"]);
  assert.equal(pose(d, s, {}).booklet, 1);
  assert.equal(readout(d, s, {}), "HEAT 6");
  const cool = advance(d, s, 6, {});
  assert.equal(readout(d, cool, {}), "COOL 4");
  assert.equal(readout(d, advance(d, cool, 5, {}), {}), "DONE");
  assert(!press(d, s, "Clamp", {}).running);
  assert(!press(d, cool, "Stop", {}).running);
});

test("Rosin skips when paused, releases the whole tread and stops at ninety", () => {
  const d = device("rosin_transcription_pedals");
  assert.equal(d.display, "screen");
  const s = perform(d, ["Back 5 s", "Forward 5 s"]);
  assert(!s.running);
  assert.equal(readout(d, s, {}), "00:05");
  assert.equal(pose(d, s, {}, "play_rib_2").play, 1);
  assert.equal(pose(d, s, {}).play, 0);
  const started = press(d, s, "Play or pause", {});
  const paused = press(d, advance(d, started, 58, {}), "Play or pause", {});
  assert(!paused.running);
  assert.equal(readout(d, paused, {}), "01:03");
  const end = advance(d, started, 100, {});
  assert.equal(readout(d, end, {}), "01:30");
  assert(!end.running);
  assert.equal(press(d, end, "Play or pause", {}).elapsed, 0);
});

test("Basil counts through zero after return, cancels on hook and accepts hand winding", () => {
  const d = device("basil_rotary_phone");
  assert(!perform(d, ["Dial 5"]).running);
  let s = perform(d, ["Lift or hang up"]);
  for (let n = 1; n <= 10; n++) {
    const key = "Dial " + (n % 10);
    const winding = press(d, s, key, {});
    assert.equal(winding.text, s.text);
    const stop = advance(d, winding, 0.06 * n, {});
    assert(Math.abs(pose(d, stop, {}).dial - n / 10) < 1e-9);
    assert.equal(press(d, stop, "Dial 9", {}).channel, n);
    s = advance(d, stop, 0.1 * n + 0.001, {});
    assert.equal(pose(d, s, {}).dial, 0);
  }
  assert.equal(s.text, "1234567890");
  s = instrumentFor(d.id).move(s, "dial", 0.68);
  s = advance(d, press(d, s, "Release wheel", {}), 1, {});
  assert.equal(s.text, "12345678907");
  const cleared = press(d, press(d, s, "Dial 4", {}), "Lift or hang up", {});
  assert(!cleared.running);
  assert.equal(cleared.text, "");
});

test("Ember ignores an open core unless a closed reading was latched", () => {
  const d = device("ember_clamp_meter");
  const s = perform(d, ["Range", "Open or close", "Hold"]);
  assert.equal(readout(d, s, {}), "OPEN");
  assert(!s.hold);
  const frozen = perform(d, ["Range", "Hold", "Open or close"]);
  assert.equal(readout(d, frozen, {}), "H 2.18 A");
  const fresh = press(d, frozen, "Range", {});
  assert.equal(readout(d, fresh, {}), "OPEN");
  const closed = press(d, fresh, "Open or close", {});
  assert.equal(readout(d, closed, {}), "60 Hz");
  assert.equal(readout(d, press(d, closed, "Range", {}), {}), "OFF");
  assert.equal(
    readout(d, instrumentFor(d.id).move(closed, "dial", 0.34), {}),
    "SET",
  );
});

test("Barlow pointer shows the probe gap through release and partial travel", () => {
  const d = device("barlow_thickness_gauge");
  const opened = perform(d, ["Lift"]);
  assert.equal(readout(d, opened, {}), "20.00 mm");
  const falling = advance(d, press(d, opened, "Release", {}), 0.2, {});
  const q = pose(d, falling, {});
  assert.equal(q.needle, q.probe);
  assert(q.probe > 0 && q.probe < 1);
  assert.equal(readout(d, advance(d, falling, 2, {}), {}), "0.00 mm");
  const stopped = instrumentFor(d.id).move(falling, "needle", 0.3125);
  assert.equal(readout(d, stopped, {}), "6.25 mm");
  assert(!stopped.running);
});

test("Cobalt interlocks the socket and evaluates all four switch positions", () => {
  const d = device("cobalt_logic_trainer");
  const logic = instrumentFor(d.id);
  assert.equal(perform(d, ["Lock or release"]).value, 0);
  for (let i = 0; i <= 1; i++)
    for (let j = 0; j <= 1; j++) {
      const s = perform(d, [
        "Seat or lift",
        "Lock or release",
        ...(i ? ["Input A"] : []),
        ...(j ? ["Input B"] : []),
      ]);
      assert.equal(readout(d, s, {}), i + "&" + j + "=" + i * j);
      assert.equal(logic.illuminated(s), Boolean(i * j));
      assert.equal(logic.move(s, "module", 0).memory, 1);
      assert(!logic.illuminated(logic.move(s, "cam", 0.8)));
      assert.equal(readout(d, logic.move(s, "left", 0.65), {}), "SET");
    }
});

test("Elver seats the cassette without restarting at any speed", () => {
  const d = device("elver_bench_extractor");
  for (let i = 0; i < 3; i++) {
    const s = advance(
      d,
      perform(d, ["Run or stop", ...Array(i).fill("Speed")]),
      0.25,
      {},
    );
    assert.equal(pose(d, s, {}).drum, 0.125 * (i + 1));
    const loose = instrumentFor(d.id).move(s, "filter", 0.01);
    assert(!loose.running);
    assert(!press(d, loose, "Run or stop", {}).running);
    const seated = press(d, loose, "Lift filter", {});
    assert(!seated.running);
    assert(press(d, seated, "Run or stop", {}).running);
  }
});

test("Keel brake holds the shaft at an intermediate position and either face", () => {
  const d = device("keel_board_carrier");
  const carrier = instrumentFor(d.id);
  for (const x of [0, 0.25, 1]) {
    const locked = press(d, carrier.move(initial(), "turn", x), "Brake", {});
    assert.equal(pose(d, press(d, locked, "Flip", {}), {}).turn, x);
    assert.equal(carrier.move(locked, "turn", 0.7).value, x);
    const released = press(d, locked, "Brake", {});
    assert.notEqual(press(d, released, "Flip", {}).value, x);
  }
});

test("Marlin needs a seated token for each quarter hour, caps credit and expires", () => {
  const d = device("marlin_parking_meter");
  assert(!perform(d, ["Wind"]).running);
  const deviceActions = instrumentFor(d.id);
  let s = perform(d, ["Insert token", "Wind"]);
  assert.equal(readout(d, s, {}), "15 MIN");
  assert.equal(pose(d, s, {}).pointer, 0.25);
  assert.equal(press(d, s, "Wind", {}).seconds, 15);
  s = advance(d, s, 0.5, {});
  assert.equal(s.turns, 0);
  assert.equal(s.value, 0);
  for (let j = 0; j < 4; j++) {
    const partial = deviceActions.move(s, "coin", 0.7);
    assert.equal(press(d, partial, "Wind", {}).seconds, s.seconds);
    s = advance(
      d,
      press(d, press(d, s, "Insert token", {}), "Wind", {}),
      0.5,
      {},
    );
  }
  assert.equal(s.seconds, 59.5);
  assert.equal(pose(d, s, {}).wind, 0);
  s = advance(d, s, 60, {});
  assert(!s.running);
  assert.equal(readout(d, s, {}), "EXPIRED");
});

test("Koa follows the tilted rim from both sides with independently set probes", () => {
  const d = device("koa_wheel_stand");
  const s = perform(d, ["Near probe", "Spin or stop"]);
  assert.equal(readout(d, s, {}), "2.3 / 18.7 mm");
  const moving = press(d, s, "Far probe", {});
  assert.equal(readout(d, advance(d, moving, 1.5, {}), {}), "6.3 / 1.7 mm");
  const brake = instrumentFor(d.id).move(moving, "wheel", 0.5);
  assert(!brake.running);
  assert.equal(readout(d, brake, {}), "5.7 / 2.3 mm");
});

test("Cicada keeps the wait and walk intervals through repeated requests", () => {
  const d = device("cicada_crossing_button");
  const c = instrumentFor(d.id);
  const waiting = advance(d, perform(d, ["Request"]), 2.5, {});
  assert.equal(readout(d, waiting, {}), "WAIT 1");
  assert(!c.illuminated(waiting));
  assert.equal(pose(d, waiting, {}, "arrow").request, 1);
  const walking = advance(d, press(d, waiting, "Request", {}), 1, {});
  assert(c.illuminated(walking));
  assert.equal(pose(d, walking, {}).turn, 0.75);
  assert.equal(readout(d, walking, {}), "WALK 7");
  const end = advance(d, press(d, walking, "Request", {}), 8, {});
  assert(!c.illuminated(end));
  assert.equal(pose(d, end, {}).turn, 0.5);
  assert.equal(readout(d, end, {}), "STOP");
});

test("Pennant exposes sixteen independent combinations and shows partial turns", () => {
  const d = device("pennant_gate_sign");
  let s = initial();
  for (let i = 1; i <= 4; i++) {
    for (const label of ["WAIT", "OPEN", "FINAL", "CLOSED"]) {
      assert.equal(readout(d, s, {}), i + " " + label);
      s = press(d, s, "Next status", {});
    }
    s = press(d, s, "Next gate", {});
  }
  assert.equal(
    readout(d, instrumentFor(d.id).move(s, "phase", 0.4), {}),
    "ALIGN",
  );
});

test("Fjord interrupts, holds and reverses before reaching the ground", () => {
  const d = device("fjord_parking_hoop");
  const started = perform(d, ["Move"]);
  assert(advance(d, started, 0, {}).running);
  const partial = advance(d, started, 1.5, {});
  const stopped = press(d, partial, "Stop", {});
  assert.equal(pose(d, stopped, {}).hoop, 0.5);
  assert(!stopped.running);
  assert.equal(
    readout(d, advance(d, press(d, stopped, "Move", {}), 2, {}), {}),
    "LOCK",
  );
  const flat = advance(d, started, 4, {});
  assert.equal(readout(d, flat, {}), "OPEN");
  assert.equal(readout(d, press(d, flat, "Move", {}), {}), "UP");
  assert(advance(d, press(d, flat, "Move", {}), 0, {}).running);
});

test("Violet pauses the three knives on the first millimeter of cup travel", () => {
  const d = device("violet_fabric_shaver");
  const s = advance(d, perform(d, ["Power"]), 0.5, {});
  assert.equal(pose(d, s, {}).cutter, 0.4);
  const loose = instrumentFor(d.id).move(s, "cup", 1 / 41);
  assert(!loose.running);
  assert(!press(d, loose, "Power", {}).running);
  const ready = press(d, loose, "Lint cup", {});
  assert(!ready.running);
  assert.equal(pose(d, ready, {}).cutter, 0.4);
  assert(press(d, ready, "Power", {}).running);
});

test("Calder reverses, pauses, interlocks both openings and crosses all three stages", () => {
  const d = device("calder_front_loader");
  const start = "Run or pause";
  const controls = instrumentFor(d.id);
  let s = perform(d, ["Program", "Program", "Program", start]);
  assert.equal(readout(d, s, {}), "WASH 26");
  assert.equal(advance(d, s, 4, {}).turns, 0);
  for (const key of ["door", "drawer"]) {
    assert.equal(pose(d, controls.move(s, key, 1), {})[key], 0);
    const blocked = controls.move(press(d, s, start, {}), key, 0.01);
    assert(!press(d, blocked, start, {}).running);
  }
  s = advance(d, s, 12, {});
  assert.equal(readout(d, s, {}), "RINSE 14");
  const pause = press(d, s, start, {});
  assert.equal(readout(d, pause, {}), "PAUSE");
  s = advance(d, press(d, pause, start, {}), 8, {});
  assert.equal(readout(d, s, {}), "SPIN 6");
  s = advance(d, s, 6, {});
  assert.equal(readout(d, s, {}), "DONE");
  assert(!s.running);
});

test("Balsa swivels the hook without releasing the clips", () => {
  const d = device("balsa_trouser_hanger");
  const both = perform(d, ["Right clip", "Left clip", "Swivel"]);
  assert.equal(readout(d, both, {}), "BOTH 90°");
  assert.equal(readout(d, press(d, both, "Right clip", {}), {}), "LEFT 90°");
  assert.equal(readout(d, press(d, both, "Left clip", {}), {}), "RIGHT 90°");
});

test("Haze stops at capacity and empties only on complete withdrawal", () => {
  const d = device("haze_dehumidifier");
  const full = advance(d, perform(d, ["Target", "Dry"]), 11, {});
  assert.equal(readout(d, full, {}), "FULL");
  assert(!full.running);
  const drawer = instrumentFor(d.id);
  const reseated = drawer.move(drawer.move(full, "tank", 0.95), "tank", 0);
  assert(!press(d, reseated, "Dry", {}).running);
  const empty = press(d, full, "Pull tank", {});
  assert(!press(d, empty, "Dry", {}).running);
  const started = press(d, press(d, empty, "Pull tank", {}), "Dry", {});
  assert.equal(pose(d, advance(d, started, 1, {}), {}).flap, 1);
  const done = advance(d, started, 10, {});
  assert(!done.running);
  assert.equal(readout(d, done, {}), "55/55%");
});

test("Lupin reads width and length from the separate leaves and heel", () => {
  const d = device("lupin_shoe_tree");
  const s = perform(d, ["Heel", "Far toe"]);
  assert.equal(readout(d, s, {}), "316.0 × 105.6 mm");
  assert.equal(readout(d, press(d, s, "Near toe", {}), {}), "316.0 × 113.6 mm");
  assert.equal(readout(d, press(d, s, "Heel", {}), {}), "281.0 × 105.6 mm");
});

test("Calyx pauses on either unseated screen and resumes the countdown", () => {
  const d = device("calyx_food_dehydrator");
  for (const which of ["lower", "upper"]) {
    const s = advance(d, perform(d, ["Time", "Dry or pause", "Time"]), 3.5, {});
    assert.equal(readout(d, s, {}), "5:25");
    const drive = instrumentFor(d.id);
    const open = drive.move(s, which, 0.01);
    assert(!open.running);
    assert(!press(d, open, "Dry or pause", {}).running);
    const start = press(d, drive.move(open, which, 0), "Dry or pause", {});
    const done = advance(d, start, 32.5, {});
    assert.equal(readout(d, done, {}), "DONE");
    assert(!done.running);
  }
});

test("Sorbet chills before mixing and stops on any lid opening", () => {
  const d = device("sorbet_gelato_freezer");
  const manual = perform(d, ["Lift lid", "Index", "Churn or pause"]);
  assert(!manual.running);
  assert.equal(pose(d, manual, {}).dasher, 0.25);
  const firm = perform(d, ["Recipe", "Churn or pause"]);
  assert.equal(pose(d, advance(d, firm, 3, {}), {}).dasher, 0);
  const churn = advance(d, firm, 4, {});
  assert.equal(pose(d, churn, {}).dasher, 0.4);
  const pause = instrumentFor(d.id).move(churn, "lid", 0.001);
  assert(!pause.running);
  assert.equal(advance(d, pause, 3, {}).turns, churn.turns);
  const cold = advance(
    d,
    perform(d, ["Recipe", "Recipe", "Churn or pause"]),
    10,
    {},
  );
  assert.equal(pose(d, cold, {}).dasher, 0);
  assert.equal(readout(d, cold, {}), "DONE");
});

test("Hopfen only credits a full stroke over the seated bottle", () => {
  const d = device("hopfen_crown_capper");
  const h = instrumentFor(d.id);
  const blocked = perform(d, ["Bottle sled", "Press lever"]);
  assert.equal(pose(d, blocked, {}).ram, 0);
  const partial = h.move(press(d, blocked, "Bottle sled", {}), "lever", 0.8);
  assert.equal(pose(d, partial, {}).ram, 0.8);
  assert.equal(readout(d, press(d, partial, "Release", {}), {}), "READY");
  const closed = h.move(partial, "ram", 1);
  assert.equal(pose(d, closed, {}).lever, 1);
  assert.equal(pose(d, press(d, closed, "Bottle sled", {}), {}).carriage, 0);
  const ready = press(d, closed, "Release", {});
  assert.equal(readout(d, ready, {}), "CAPPED");
  assert.equal(
    readout(d, h.move(h.move(ready, "carriage", 1), "carriage", 0), {}),
    "READY",
  );
});

test("Sloe calibrates only with covered water and blocks exposed readings", () => {
  const d = device("sloe_fruit_refractometer");
  const wet = ["Shade", "Sample", "Shade"];
  assert.equal(readout(d, perform(d, [...wet, "Read"]), {}), "ZERO?");
  const pear = perform(d, [...wet, "Zero", ...wet, "Read"]);
  assert.equal(readout(d, pear, {}), "12.3");
  const partial = instrumentFor(d.id).move(pear, "shade", 0.5);
  assert.equal(readout(d, press(d, partial, "Read", {}), {}), "PEAR");
  assert.equal(press(d, partial, "Sample", {}).channel, 2);
  assert(!perform(d, [...wet, ...wet, "Zero"]).connected);
  assert.equal(
    readout(
      d,
      perform(d, [...wet, "Zero", ...wet, ...wet, ...wet, "Read"]),
      {},
    ),
    "62.8",
  );
});

test("Zinnia locks its fences and follows the selected temperature profile", () => {
  const d = device("zinnia_reflow_plate");
  const s = perform(d, ["Profile", "Right fence", "Run or stop"]);
  assert.equal(pose(d, press(d, s, "Right fence", {}), {}).right, 1);
  assert.equal(readout(d, advance(d, s, 6, {}), {}), "SOAK 115");
  assert.equal(readout(d, advance(d, s, 11, {}), {}), "PEAK 168");
  assert.equal(readout(d, advance(d, s, 13, {}), {}), "COOL 205");
  assert.equal(readout(d, advance(d, s, 23, {}), {}), "DONE");
  assert.equal(readout(d, press(d, s, "Run or stop", {}), {}), "B 22");
});

test("Lode releases a latched plunger once and rejects short strokes", () => {
  const d = device("lode_desoldering_pump");
  const h = instrumentFor(d.id);
  const short = h.move(perform(d, ["Cock"]), "plunger", 0.999);
  assert(!press(d, short, "Trigger", {}).running);
  const fired = perform(d, ["Cock", "Trigger", "Trigger"]);
  assert.equal(pose(d, advance(d, fired, 0, {}), {}).plunger, 1);
  const mid = advance(d, fired, 0.4, {});
  assert(Math.abs(pose(d, mid, {}).plunger - 0.5) < 1e-9);
  const end = advance(d, mid, 0.21, {});
  assert.equal(readout(d, end, {}), "STROKES 1");
  assert(!press(d, end, "Trigger", {}).running);
  assert.equal(advance(d, end, 0.5, {}).memory, 1);
});

test("Joule updates fan speed with current and disconnects on a source change", () => {
  const d = device("joule_electronic_load");
  assert(!perform(d, ["Load"]).running);
  const s = perform(d, ["Source", "Source", "Source", "Current", "Load"]);
  assert.equal(readout(d, s, {}), "12.0 W");
  assert.equal(pose(d, advance(d, s, 0.25, {}), {}).fan, 0.25);
  const high = instrumentFor(d.id).move(s, "current", 1);
  assert.equal(readout(d, high, {}), "24.0 W");
  const off = press(d, advance(d, high, 0.25, {}), "Source", {});
  assert(!off.running);
  assert.equal(pose(d, advance(d, off, 1, {}), {}).fan, 0.4375);
});

test("Spar keeps each bend when the keeper opens", () => {
  const d = device("spar_lead_former");
  const blocked = perform(d, ["Left bend", "Keeper", "Right bend"]);
  assert.deepEqual(pose(d, blocked, {}), { west: 1, east: 0, clamp: 1 });
  const pair = perform(d, ["Right bend", "Left bend"]);
  assert.equal(readout(d, pair, {}), "26 mm");
  const half = instrumentFor(d.id).move(pair, "west", 0.5);
  assert.equal(readout(d, half, {}), "45° / 90°");
});

test("Iota counts parts separately from pitch holes, even when reversing", () => {
  const d = device("iota_component_counter");
  const steps = perform(d, ["Step", "Step", "Step"]);
  assert.equal(readout(d, steps, {}), "2 / 3");
  const partial = advance(d, press(d, steps, "Run or pause", {}), 2, {});
  assert.equal(readout(d, partial, {}), "5 / 7");
  const end = advance(d, partial, 5, {});
  assert(!end.running);
  assert.equal(readout(d, end, {}), "9 / 12");
  const h = instrumentFor(d.id);
  assert.equal(readout(d, h.move(end, "feed", 0.499), {}), "5 / 6");
  assert.equal(readout(d, press(d, end, "Home", {}), {}), "0 / 0");
});

test("Tide counts downward passes once and resumes only with the shoe seated", () => {
  const d = device("tide_aquarium_feeder");
  assert(!perform(d, ["Feed or pause"]).running);
  const run = perform(d, ["Fit rim", "Portions", "Feed or pause"]);
  const pass = advance(d, run, 1, {});
  assert.equal(readout(d, pass, {}), "1 / 2");
  assert.equal(pose(d, pass, {}).drum, 0.5);
  const loose = instrumentFor(d.id).move(pass, "shoe", 0.9);
  assert(!press(d, loose, "Feed or pause", {}).running);
  const resumed = press(
    d,
    instrumentFor(d.id).move(loose, "shoe", 1),
    "Feed or pause",
    {},
  );
  const end = advance(d, resumed, 3, {});
  assert.equal(pose(d, end, {}).drum, 0);
  assert.equal(readout(d, end, {}), "DONE");
});

test("Kelp isolates both ports for service and clears prime on withdrawal", () => {
  const d = device("kelp_canister_filter");
  assert(!perform(d, ["Prime", "Pump"]).running);
  const run = perform(d, ["Prime", "Prime", "Pump"]);
  const closed = press(d, run, "Inlet", {});
  assert(!closed.running);
  assert.equal(pose(d, press(d, closed, "Service", {}), {}).media, 0);
  let s = advance(d, run, 18, {});
  assert.equal(readout(d, s, {}), "CHANGE");
  for (const k of ["Inlet", "Outlet", "Service", "Inlet"])
    s = press(d, s, k, {});
  assert.equal(pose(d, s, {}).inlet, 1);
  for (const k of ["Service", "Inlet", "Outlet", "Pump"])
    s = press(d, s, k, {});
  assert.equal(readout(d, s, {}), "0 / 2");
  assert(!s.running);
});

test("Shoal closes as the level rises and can pause midway", () => {
  const d = device("shoal_float_valve");
  const start = perform(d, ["Lower float", "Refill or pause"]);
  assert.equal(pose(d, start, {}).valve, 1);
  const midway = advance(d, start, 2, {});
  assert(midway.value > 0.23 && midway.value < 0.24);
  const held = advance(d, press(d, midway, "Refill or pause", {}), 8, {});
  assert.equal(pose(d, held, {}).valve, midway.value);
  const full = advance(d, press(d, held, "Refill or pause", {}), 8, {});
  assert.equal(readout(d, full, {}), "FULL");
  assert(!full.running);
});

test("Mako requires alignment across the pane before tracking can resume", () => {
  const d = device("mako_magnetic_scraper");
  const separated = perform(d, [
    "Sweep",
    "Couple or release",
    "Inner pad",
    "Couple or release",
  ]);
  assert.equal(readout(d, separated, {}), "GAP 200 mm");
  const near = instrumentFor(d.id).move(separated, "outer", 0.02);
  const paired = press(d, near, "Couple or release", {});
  assert.equal(readout(d, paired, {}), "PAIRED 0 mm");
  assert.deepEqual(
    pose(d, instrumentFor(d.id).move(paired, "inner", 0.75), {}),
    { inner: 0.75, outer: 0.75 },
  );
});

test("Reef dispenses only the remainder after a shield interruption", () => {
  const d = device("reef_dosing_pump");
  const running = advance(d, perform(d, ["Dose or pause"]), 1, {});
  assert.equal(pose(d, running, {}).rotor, 0.5);
  const paused = press(d, running, "Shield", {});
  assert(!paused.running);
  assert(!press(d, paused, "Dose or pause", {}).running);
  const closed = press(d, paused, "Shield", {});
  const complete = advance(d, press(d, closed, "Dose or pause", {}), 3, {});
  assert.equal(readout(d, complete, {}), "DONE");
  assert.equal(pose(d, complete, {}).rotor, 0);
  const jog = press(d, paused, "Index", {});
  assert.equal(jog.elapsed, 0);
  assert.equal(jog.turns, 0.5 + 1 / 3);
});

test("Solstice distinguishes automatic operation from one-way modes", () => {
  const d = device("solstice_room_thermostat");
  const heat = perform(d, ["Mode", "Mode"]);
  assert(!heat.running);
  const max = instrumentFor(d.id).move(heat, "dial", 1);
  assert(max.running);
  const warm = advance(d, max, 8, {});
  assert.equal(readout(d, warm, {}), "HEAT 25/28");
  const cold = press(d, warm, "Mode", {});
  assert(!cold.running);
  const down = instrumentFor(d.id).move(cold, "dial", 0);
  assert.equal(readout(d, advance(d, down, 40, {}), {}), "COOL 16/16");
  assert(!advance(d, down, 40, {}).running);
});

test("Boreal counts down only while a heater bank is enabled", () => {
  const d = device("boreal_sectional_radiator");
  const a = perform(d, ["Wind", "Bank A"]);
  const b = press(d, advance(d, a, 3, {}), "Bank B", {});
  assert.equal(readout(d, b, {}), "1000W 12m");
  const off = press(d, press(d, b, "Bank B", {}), "Bank A", {});
  assert.equal(pose(d, advance(d, off, 12, {}), {}).timer, 0.2);
  const done = advance(d, press(d, off, "Bank B", {}), 12, {});
  assert.equal(pose(d, done, {}).timer, 0);
  assert(!done.running);
});

test("Cirrus restricts the opening at either stage", () => {
  const d = device("cirrus_air_diffuser");
  const a = perform(d, ["Cone", "Cone"]);
  assert.equal(readout(d, a, {}), "OPEN 0%");
  const b = press(d, a, "Damper", {});
  assert.equal(readout(d, b, {}), "OPEN 15%");
  const c = press(d, b, "Damper", {});
  assert.equal(readout(d, c, {}), "OPEN 50%");
  assert.equal(pose(d, c, {}).angle, 1);
  assert.equal(readout(d, press(d, c, "Damper", {}), {}), "OPEN 0%");
});

test("Mistral dry cutoff, lid interlock and float descent", () => {
  const d = device("mistral_table_humidifier");
  assert(!perform(d, ["Refill", "Mist"]).running);
  const open = perform(d, ["Hood", "Refill", "Mist"]);
  assert(!open.running);
  const active = press(d, press(d, open, "Hood", {}), "Mist", {});
  const half = advance(d, active, 10, {});
  assert.equal(pose(d, half, {}).level, 0.5);
  assert(!press(d, half, "Hood", {}).running);
  const fast = press(d, half, "Mist", {});
  const dry = advance(d, fast, 5, {});
  assert.equal(readout(d, dry, {}), "DRY 0%");
  assert(!dry.running);
});

test("Tamarack holds the door until released and prevents relatching when open", () => {
  const d = device("tamarack_wood_stove");
  const shut = perform(d, ["Fire door"]);
  assert.equal(pose(d, shut, {}).door, 0);
  const partial = instrumentFor(d.id).move(shut, "lock", 0.8);
  assert.equal(instrumentFor(d.id).move(partial, "door", 1).port, 0);
  const working = perform(d, [
    "Catch",
    "Fire door",
    "Draft",
    "Ash pan",
    "Catch",
  ]);
  assert.deepEqual(pose(d, working, {}), {
    lock: 1,
    door: 1,
    air: 0.5,
    ash: 1,
  });
  const latch = press(d, press(d, working, "Fire door", {}), "Catch", {});
  assert.equal(readout(d, latch, {}), "LATCHED 50% PAN");
});

test("Workbench originals route the live readout to each designated display", () => {
  for (const item of manifest.items) {
    if (item.quality?.definition !== "workbench.py" || !operation(item))
      continue;
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".json",
      ),
    );
    const model = JSON.parse(
      inflateSync(Buffer.from(packet.native, "base64").subarray(6)),
    ).asset;
    for (const mark of model.markings ?? []) {
      if (mark.style === "display")
        assert.equal(bindDevice(item, model).display, mark.part, item.name);
    }
  }
  assert.equal(device("mistral_table_humidifier").display, "dial");
  assert.equal(device("linnet_conference_mic").display, "window");
  assert.equal(device("estuary_monitor_router").display, "reading");
});

test("Argent needs a seated film carrier and reports the chosen focus", () => {
  const d = device("argent_photo_enlarger");
  const go = "Expose or stop";
  assert(!perform(d, ["Carrier", go]).running);
  const shot = perform(d, ["Focus", "Focus", "Seconds", go]);
  assert.equal(readout(d, advance(d, shot, 3, {}), {}), "7 s");
  for (const part of ["film", "focus"])
    assert(!instrumentFor(d.id).move(shot, part, 0.4).running);
  assert.equal(readout(d, advance(d, shot, 11, {}), {}), "SHARP");
  assert.equal(readout(d, advance(d, perform(d, [go]), 5, {}), {}), "SOFT");
});

test("Sepia resumes from tilt, counts complete rocking cycles and finishes level", () => {
  const d = device("sepia_print_rocker"),
    go = "Rock or pause";
  const tilted = advance(d, perform(d, ["Strokes", go]), 1, {});
  assert.equal(pose(d, tilted, {}).tip, 1);
  const still = advance(d, press(d, tilted, go, {}), 3, {});
  assert.equal(still.elapsed, 1);
  const next = advance(d, press(d, still, go, {}), 1, {});
  assert.equal(readout(d, next, {}), "7X");
  const end = advance(d, next, 14, {});
  assert.equal(readout(d, end, {}), "LEVEL");
  assert.equal(pose(d, end, {}).tip, 0);
  assert(!end.running);
  assert.equal(press(d, end, go, {}).elapsed, 0);
});

test("Lucida retains either half during a partial inspection", () => {
  const d = device("lucida_contact_frame");
  const check = perform(d, [
    "Left clip",
    "Left leaf",
    "Left clip",
    "Right leaf",
  ]);
  assert.equal(readout(d, check, {}), "OPEN / HELD");
  assert.equal(pose(d, check, {}).left_clip, 1);
  const both = press(d, press(d, check, "Right clip", {}), "Right leaf", {});
  assert.equal(readout(d, both, {}), "OPEN / OPEN");
  const half = press(d, press(d, both, "Left leaf", {}), "Left clip", {});
  assert.equal(readout(d, half, {}), "HELD / OPEN");
});

test("Halide only credits completed covered strokes and reverses the ring", () => {
  const d = device("halide_spiral_tank"),
    turn = "Agitate or stop";
  const interrupted = advance(d, perform(d, [turn]), 0.25, {});
  const paused = press(d, interrupted, turn, {});
  assert.equal(paused.channel, 0);
  assert(!paused.running);
  const half = advance(d, perform(d, [turn]), 1, {});
  assert.equal(pose(d, half, {}).reel, 0.5);
  const full = advance(d, press(d, half, turn, {}), 2, {});
  assert.equal(pose(d, full, {}).reel, 0);
  assert.equal(full.channel, 2);
  const open = press(d, full, "Cover", {});
  assert.equal(advance(d, press(d, open, turn, {}), 1, {}).channel, 0);
});

test("Dorian measures the indexed patch against the stored reference", () => {
  const d = device("dorian_densitometer");
  const blank = perform(d, ["Step", "Step", "Head", "Set reference"]);
  assert.equal(readout(d, blank, {}), "0.00");
  assert.equal(press(d, blank, "Step", {}).channel, 2);
  const up = press(d, blank, "Head", {});
  const sample = instrumentFor(d.id).move(up, "index", 0.91);
  const result = press(d, press(d, sample, "Head", {}), "Measure", {});
  assert.equal(readout(d, result, {}), "1.40");
  const white = press(d, press(d, result, "Head", {}), "Step", {});
  assert.equal(
    readout(d, press(d, press(d, white, "Head", {}), "Measure", {}), {}),
    "-0.40",
  );
});

test("Pace retains pressure through disconnect and stops on target or bleed", () => {
  const d = device("pace_cycle_inflator"),
    run = "Inflate or stop";
  assert(!perform(d, [run]).running);
  const pump = perform(d, ["Chuck", "Target", run]);
  const detached = press(d, advance(d, pump, 3, {}), "Chuck", {});
  assert(!detached.running);
  assert.equal(advance(d, detached, 8, {}).value, 12);
  const ready = press(d, detached, "Chuck", {});
  const done = advance(d, press(d, ready, run, {}), 25, {});
  assert.equal(readout(d, done, {}), "55/55");
  assert(!done.running);
  assert.equal(press(d, done, "Bleed", {}).value, 50);
});

test("Lark credits one strike even when a frame spans contact and return", () => {
  const d = device("lark_cycle_bell");
  const a = perform(d, ["Fit bar", "Strike"]);
  const tip = advance(d, a, 0.15, {});
  assert.equal(pose(d, tip, {}).hammer, 1);
  assert.equal(tip.channel, 1);
  const rest = advance(d, tip, 0.25, {});
  assert.equal(pose(d, rest, {}).hammer, 0);
  assert.equal(rest.channel, 1);
  const full = advance(d, press(d, rest, "Strike", {}), 0.6, {});
  assert.equal(readout(d, full, {}), "27 mm / 2");
});

test("Spica holds the measured gap without locking the spring arm", () => {
  const d = device("spica_spoke_gauge");
  const open = perform(d, ["Squeeze", "Hold reading", "Release"]);
  assert.equal(pose(d, open, {}).squeeze, 0);
  assert.equal(readout(d, open, {}), "HOLD 5.15 mm");
  assert.equal(readout(d, press(d, open, "Hold reading", {}), {}), "-4.00 mm");
});

test("Altair coasts through the switch and dims with decreasing speed", () => {
  const d = device("altair_dynamo_light");
  const on = perform(d, ["Switch", "Dip", "Roll"]);
  const mid = advance(d, on, 3, {});
  assert.equal(readout(d, mid, {}), "50% 15°");
  assert.equal(pose(d, mid, {}).spin, 0.5);
  const dark = press(d, mid, "Switch", {});
  assert(!instrumentFor(d.id).illuminated(dark));
  assert(dark.running);
  assert.equal(advance(d, dark, 5, {}).brightness, 0);
  assert(!press(d, on, "Brake", {}).running);
});

test("Orion coasts according to resistance and preserves travel on braking", () => {
  const d = device("orion_hand_cycle");
  const a = perform(d, ["Push", "Push"]);
  const b = instrumentFor(d.id).move(a, "drag", 1);
  assert.equal(readout(d, advance(d, a, 10, {}), {}), "4.0 REV");
  assert.equal(readout(d, advance(d, b, 10, {}), {}), "1.0 REV");
  const active = press(d, advance(d, b, 1, {}), "Cadence", {});
  assert.equal(readout(d, active, {}), "30 RPM");
  const stop = press(d, active, "Brake", {});
  assert(!stop.running);
  assert.equal(pose(d, stop, {}).crank, 0.75);
  assert.equal(readout(d, stop, {}), "0 RPM");
});

test("native kitchen keys move and opening a door interrupts the cycle", () => {
  for (const [name, count] of [
    ["microwave", 14],
    ["dishwasher", 5],
  ]) {
    const d = device(name);
    for (let i = 0; i < count; i++) {
      const key = "key_" + i;
      assert.ok(d.bindings[key]);
      assert.equal(d.joints["press_" + key], 0.0018);
      assert.equal(pose(d, initial(), {}, key)["press_" + key], 1);
      assert.equal(pose(d, initial(), {}, "")["press_" + key] ?? 0, 0);
    }
    const on = perform(d, [name === "microwave" ? "+30 s" : "Quick", d.start]);
    const active = advance(d, on, 1, {});
    assert.ok(active.running);
    assert.ok(
      pose(d, active, {})[name === "microwave" ? "turntable" : "spray_arm"] > 0,
    );
    assert.ok(!advance(d, active, 1, { door: 0.4 }).running);
    assert.ok(!press(d, active, "Stop", {}).running);
  }
  const d = device("dishwasher");
  assert.equal(perform(d, ["Run wash"], { upper_rack: 1 }).running, false);
  for (const [key, seconds] of [
    ["Quick", 30],
    ["Normal", 60],
    ["Heavy", 90],
  ]) {
    const on = perform(d, [key, "Run wash"]);
    for (const [time, phase] of [
      [1, "Wash"],
      [seconds / 2, "Rinse"],
      [seconds * 0.9, "Dry"],
      [seconds, "Clean"],
    ])
      assert.equal(readout(d, advance(d, on, time, {}), {}), phase);
  }
});

test("kitchen safety, temperature setting and toast release", () => {
  const d = device("espresso_machine");
  const unlocked = { portafilter: 1 };
  assert.equal(perform(d, ["Pull shot"], unlocked).message, "Lock portafilter");
  const part = advance(d, perform(d, ["Pull shot"]), 2, { steam_wand: 1 });
  assert.equal(part.value, 8);
  assert(!advance(d, part, 1, unlocked).running);
  const fridge = device("refrigerator_french_door");
  const cold = advance(fridge, perform(fridge, ["Colder", "Cool"]), 60, {});
  assert.equal(readout(fridge, cold, {}), "3 °C");
  for (const key of Object.keys(fridge.joints))
    assert(advance(fridge, cold, 1, { [key]: 1 }).value > cold.value);
  const toaster = device("slot_toaster");
  assert.equal(toaster.bindings.tab, "Toast");
  const toast = perform(toaster, ["Toast"]);
  assert.equal(pose(toaster, toast, {}).carriage, 1);
  const done = advance(toaster, toast, 15, { dial: 1 });
  assert.equal(pose(toaster, done, {}).carriage ?? 0, 0);
  assert(done.value > advance(toaster, toast, 15, {}).value);
});

test("oven heat follows its dial, stops on time and blocks extended racks", () => {
  const d = device("oven");
  const q = { temperature: 0.5, timer: 0.5 };
  const on = perform(d, ["Preheat"], q);
  const done = advance(d, on, 60, q);
  assert(!done.running);
  assert.equal(done.elapsed, 30);
  assert.match(readout(d, done, q), /^140 °C/);
  assert(!advance(d, on, 1, { lower_rack: 1 }).running);
  assert(!perform(d, ["Preheat"], { upper_rack: 1 }).running);
  assert(advance(d, on, 70, {}).running);
});
test("independent sink taps mix, fill and stop", () => {
  const d = device("sink");
  const q = { hot: 1, cold: 1 };
  const on = perform(d, ["Run water"]);
  assert.equal(pose(d, on, {}).cold, 1);
  assert.match(readout(d, on, {}), /15 °C/);
  assert.match(readout(d, on, { hot: 1 }), /55 °C/);
  assert.match(readout(d, on, q), /35 °C/);
  const filled = advance(d, on, 60, q);
  assert.equal(filled.value, 6.9);
  const full = advance(d, filled, 120, q);
  assert(!full.running);
  assert.equal(full.value, 16);
  assert.equal(pose(d, full, q).hot, 0);
  assert.equal(press(d, full, "Empty basin", q).value, 0);
});

test("dishwasher tracks interrupted loads and stages across long and short steps", () => {
  const d = device("dishwasher");
  const open = { door: 1, lower_rack: 1, upper_rack: 1 };
  const start = initial();
  for (const q of [
    {},
    { door: 1 },
    { upper_rack: 1 },
    { door: 1, upper_rack: 0.5 },
  ])
    assert(!press(d, start, "Load upper rack", q).wash.upper_rack.loaded);
  const one = press(d, start, "Load lower rack", open);
  const loaded = press(d, one, "Load upper rack", open);
  assert(!start.wash.lower_rack.loaded);
  const on = press(d, press(d, loaded, "Quick", {}), "Run wash", {});
  const partial = advance(d, on, 6.25, {});
  assert.equal(partial.wash.upper_rack.washed, 0.5);
  const paused = advance(d, partial, 20, open);
  assert.equal(paused.elapsed, 6.25);
  assert(!paused.running);
  const removed = press(d, paused, "Unload upper rack", open);
  const rinse = advance(d, press(d, removed, "Run wash", {}), 10, {});
  assert.equal(readout(d, rinse, {}), "Rinse");
  assert.equal(rinse.wash.upper_rack.washed, 0.5);
  assert.equal(rinse.wash.upper_rack.rinsed, 0);
  const late = press(d, advance(d, rinse, 0, open), "Load upper rack", open);
  const done = advance(d, press(d, late, "Run wash", {}), 60, {});
  assert.equal(readout(d, done, {}), "Partial");
  assert.equal(done.wash.lower_rack.wet, 0);
  assert.equal(done.wash.lower_rack.rinsed, 1);
  assert.equal(done.wash.upper_rack.washed, 0.5);
  const repeated = advance(d, press(d, done, "Run wash", {}), 30, {});
  assert.equal(readout(d, repeated, {}), "Clean");
  assert.deepEqual(repeated.wash, advance(d, on, 30, {}).wash);
  const stop = press(d, partial, "Stop", {});
  assert(
    !stop.running && stop.elapsed === 0 && stop.wash.upper_rack.washed === 0.5,
  );
});
