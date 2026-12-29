import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unzipSync, strFromU8 } from "fflate";
import { Matrix4, Vector3 } from "three";
import { launchBrowser } from "../scripts/chromium.mjs";

let browser = await launchBrowser();
try {
  const errors = [];
  async function openPage() {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 940 },
      acceptDownloads: true,
    });
    page.on("pageerror", (e) => errors.push(e.message));
    return page;
  }
  let page = await openPage();
  let output = page.locator(".device-panel output");
  let visits = 0;
  const button = (name) => page.getByRole("button", { name, exact: true });
  async function visit(id) {
    // Bound the number of WebGL scenes and downloads in each Chromium
    // process. Keep the final transition and editing scenarios together.
    if (visits === 16 || id === "microwave") {
      await browser.close();
      browser = await launchBrowser();
      page = await openPage();
      output = page.locator(".device-panel output");
      visits = 0;
    }
    visits++;
    await page.goto(
      (process.env.STUDIO_ORIGIN ?? "http://127.0.0.1:3019") + "/?id=" + id,
    );
    await page
      .locator('.viewport[data-status="ready"]')
      .waitFor({ timeout: 60000 });
  }
  async function download(name) {
    const pending = page.waitForEvent("download");
    await button(name).click();
    return readFileSync(await (await pending).path());
  }
  async function visual(expected) {
    const bytes = await download("Save posed GLB");
    assert.equal(bytes.readUInt32LE(0), 0x46546c67);
    assert.equal(bytes.readUInt32LE(8), bytes.length);
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    for (const name of expected)
      assert(
        doc.nodes.some((n) => n.name === name),
        name,
      );
    return doc;
  }
  await page.goto(
    (process.env.STUDIO_ORIGIN ?? "http://127.0.0.1:3019") +
      "/?category=electronics&reuse=extended",
  );
  await page.getByRole("link", { name: "Review shortlisted devices" }).click();
  await page
    .getByRole("link", { name: "All extended models 2", exact: true })
    .waitFor();
  await visit("card_terminal");
  const control = (name) =>
    page.locator(".device-panel").getByRole("button", { name, exact: true });
  for (const key of ["4", "2", "OK"]) await control(key).click();
  assert.equal(await output.innerText(), "Paid 0.42");
  await page.getByLabel("Electronics visual review").waitFor();
  await control("Reset device").click();
  assert.equal(await output.innerText(), "0.00");
  for (const [id, controls, members] of [
    [
      "vesper_coffee_press",
      ["Press", "Basket"],
      ["basket_wall", "piston", "pull"],
    ],
    ["bramble_coffee_doser", ["Lid", "Dose"], ["pull", "cover", "shutter"]],
    [
      "gable_roadside_mailbox",
      ["Door", "Flag"],
      ["grip", "pennant", "brow", "vault"],
    ],
    [
      "rowan_ironing_station",
      ["Board", "Rest"],
      ["cover", "pull", "rail_1", "stop"],
    ],
    [
      "rainier_umbrella_stand",
      ["Lift", "Tray"],
      ["ring_1", "crossbar", "pull", "rod"],
    ],
    [
      "alder_hook_rail",
      ["Left", "Middle", "Right"],
      ["right_cuff", "left_elbow", "middle_button", "rail"],
    ],
    [
      "bracken_reflection_shield",
      ["Left", "Right"],
      ["left_grip", "right_rubber", "fixed_wedge_3", "right_leaf_1"],
    ],
    [
      "dapple_soil_blocker",
      ["Press", "Mold"],
      ["palm", "ram_0", "face_1", "web_2", "grip"],
    ],
    [
      "loam_soil_sieve",
      ["Screen", "Pan"],
      ["warp_0", "weft_24", "pull", "tray", "bar"],
    ],
    ["sora_swivel_salt_cellar", ["Lid"], ["lid", "pull", "crock"]],
    ["finch_wire_egg_slicer", ["Bow"], ["wire_8", "paddle", "nest_5_2"]],
    ["pipit_cherry_pitter", ["Punch", "Tray"], ["tray_floor", "pin", "seat"]],
  ]) {
    await visit(id + "&sort=latest");
    for (const name of controls)
      await page.getByRole("slider", { name, exact: true }).press("End");
    await visual(members);
    await page.locator(".joints .reset").click();
    for (const name of controls)
      assert.equal(
        await page.getByRole("slider", { name, exact: true }).inputValue(),
        "0",
      );
  }
  await visit("arden_countertop_pasta_roller&sort=latest");
  const crank = page.getByRole("slider", { name: "Roller crank", exact: true });
  await crank.press("PageUp");
  const pose = unzipSync(await download("Save image and state"));
  const rolls = JSON.parse(strFromU8(pose["observation.json"])).fractions;
  assert(rolls.crank > 0 && rolls.crank < 1);
  assert.equal(rolls.crank, rolls.idler);
  await visual(["handle", "crank_drum", "idler_drum"]);
  await visit("porter_key_cabinet&sort=latest");
  const door = page.getByRole("slider", { name: "Door", exact: true });
  await door.press("End");
  assert.equal(await door.inputValue(), "0");
  for (const k of ["3", "1", "4", "Open / close", "Lock"])
    await control(k).click();
  assert.equal(await output.innerText(), "OPEN");
  assert.equal(await door.inputValue(), "100");
  await visual(["hook_1", "rail_1", "pull", "catch"]);
  await door.press("Home");
  await control("Lock").click();
  assert.equal(await output.innerText(), "LOCKED");
  await visit("gull_hanging_scale&sort=latest");
  const hook = page.getByRole("slider", { name: "Hook", exact: true });
  await control("Power").click();
  await hook.press("End");
  assert.equal(await output.innerText(), "5.00 kg");
  await control("Hold").click();
  await hook.press("Home");
  assert.equal(await output.innerText(), "H 5.00 kg");
  await control("Hold").click();
  assert.equal(await output.innerText(), "0.00 kg");
  await visit("morrow_wall_calendar&sort=latest");
  for (const [name, second, last] of [
    ["Month", "FEB", "DEC"],
    ["Date", "2", "31"],
    ["Weekday", "TUE", "SUN"],
  ]) {
    const slide = page.getByRole("slider", { name, exact: true });
    await slide.press("ArrowRight");
    assert.equal(await slide.getAttribute("aria-valuetext"), second);
    await slide.press("End");
    assert.equal(await slide.getAttribute("aria-valuetext"), last);
  }
  await visual(["month_tab", "date_edge_0", "weekday_bar_1", "date_tile_30"]);
  await visit("plover_turnstile&sort=latest");
  await control("Push through").click();
  assert.equal(await output.innerText(), "000");
  await control("Admit").click();
  await page.getByRole("slider", { name: "Rotor", exact: true }).press("End");
  await page.waitForFunction(
    () => document.querySelector(".device-panel output")?.textContent === "001",
  );
  await visual(["comb_0", "drum", "rail_2_2", "sleeve_1_3"]);
  await visit("puff_pressure_trainer&sort=latest");
  const piston = page.getByRole("slider", { name: "Stroke", exact: true });
  await piston.press("End");
  assert.equal(await output.innerText(), "11.6 kPa");
  await piston.press("Home");
  await piston.press("End");
  assert.equal(await output.innerText(), "23.3 kPa");
  await visual(["palm", "plunger", "line", "receiver"]);
  await control("Vent").click();
  assert.equal(await output.innerText(), "0.0 kPa");
  await visit("lyra_slide_viewer&sort=latest");
  await control("Power").click();
  await control("Right").click();
  assert.equal(await output.innerText(), "2 / 75%");
  await page
    .getByRole("slider", { name: "Carriage", exact: true })
    .press("End");
  assert.equal(await output.innerText(), "4 / 75%");
  await visual(["spectrum_3", "bezel", "lens", "tip", "truck"]);
  await visit("cinder_bell_kiln&sort=latest");
  await control("Run / stop").click();
  await control("Lift / lower").click();
  assert.equal(await output.innerText(), "WARM");
  await control("Run / stop").click();
  await control("Lift / lower").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["shelf", "jacket", "strap_0", "handle", "coil_3"]);
  await visit("ibis_gate_timer&sort=latest");
  await control("Release / stop").click();
  await page.waitForFunction(
    () =>
      Number(document.querySelector(".device-panel output")?.innerText) >= 2,
  );
  await control("Release / stop").click();
  await control("Clear").click();
  assert.equal(await output.innerText(), "0");
  await visual(["bob", "stem", "eye", "pulse"]);
  await visit("milpa_tortilla_press&sort=latest");
  await control("Lift / press").click();
  await control("Open / close").click();
  await control("Lift / press").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["rim", "plate", "heel", "handle", "lift", "knuckle"]);
  await control("Open / close").click();
  await control("Lift / press").click();
  assert.equal(await output.innerText(), "PRESSED");
  await visit("sencha_tea_steeper&sort=latest");
  await control("Lift / lower").click();
  await control("Serve / return").click();
  assert.equal(await output.innerText(), "2:00");
  await visual(["mesh", "arm", "grip", "cup_body"]);
  await control("Lift / lower").click();
  await control("Serve / return").click();
  assert.equal(await output.innerText(), "OUT");
  await visit("atlas_aperture_wheel&sort=latest");
  const dial = page.getByRole("slider", { name: "Dial", exact: true });
  for (const diameter of [8, 14, 20, 26, 32, 40]) {
    assert.equal(await dial.getAttribute("aria-valuetext"), diameter + " mm");
    if (diameter < 40) await dial.press("ArrowRight");
  }
  await visual(["wheel", "rim_5", "coin", "knob"]);
  await visit("flicker_timecode_slate&sort=latest");
  await control("FPS").click();
  assert.equal(await output.innerText(), "25 FPS");
  await control("Run / stop").click();
  await control("Open / clap").click();
  await visual(["clapper", "stripe_1_3_0", "pin", "stop", "lamp"]);
  await control("Open / clap").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await control("Zero").click();
  assert.equal(await output.innerText(), "00:00:00:00");
  await visit("fresno_panel_light&sort=latest");
  await control("Power").click();
  await control("Tone").click();
  await control("Level").click();
  assert.equal(await output.innerText(), "COOL 100%");
  for (const name of ["Left", "Top", "Bottom", "Right"])
    await page.getByRole("slider", { name, exact: true }).press("End");
  await visual(["panel", "flag_bottom", "flag_top", "left_tab", "right_tab"]);
  await visit("swift_arc_camera&sort=latest");
  const sweep = page.getByRole("slider", { name: "Sweep", exact: true });
  await sweep.press("End");
  await control("Store A").click();
  await sweep.press("Home");
  await control("Store B").click();
  await control("Go").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Stop").click();
  await visual(["weight", "plate", "sensor", "barrel", "wheel"]);
  await visit("turner_counter_scanner&sort=latest");
  await control("Read").click();
  assert.equal(await output.innerText(), "0");
  await control("Swing card").click();
  await control("Read").click();
  await page.waitForFunction(
    () => document.querySelector(".device-panel output")?.innerText === "1",
  );
  await control("Read").click();
  assert.equal(await output.innerText(), "1");
  await visual(["grip", "beam", "target", "sample", "hub"]);
  await visit("ducat_change_trainer&sort=latest");
  await control("25 cents").click();
  await control("5 cents").click();
  assert.equal(await output.innerText(), "30 CENTS");
  await visual(["five_rail", "ten_example", "quarter_coin", "quarter_tab"]);
  await visit("larch_parcel_gauge&sort=latest");
  await page.getByRole("slider", { name: "Height", exact: true }).press("End");
  await control("Hold").click();
  await page.getByRole("slider", { name: "Width", exact: true }).press("End");
  assert.equal(await output.innerText(), "H 400x300x320");
  await control("Volume").click();
  assert.equal(await output.innerText(), "H 38.40 L");
  await visual(["right_pad", "front_pad", "top_grip", "ruler_z"]);
  await visit("selvedge_folding_board&sort=latest");
  await control("Left wing").click();
  await control("Hem").click();
  assert.equal(await output.innerText(), "RETURN LEFT");
  await control("Left wing").click();
  await control("Hem").click();
  assert.equal(await output.innerText(), "RETURN HEM");
  await visual(["left_grip", "right_eye_1", "core", "hem_rail_0"]);
  await visit("vireo_service_call&sort=latest");
  await control("Call").click();
  assert.equal(await output.innerText(), "HELP");
  await visual(["plunger", "flag", "return_pad", "pilot"]);
  await control("Acknowledge").click();
  assert.equal(await output.innerText(), "READY");
  await visit("vellum_tracing_board&sort=latest");
  await control("Power").click();
  await control("Right clip").click();
  await control("Back 10 mm").click();
  assert.equal(await output.innerText(), "75% 10 MM");
  await visual(["blade", "diffuser", "right_pad", "grip_0"]);
  await visit("secant_angle_rule&sort=latest");
  await page.getByRole("slider", { name: "Angle", exact: true }).press("End");
  await control("Miter").click();
  assert.equal(await output.innerText(), "M 0.0°");
  await control("Hold").click();
  await page.getByRole("slider", { name: "Angle", exact: true }).press("Home");
  assert.equal(await output.innerText(), "H M 0.0°");
  await control("Hold").click();
  assert.equal(await output.innerText(), "M 90.0°");
  await visual(["straightedge", "fence", "stud", "miter_key"]);
  await visit("sienna_pigment_fan&sort=latest");
  await control("Fan all").click();
  assert.equal(await output.innerText(), "24 CHIPS");
  await control("Pine").click();
  assert.equal(await output.innerText(), "4 / 5 AT STOP");
  await visual(["pine_card", "umber_chip_3", "ochre_tab", "madder_chip_0"]);
  await visit("mavis_braille_cell&sort=latest");
  for (const n of "2456") await control("Dot " + n).click();
  assert.equal(await output.innerText(), "w 2456");
  await visual(["dot_2_stem", "dot_3_dome", "next_cap", "display"]);
  await control("Next letter").click();
  assert.equal(await output.innerText(), "x 1346");
  await visit("rally_knockdown_game&sort=latest");
  await control("Center").click();
  await control("Far right").click();
  assert.equal(await output.innerText(), "7 / 15");
  await visual(["target_3_disk", "target_5_pad", "target_2_center"]);
  await control("Reset device").click();
  assert.equal(await output.innerText(), "0 / 15");
  await visit("sirocco_wall_register&sort=latest");
  await page.getByRole("slider", { name: "Vane 2", exact: true }).press("End");
  assert.equal(await output.innerText(), "21.5°");
  await control("Open").click();
  await page.waitForFunction(
    () => document.querySelector(".device-panel output")?.innerText === "86.0°",
  );
  await visual(["vane_3_tab", "vane_4_airfoil", "open_key", "crown"]);
  await visit("tundra_boot_dryer&sort=latest");
  await control("Left timer").click();
  await control("Right timer").click();
  await page.getByRole("slider", { name: "Left", exact: true }).press("End");
  assert.equal(await output.innerText(), "L -- R 30");
  await visual(["left_tube", "left_toe", "right_sleeve", "west_cap"]);
  await visit("otter_pet_passage&sort=latest");
  await control("Treadle").click();
  await page.waitForFunction(
    () => document.querySelector(".device-panel output")?.innerText === "OPEN",
  );
  await visual(["left_glass", "right_pull", "tread_4", "stripe"]);
  await control("Treadle").click();
  await page.waitForFunction(
    () =>
      document.querySelector(".device-panel output")?.innerText === "CLOSED",
  );
  await visit("tangelo_citrus_juicer&sort=latest");
  await control("Reverse").click();
  await control("Run / stop").click();
  assert.equal(await output.innerText(), "45 RPM REV");
  await control("Run / stop").click();
  await control("Tip spout").click();
  await visual(["cone", "sweeper_1", "lip", "gutter"]);
  await visit("russet_roller_toaster&sort=latest");
  await control("Run / stop").click();
  await control("Heat").click();
  assert.equal(await output.innerText(), "HOT 6");
  await control("Crumb pan").click();
  assert.equal(await output.innerText(), "PAN OPEN");
  await visual(["feed_0_roll", "feed_10_stripe", "pan", "element"]);
  await visit("chirp_pickup_pager&sort=latest");
  await control("Check out / return").click();
  await control("Call").click();
  assert.equal(await output.innerText(), "CALL 17");
  await visual(["whip", "lens", "face", "contact_0"]);
  await control("Check out / return").click();
  assert.equal(await output.innerText(), "DOCK");
  await visit("dulce_syrup_station&sort=latest");
  await control("Cocoa").click();
  await control("Slide cup").click();
  await control("Vanilla").click();
  assert.equal(await output.innerText(), "25 ML");
  await visual(["cocoa_nozzle", "vanilla_pad", "graduate", "level_9"]);
  await visit("clover_steam_trainer&sort=latest");
  await control("Move wand").click();
  await control("Turn valve").click();
  await page.waitForFunction(
    () =>
      parseFloat(document.querySelector(".device-panel output")?.innerText) >
      21,
  );
  await control("Move wand").click();
  const cloverReading = await output.innerText();
  await page.waitForTimeout(300);
  assert.equal(await output.innerText(), cloverReading);
  await visual(["tip", "pitcher", "knob", "gland"]);
  await visit("largo_reel_deck&sort=latest");
  await control("Fast forward").click();
  await page.waitForFunction(
    () =>
      Number(document.querySelector(".device-panel output")?.textContent) > 0,
  );
  await control("Stop").click();
  assert(Number(await output.innerText()) > 0);
  await visual(["feed_tab", "takeup_lip", "shield", "rewind_key"]);
  await control("Rewind").click();
  await page.waitForFunction(
    () => document.querySelector(".device-panel output")?.textContent === "000",
  );
  await visit("linnet_conference_mic&sort=latest");
  await control("Talk / mute").click();
  assert.match(await output.innerText(), /^ON /);
  await control("Aim across").click();
  assert.equal(await output.innerText(), "OFF");
  await visual(["swan", "grille_2", "cue", "paddle"]);
  await visit("estuary_monitor_router&sort=latest");
  await control("Route").click();
  await control("Trim").click();
  assert.equal(await output.innerText(), "B 25");
  await control("Mute").click();
  assert.equal(await output.innerText(), "B CUT");
  await visual(["bus_ring", "gain_ring", "key", "pointer"]);
  await visit("lagoon_record_cleaner&sort=latest");
  await control("Run").click();
  assert.equal(await output.innerText(), "OPEN");
  await control("Set brush").click();
  await control("Run").click();
  await page.waitForFunction(
    () =>
      parseInt(document.querySelector(".device-panel output")?.textContent) > 0,
  );
  await control("Stop").click();
  assert.equal(await output.innerText(), "HOLD");
  await visual(["thumb", "record", "land_2", "stripe"]);
  await visit("cress_irrigation_timer&sort=latest");
  await control("Seconds").click();
  assert.equal(await output.innerText(), "20 SEC");
  await control("Run / close").click();
  assert.match(await output.innerText(), / RUN$/);
  await visual(["socket", "tail", "wing", "time_cap"]);
  await control("Run / close").click();
  assert.equal(await output.innerText(), "20 SEC");
  await visit("sorrel_nursery_light&sort=latest");
  await control("Light").click();
  assert.match(await output.innerText(), /^ON /);
  await control("Adjust height").click();
  await control("Move tray").click();
  assert.equal(await output.innerText(), "OUT");
  await visual(["cup_0", "cup_5", "column", "hood", "diffuser"]);
  await visit("nimbus_rain_gauge&sort=latest");
  await control("Tip").click();
  assert.equal(await output.innerText(), "1 TIP");
  await visual(["partition", "east_ramp", "edge_1", "collector"]);
  await control("Zero").click();
  assert.equal(await output.innerText(), "0 TIPS");
  await visit("ginkgo_time_recorder&sort=latest");
  await control("Slide card").click();
  assert.equal(await output.innerText(), "STAFF 15");
  await control("Clock in").click();
  await control("Slide card").click();
  await control("Clock out").click();
  assert.match(await output.innerText(), /^IN /);
  await control("Slide card").click();
  await control("Clock out").click();
  assert.match(await output.innerText(), /^OUT /);
  await visual(["short", "long", "clip", "arrive_key"]);
  await visit("whittle_pencil_sharpener&sort=latest");
  await control("Feed pencil").click();
  assert.equal(await output.innerText(), "RUN");
  await control("Move drawer").click();
  assert.equal(await output.innerText(), "DRAWER OPEN");
  await visual(["chuck", "dot_0", "barrel", "pull"]);
  await visit("marten_rotary_index&sort=latest");
  await control("Previous card").click();
  assert.equal(await output.innerText(), "CARD 8");
  await visual(["folio_7_card", "folio_7_g", "barrel", "wheel_0"]);
  await control("Next card").click();
  assert.equal(await output.innerText(), "CARD 1");
  await visit("quill_spine_binder&sort=latest");
  await control("Seat or lift").click();
  await control("Clamp").click();
  await control("Bind").click();
  assert.match(await output.innerText(), /^HEAT/);
  await control("Stop").click();
  assert.equal(await output.innerText(), "READY");
  await visual(["cover", "board", "binding", "clamp", "handle", "lip"]);
  await visit("rosin_transcription_pedals&sort=latest");
  await control("Forward 5 s").click();
  assert.equal(await output.innerText(), "00:05");
  await control("Back 5 s").click();
  assert.equal(await output.innerText(), "00:00");
  await visit("basil_rotary_phone&sort=latest");
  await control("Lift or hang up").click();
  await control("Dial 4").click();
  await output.filter({ hasText: /^4$/ }).waitFor();
  assert.equal(await output.innerText(), "4");
  await visual(["grip", "ring_1", "bell_0", "mouth_1"]);
  await control("Lift or hang up").click();
  assert.equal(await output.innerText(), "ON HOOK");
  await visit("ember_clamp_meter&sort=latest");
  await control("Range").click();
  await control("Hold").click();
  await control("Open or close").click();
  assert.equal(await output.innerText(), "H 2.18 A");
  await visual(["moving", "trigger", "lever", "pointer"]);
  await control("Hold").click();
  assert.equal(await output.innerText(), "OPEN");
  await visit("barlow_thickness_gauge&sort=latest");
  await control("Lift").click();
  assert.equal(await output.innerText(), "20.00 mm");
  await visual(["stem", "tip", "pointer", "tail"]);
  await control("Release").click();
  await output.filter({ hasText: /^0\.00 mm$/ }).waitFor();
  await visit("cobalt_logic_trainer&sort=latest");
  for (const k of ["Seat or lift", "Lock or release", "Input B", "Input A"])
    await control(k).click();
  assert.equal(await output.innerText(), "1&1=1");
  await visual(["chip", "pin_0_3", "arm", "knob", "left_key", "right_key"]);
  await control("Lock or release").click();
  assert.equal(await output.innerText(), "LOCK");
  await visit("elver_bench_extractor&sort=latest");
  await control("Speed").click();
  await control("Run or stop").click();
  assert.equal(await output.innerText(), "RUN 60");
  await control("Lift filter").click();
  assert.equal(await output.innerText(), "FILTER");
  await visual(["scoop_12", "disc_0", "lift", "pleat_18"]);
  await visit("keel_board_carrier&sort=latest");
  await control("Flip").click();
  await control("Brake").click();
  assert.equal(await output.innerText(), "LOCK SOLDER");
  await visual(["wheel", "chip_0", "bead_0_0_0", "slide"]);
  await visit("marlin_parking_meter&sort=latest");
  await control("Insert token").click();
  await control("Wind").click();
  assert.match(await output.innerText(), /1[0-5] MIN/);
  await visual(["token", "grip", "hand", "line"]);
  await control("Reset device").click();
  assert.equal(await output.innerText(), "EXPIRED");
  await visit("koa_wheel_stand&sort=latest");
  await control("Near probe").click();
  assert.equal(await output.innerText(), "2.3 / 18.7 mm");
  await control("Far probe").click();
  await visual(["rim", "marker", "spoke_12", "near_tip", "far_tip"]);
  await visit("cicada_crossing_button&sort=latest");
  await control("Request").click();
  assert.match(await output.innerText(), /^WAIT/);
  await output.filter({ hasText: /^WALK/ }).waitFor();
  await visual(["cone", "nub_7_0", "arrow"]);
  await control("Reset device").click();
  assert.equal(await output.innerText(), "STOP");
  await visit("pennant_gate_sign&sort=latest");
  await control("Next gate").click();
  await control("Next status").click();
  assert.equal(await output.innerText(), "2 OPEN");
  await visual(["gate_face_1", "phase_face_1", "gate_wheel", "phase_wheel"]);
  await visit("fjord_parking_hoop&sort=latest");
  await control("Move").click();
  await output.filter({ hasText: /^OPEN$/ }).waitFor();
  await visual(["sign", "bow", "leg_1", "cross"]);
  await control("Move").click();
  assert.equal(await output.innerText(), "UP");
  await visit("violet_fabric_shaver&sort=latest");
  await control("Power").click();
  assert.equal(await output.innerText(), "SHAVING");
  await control("Lint cup").click();
  assert.equal(await output.innerText(), "CUP OUT");
  await visual(["tab", "pan", "knife_1", "foil"]);
  await visit("calder_front_loader&sort=latest");
  await control("Door").click();
  await control("Drawer").click();
  await visual(["basket", "glass", "front", "divider_1"]);
  await control("Door").click();
  assert.equal(await output.innerText(), "DRAWER");
  await control("Drawer").click();
  await control("Run or pause").click();
  assert.match(await output.innerText(), /^WASH /);
  await control("Run or pause").click();
  assert.equal(await output.innerText(), "PAUSE");
  await visit("balsa_trouser_hanger&sort=latest");
  await control("Left clip").click();
  await control("Swivel").click();
  assert.equal(await output.innerText(), "LEFT 90°");
  await visual(["wire", "tip", "left_leaf", "left_push"]);
  await visit("haze_dehumidifier&sort=latest");
  await control("Target").click();
  await control("Dry").click();
  await control("Pull tank").click();
  assert.equal(await output.innerText(), "EMPTY");
  await visual(["vane", "side_0", "handle", "bottom"]);
  await visit("lupin_shoe_tree&sort=latest");
  await control("Near toe").click();
  await control("Heel").click();
  assert.equal(await output.innerText(), "316.0 × 105.6 mm");
  await visual(["near_wood", "heel_wood", "slider_0", "handle"]);
  await visit("calyx_food_dehydrator&sort=latest");
  await control("Time").click();
  assert.equal(await output.innerText(), "6:00");
  await control("Dry or pause").click();
  await control("Upper tray").click();
  await control("Lower tray").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["upper_rim", "lower_rim", "upper_grip", "lower_grip"]);
  await visit("sorbet_gelato_freezer&sort=latest");
  await control("Recipe").click();
  assert.equal(await output.innerText(), "FIRM");
  await control("Churn or pause").click();
  await control("Lift lid").click();
  await control("Index").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["lid", "rib_0_0", "edge_1", "pull"]);
  await visit("hopfen_crown_capper&sort=latest");
  await control("Press lever").click();
  assert.equal(await output.innerText(), "PRESSED");
  await visual(["bell", "crown", "grip", "sled"]);
  await control("Release").click();
  assert.equal(await output.innerText(), "CAPPED");
  await control("Bottle sled").click();
  assert.equal(await output.innerText(), "OUT");
  await visit("sloe_fruit_refractometer&sort=latest");
  for (const k of [
    "Shade",
    "Sample",
    "Shade",
    "Zero",
    "Shade",
    "Sample",
    "Shade",
    "Read",
  ])
    await control(k).click();
  assert.equal(await output.innerText(), "12.3");
  await control("Shade").click();
  await visual(["prism", "shutter", "tare_key", "hinge_1"]);
  await visit("zinnia_reflow_plate&sort=latest");
  for (const key of ["Left fence", "Right fence", "Profile", "Run or stop"])
    await control(key).click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Run or stop").click();
  assert.equal(await output.innerText(), "B 22");
  await visual(["tile", "right_fence", "left_fence", "knob"]);
  await visit("lode_desoldering_pump&sort=latest");
  await control("Cock").click();
  assert.equal(await output.innerText(), "LATCHED");
  await visual(["button", "tip", "shaft", "release"]);
  await control("Trigger").click();
  await page.getByText("STROKES 1", { exact: true }).waitFor({ timeout: 5000 });
  await visit("joule_electronic_load&sort=latest");
  for (const key of ["Source", "Current", "Load"]) await control(key).click();
  assert.equal(await output.innerText(), "5.0 W");
  await control("Current").click();
  assert.equal(await output.innerText(), "7.5 W");
  await control("Load").click();
  await visual(["blade_2", "rotor", "ring_3", "pointer"]);
  await visit("spar_lead_former&sort=latest");
  await control("Left bend").click();
  await control("Right bend").click();
  assert.equal(await output.innerText(), "26 mm");
  await control("Keeper").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["west_wire", "east_wire", "bar", "ceramic"]);
  await visit("iota_component_counter&sort=latest");
  for (let i = 0; i < 3; i++) await control("Step").click();
  assert.equal(await output.innerText(), "2 / 3");
  await visual(["tape", "package_0", "vacant_2", "lens"]);
  await control("Home").click();
  assert.equal(await output.innerText(), "0 / 0");
  await visit("tide_aquarium_feeder&sort=latest");
  for (const key of ["Fit rim", "Portions", "Feed or pause"])
    await control(key).click();
  await control("Feed or pause").click();
  assert.equal(await output.innerText(), "PAUSE");
  await visual(["lip_0", "bin", "pull", "spindle"]);
  await visit("kelp_canister_filter&sort=latest");
  for (const key of ["Prime", "Prime", "Pump"]) await control(key).click();
  assert.equal(await output.getAttribute("data-running"), "true");
  for (const key of ["Inlet", "Outlet", "Service"]) await control(key).click();
  assert.equal(await output.innerText(), "OUT");
  await visual(["cassette", "pleat_1", "push", "outlet_handle"]);
  await visit("shoal_float_valve&sort=latest");
  await control("Lower float").click();
  assert.equal(await output.innerText(), "400 mL LOW");
  await visual(["cup_0", "float", "arm", "equator"]);
  await control("Refill or pause").click();
  await control("Raise float").click();
  assert.equal(await output.innerText(), "FULL");
  await visit("mako_magnetic_scraper&sort=latest");
  await control("Couple or release").click();
  await control("Sweep").click();
  assert.equal(await output.innerText(), "GAP 200 mm");
  await visual(["pane", "grip", "keeper", "blade_0"]);
  await control("Align").click();
  await control("Couple or release").click();
  assert.equal(await output.innerText(), "PAIRED 0 mm");
  await visit("reef_dosing_pump&sort=latest");
  await control("Volume").click();
  assert.equal(await output.innerText(), "10 mL");
  await control("Dose or pause").click();
  await control("Shield").click();
  assert.equal(await output.innerText(), "OPEN");
  await control("Index").click();
  await visual(["tube", "roller_1", "grip", "window"]);
  await visit("solstice_room_thermostat&sort=latest");
  await control("Warmer").click();
  assert.equal(await output.innerText(), "OFF 21/17");
  await control("Mode").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Mode").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["ring", "power", "screen", "index"]);
  await visit("boreal_sectional_radiator&sort=latest");
  await control("Wind").click();
  assert.equal(await output.innerText(), "0W 15m");
  await control("Bank B").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Cancel").click();
  assert.equal(await output.innerText(), "WIND");
  await visual(["boost_switch", "low_switch", "knurl", "manifold_1"]);
  await visit("cirrus_air_diffuser&sort=latest");
  await control("Damper").click();
  await control("Cone").click();
  assert.equal(await output.innerText(), "OPEN 7%");
  await visual(["cone", "lever", "valve", "duct"]);
  await visit("mistral_table_humidifier&sort=latest");
  await control("Hood").click();
  await control("Refill").click();
  assert.equal(await output.innerText(), "OPEN 100%");
  await control("Hood").click();
  await control("Mist").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Hood").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["bob", "hood", "bowl", "wafer"]);
  await visit("tamarack_wood_stove&sort=latest");
  await control("Catch").click();
  await control("Fire door").click();
  await control("Draft").click();
  await control("Ash pan").click();
  assert.equal(await output.innerText(), "OPEN 50% PAN");
  await visual(["pan", "catch", "shutter", "pane", "knob"]);
  await visit("argent_photo_enlarger&sort=latest");
  await control("Focus").click();
  await control("Focus").click();
  assert.equal(await output.innerText(), "5s OK");
  await control("Expose or stop").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Carrier").click();
  assert.equal(await output.innerText(), "CHECK");
  await visual(["carrier", "knurl", "timer_key", "light_key", "field"]);
  await visit("sepia_print_rocker&sort=latest");
  await control("Strokes").click();
  assert.equal(await output.innerText(), "8X");
  await control("Rock or pause").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Tip").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["tray", "ridge_4", "drive_key", "indicator_1"]);
  await visit("lucida_contact_frame&sort=latest");
  await control("Right clip").click();
  await control("Right leaf").click();
  assert.equal(await output.innerText(), "HELD / OPEN");
  await visual(["glass", "right_pad", "left_leaf", "right_tongue"]);
  await visit("halide_spiral_tank&sort=latest");
  await control("Agitate or stop").click();
  await page.waitForFunction(
    () =>
      document.querySelector(".device-panel output")?.textContent === "1 HALF",
  );
  await control("Cover").click();
  assert.equal(await output.innerText(), "OPEN");
  await visual(["spiral_0", "spiral_1", "ring", "cap"]);
  await visit("dorian_densitometer&sort=latest");
  await control("Step").click();
  await control("Head").click();
  await control("Measure").click();
  assert.equal(await output.innerText(), "0.20");
  await control("Set reference").click();
  assert.equal(await output.innerText(), "0.00");
  await visual(["rotor", "glass", "sample_1", "zero_key", "read_key"]);
  await visit("pace_cycle_inflator&sort=latest");
  await control("Target").click();
  await control("Chuck").click();
  assert.equal(await output.innerText(), "0/55");
  await control("Inflate or stop").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Chuck").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["thumb", "chuck", "bleed_key", "screen"]);
  await visit("lark_cycle_bell&sort=latest");
  await control("Fit bar").click();
  await control("Strike").click();
  await page.waitForFunction(
    () =>
      document.querySelector(".device-panel output")?.textContent ===
      "27 mm / 1",
  );
  await visual(["dome", "jaw", "paddle", "knock"]);
  await visit("spica_spoke_gauge&sort=latest");
  await control("Squeeze").click();
  await control("Hold reading").click();
  await control("Release").click();
  assert.equal(await output.innerText(), "HOLD 5.15 mm");
  await visual(["roller", "handle", "pointer", "scale"]);
  await visit("altair_dynamo_light&sort=latest");
  await control("Switch").click();
  await control("Dip").click();
  await control("Roll").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Brake").click();
  assert.equal(await output.innerText(), "READY 15°");
  await visual(["lens", "rim", "roller", "stripe", "switch"]);
  await visit("orion_hand_cycle&sort=latest");
  await control("Drag").click();
  await control("Cadence").click();
  await control("Push").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Brake").click();
  assert.equal(await output.innerText(), "0 RPM");
  await visual(["arm_0", "arm_1", "pod", "slider", "grip_0"]);
  await visit("badger_boot_cleaner&sort=latest");
  await control("Start / stop").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Open / close").click();
  assert.equal(await output.innerText(), "TRAY OPEN");
  await control("Start / stop").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["tufts", "pull", "pedal", "pan"]);
  await visit("mica_jewelry_cleaner&sort=latest");
  await control("Open / close").click();
  await control("Lift / lower").click();
  await control("Open / close").click();
  assert.equal(await output.innerText(), "LIFTED");
  await visual(["window", "wire_0", "grip_1", "frame_0"]);
  await control("Lift / lower").click();
  await control("Open / close").click();
  await control("Run / stop").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await control("Open / close").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visit("aspen_towel_warmer&sort=latest");
  for (const name of ["Lower", "Middle", "Upper"]) {
    await page.getByRole("slider", { name, exact: true }).press("End");
  }
  await control("Time").click();
  await control("Heat").click();
  assert.equal(await output.innerText(), "HI 30:00");
  await control("Power").click();
  assert.equal(await output.getAttribute("data-running"), "true");
  await visual(["upper_shaft", "lower_grip", "middle_end"]);
  await control("Power").click();
  assert.equal(await output.innerText(), "OFF");
  await visit("cove_entry_intercom&sort=latest");
  await control("Privacy").click();
  assert.equal(await output.innerText(), "PRIVATE");
  await control("Call").click();
  await page.getByText("VOICE", { exact: true }).waitFor({ timeout: 6000 });
  await control("Mic").click();
  assert.equal(await output.innerText(), "MUTED");
  await control("End call").click();
  await visual(["shield", "call_cap", "finger"]);
  await visit("brook_paw_fountain&sort=latest");
  await control("Tap").click();
  await page.getByText("21 mL", { exact: true }).waitFor({ timeout: 6000 });
  await control("Hold down").click();
  await control("Release").click();
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["pad", "tap", "basin"]);
  await visit("mallow_pet_feeder&sort=latest");
  await control("Open / close").click();
  await control("Next bowl").click();
  assert.equal(await output.innerText(), "OPEN");
  await control("Open / close").click();
  await control("Next bowl").click();
  await page.getByText("BOWL 2", { exact: true }).waitFor({ timeout: 6000 });
  await visual(["cover", "bowl_1", "tray"]);
  await visit("pinion_angle_plate&sort=latest");
  const plateTilt = page.getByRole("slider", { name: "Tilt", exact: true });
  await control("Power").click();
  await plateTilt.press("End");
  await control("Relative").click();
  await plateTilt.press("Home");
  assert.equal(await output.innerText(), "Δ -90.0°");
  await control("Hold").click();
  await plateTilt.press("End");
  assert.equal(await output.innerText(), "H Δ -90.0°");
  await visual(["pointer", "table", "handle", "rotor"]);
  await visit("tern_impulse_sealer&sort=latest");
  await control("Open / close").click();
  await control("Go / stop").click();
  assert.equal(await output.innerText(), "OPEN");
  const arm = page.getByRole("slider", { name: "Arm", exact: true });
  await arm.press("Home");
  await control("Go / stop").click();
  await arm.press("End");
  assert.equal(await output.getAttribute("data-running"), "false");
  await visual(["grip", "beam", "ribbon", "bar"]);
  await arm.press("Home");
  await control("Go / stop").click();
  await page.getByText("DONE", { exact: true }).waitFor({ timeout: 8000 });
  await visit("gale_cup_anemometer&sort=latest");
  await control("Power").click();
  await control("Wind").click();
  await page.waitForFunction(
    () =>
      Number(document.querySelector('input[aria-label="Rotor"]')?.value) > 0,
  );
  await control("Hold").click();
  await control("Wind").click();
  await control("Units").click();
  assert.equal(await output.innerText(), "H 3.6 km/h");
  await control("Hold").click();
  assert.equal(await output.innerText(), "9.0 km/h");
  await control("Power").click();
  await visual(["cup_0", "cup_3", "hub", "rod_2"]);
  await visit("kite_response_console&sort=latest");
  await control("Amber").click();
  await control("Blue").click();
  assert.equal(await output.innerText(), "Amber");
  await visual(["arrow", "red_cap", "blue_cap", "amber_cap"]);
  await control("Clear").click();
  assert.equal(await output.innerText(), "Ready");
  await visit("bower_inspection_scope&sort=latest");
  await control("Power").click();
  const focus = page.getByRole("slider", { name: "Focus", exact: true });
  await focus.press("End");
  assert.equal(await output.innerText(), "RAISE");
  for (let i = 0; i < 25; i++) await focus.press("ArrowLeft");
  assert.equal(await output.innerText(), "BARS");
  await control("Hold").click();
  await page.getByRole("slider", { name: "Scan", exact: true }).press("End");
  assert.equal(await output.innerText(), "H BARS");
  await control("Hold").click();
  assert.equal(await output.innerText(), "CROSS");
  await visual(["glass_slide", "barrel", "cross_a", "tab"]);
  await visit("strait_twin_throttle&sort=latest");
  await page.getByRole("slider", { name: "Port", exact: true }).press("End");
  await control("Starboard +10%").click();
  assert.equal(await output.innerText(), "100 | 10");
  await control("Sync").click();
  assert.equal(await output.innerText(), "100 | 100");
  await visual(["port_blade", "starboard_grip", "match_cap"]);
  await control("Idle").click();
  assert.equal(await output.innerText(), "0 | 0");
  await visit("relay_parcel_hatch&sort=latest");
  await control("Raise front").click();
  await page.getByText("F OPEN", { exact: true }).waitFor({ timeout: 6000 });
  await control("Raise rear").click();
  assert.equal(await output.innerText(), "F OPEN");
  const rear = page.getByRole("slider", { name: "Rear", exact: true });
  await rear.press("End");
  assert.equal(await rear.inputValue(), "0");
  await page.getByRole("slider", { name: "Front", exact: true }).press("Home");
  await rear.press("End");
  assert.equal(await output.innerText(), "R OPEN");
  await visual(["rear_pane", "front_pane", "deck"]);
  await visit("wren_rail_paper_trimmer&sort=latest");
  for (const name of ["Fence", "Clamp", "Carriage"])
    await page.getByRole("slider", { name, exact: true }).press("End");
  await visual(["blade", "press", "finger"]);
  await visit("linden_reading_stand&sort=latest");
  for (const name of ["Tilt", "Left", "Right"])
    await page.getByRole("slider", { name, exact: true }).press("End");
  await visual(["left_wing", "right_tip", "header"]);
  await visit("rook_badge_laminator&sort=latest");
  await control("Feed").click();
  await page
    .getByText(/^Feed [1-9][0-9]* mm$/)
    .first()
    .waitFor({ timeout: 9000 });
  await control("Stop").click();
  assert.match(await output.innerText(), /^Held/);
  await page.getByRole("slider", { name: "Feed", exact: true }).press("End");
  assert.equal(await output.innerText(), "At output");
  const ejected = await visual(["card", "band", "upper_roller", "sleeve"]);
  const printed = ejected.nodes.find(
    (n) => n.name === "printvisitor" || n.extras?.name === "print.visitor",
  );
  assert(printed, "Visitor marking is missing from the posed export");
  const band = ejected.nodes.find((n) => n.name === "band");
  const z = (n) => n.matrix?.[14] ?? n.translation?.[2] ?? 0;
  assert(
    Math.abs(z(band) + 0.02) < 0.00001 &&
      Math.abs(z(printed) - z(band)) < 0.00001,
  );
  await control("Reverse").click();
  await page
    .getByText("Ready", { exact: true })
    .first()
    .waitFor({ timeout: 10000 });
  assert.equal(await output.innerText(), "Ready");
  await visit("rill_photo_turntable&sort=latest");
  await control("Step 15°").click();
  assert.equal(await output.innerText(), "015° CCW 3 RPM");
  await control("Reverse").click();
  await control("Cycle speed").click();
  await control("Run").click();
  await page.waitForFunction(
    () =>
      document.querySelector(".device-panel output").innerText !==
      "015° CW 6 RPM",
  );
  await control("Stop").click();
  const angle = await output.innerText();
  await page.waitForTimeout(320);
  assert.equal(await output.innerText(), angle);
  await page
    .getByRole("slider", { name: "Platter", exact: true })
    .press("Home");
  assert.equal(await output.innerText(), "000° CW 6 RPM");
  await control("Step 15°").click();
  assert.equal(await output.innerText(), "345° CW 6 RPM");
  await visual(["dot_0", "guide_1", "rim", "rate_key"]);
  await visit("meridian_cell_tester&sort=latest");
  await page.getByRole("slider", { name: "Sample", exact: true }).press("End");
  await control("Test").click();
  await page
    .getByText("AA · 1.50 V", { exact: true })
    .waitFor({ timeout: 3500 });
  const pointer = page.getByRole("slider", { name: "Needle", exact: true });
  assert.equal(await pointer.inputValue(), "100");
  await control("Stop").click();
  assert.equal(await pointer.inputValue(), "0");
  await control("NiMH").click();
  await control("Test").click();
  await page
    .getByText("NiMH · 1.20 V", { exact: true })
    .waitFor({ timeout: 3500 });
  assert.equal(await pointer.inputValue(), "80");
  await visual(["needle", "switch", "tick_30", "slider"]);
  await visit("tandem_chess_clock&sort=latest");
  await control("Left paddle").click();
  await page.waitForFunction(() =>
    document
      .querySelector(".device-panel output")
      ?.textContent?.includes("04:"),
  );
  await control("Pause / resume").click();
  assert.match(await output.innerText(), /^05:00 Ⅱ 04:/);
  await control("Reset clock").click();
  assert.match(await output.innerText(), /^05:00\s+05:00$/);
  await visit("ferry_queue_dispenser&sort=latest");
  await control("Pull ticket").click();
  await visual(["stub", "stripe", "paper"]);
  await control("Take ticket").click();
  assert.equal(await output.innerText(), "A 002");
  await visit("cairn_split_lid_tool_chest&sort=latest");
  for (const name of ["Front", "Rear"])
    await page.getByRole("slider", { name, exact: true }).press("End");
  await visual(["front_lid", "rear_lid", "divider"]);
  await visit("kestrel_twin_paddle_key&sort=latest");
  await control("Dot").click();
  await control("Dash").click();
  assert.equal(await output.innerText(), ".-");
  await control("Clear").click();
  assert.equal(await output.innerText(), "Ready");
  await visit("oriole_darkroom_safelight&sort=latest");
  await control("Power on").click();
  await control("Dim").click();
  assert.match(await output.innerText(), /50%/);
  const tilt = page.getByRole("slider", { name: "Tilt", exact: true });
  await tilt.press("End");
  const tilted = await visual(["diffuser", "switch", "rim"]);
  assert(
    tilted.materials.some(
      (m) => m.emissiveFactor?.[0] > 0 && m.emissiveFactor[1] < 0.05,
    ),
  );
  await control("Stop").click();
  assert.equal(await output.innerText(), "OFF");
  await visit("tripod_propeller_fan&reuse=extended");
  await control("Run fan").click();
  await control("Faster").click();
  assert.equal(await output.innerText(), "Speed 2");
  await control("Stop").click();
  assert.equal(await output.innerText(), "OFF");
  await visit("pbr_fado_globe");
  await control("Power on").click();
  await control("Dim").click();
  assert.equal(await output.innerText(), "50%");
  const light = await visual(["oval_2"]);
  assert(light.materials.some((m) => m.emissiveFactor?.[0] > 0));
  await visit("scan_asus_80211ac_dualband_gigabit_wireless_router_rtac68r");
  assert.match(
    await page.getByLabel("Electronics visual review").innerText(),
    /Boxed product/,
  );
  assert.equal(await output.count(), 0);
  await visit("microwave");
  const panel = page.locator(".device-panel");
  await page.getByLabel("Task instruction").fill("Start a ten-second cycle");
  await button("Capture before").click();
  const snapshot = unzipSync(await download("Save image and state"));
  const { camera } = JSON.parse(strFromU8(snapshot["observation.json"]));
  const matrix = new Matrix4()
    .fromArray(camera.projection)
    .multiply(new Matrix4().fromArray(camera.view))
    .multiply(new Matrix4().fromArray(camera.model));
  // Microwave key 1 in the visual's original metre frame. This exercises
  // ray casting, the visible legend and the same event path as a user click.
  const point = new Vector3(0.176, 0.204, 0.204).applyMatrix4(matrix);
  const canvas = page.locator(".stage canvas").first();
  await canvas.scrollIntoViewIfNeeded();
  const box = await canvas.boundingBox();
  await page.mouse.click(
    box.x + (box.width * (1 + point.x)) / 2,
    box.y + (box.height * (1 - point.y)) / 2,
  );
  assert.equal(await panel.locator("output").textContent(), "00:01");
  await button("0").click();
  await panel.getByRole("button", { name: "Start", exact: true }).click();
  const pair = unzipSync(await download("Save after and download pair"));
  const record = JSON.parse(strFromU8(pair["transition.json"]));
  assert.equal(record.instruction, "Start a ten-second cycle");
  assert.equal(record.before.state.running, false);
  assert.equal(record.after.state.running, true);
  assert.deepEqual(
    record.actions.map((a) => a.key),
    ["1", "0", "Start"],
  );
  assert.equal(record.actions[0].part, "key_0");
  assert.equal(record.actions[0].source, "mesh");
  assert.notDeepEqual(pair["before.png"], pair["after.png"]);
  for (const side of ["before", "after"]) {
    const png = Buffer.from(pair[side + ".png"]);
    assert.equal(png.readUInt32BE(16), record[side].camera.width);
    assert.equal(png.readUInt32BE(20), record[side].camera.height);
  }
  await button("Reset device").click();
  assert.equal(await panel.locator("output").textContent(), "00:00");
  // One sustained physical pulse must deliver only one digit.
  await page.locator(".joint-test summary").click();
  await page.locator(".joint-test select").selectOption({ index: 2 });
  await button("+ Pulse").click();
  await page
    .locator(".joint-test output")
    .filter({ hasText: "2.00 s" })
    .waitFor();
  assert.equal(await panel.locator("output").textContent(), "00:01");
  await visit("dishwasher");
  await button("Quick").click();
  await button("Run wash").click();
  await button("Open Lower rack").click();
  await panel.getByText("Interlock stopped cycle").waitFor();
  const lower = page.getByRole("slider", { name: "Lower rack", exact: true });
  await page.waitForFunction(
    (node) => node.value === "100",
    await lower.elementHandle(),
  );
  await button("Close Door").click();
  await page.waitForFunction(
    (node) => node.value === "0",
    await lower.elementHandle(),
  );
  await visit("bench_blender");
  await button("Blend").click();
  const blender = await visual(["vessel", "handle_mount_0.311"]);
  assert(!blender.nodes.some((n) => n.name === "wall0"));
  const lid = page.getByRole("slider", { name: "Lid", exact: true });
  await lid.focus();
  await lid.press("End");
  await panel.getByText("Interlock stopped cycle").waitFor();
  assert.equal(await panel.locator("output").textContent(), "OFF");
  await visit("espresso_machine");
  await button("Pull shot").click();
  await visual(["demitasse", "pour_0.016"]);
  await visit("casio_dh12");
  for (const key of ["7", "*", "8", "="]) await button(key).click();
  assert.equal(await panel.locator("output").textContent(), "56");
  await visit("pbr_satechi_slim_wireless_keypad");
  for (const key of ["7", "5"]) await button(key).click();
  assert.equal(await panel.locator("output").textContent(), "75");
  await visit("dresser");
  const drawer = page.getByRole("slider", { name: "Drawer 3", exact: true });
  const saved = unzipSync(await download("Save image and state"));
  const view = JSON.parse(strFromU8(saved["observation.json"])).camera;
  const pull = new Vector3(0, 0.790375, 0.283)
    .applyMatrix4(new Matrix4().fromArray(view.model))
    .applyMatrix4(new Matrix4().fromArray(view.view))
    .applyMatrix4(new Matrix4().fromArray(view.projection));
  await canvas.scrollIntoViewIfNeeded();
  const rect = await canvas.boundingBox();
  await page.mouse.click(
    rect.x + ((1 + pull.x) * rect.width) / 2,
    rect.y + ((1 - pull.y) * rect.height) / 2,
  );
  const endpoint = async (value) =>
    page.waitForFunction(
      ([el, v]) => el.value === v,
      [await drawer.elementHandle(), value],
      { timeout: 5000 },
    );
  await endpoint("100");
  await button("Close Drawer 3").click();
  await endpoint("0");
  await button("Open Drawer 3").click();
  await button("Stop motion").click();
  const stopped = await drawer.inputValue();
  await page.waitForTimeout(780);
  assert.equal(await drawer.inputValue(), stopped);
  await page.locator(".joints .reset").click();
  await endpoint("0");
  await page.locator(".edit-panel > summary").click();
  const scale = page.getByRole("slider", { name: "Uniform size" });
  await scale.focus();
  await scale.press("End");
  await page.getByLabel("Apply appearance to").selectOption("drawer_3_panel");
  await page.getByLabel("Surface finish").selectOption("metal");
  await page.locator('.edit-panel input[type="color"]').fill("#4a859a");
  await page.getByText("Contact friction", { exact: true }).click();
  await page
    .getByRole("slider", { name: "Friction", exact: true })
    .press("Home");
  const edited = JSON.parse(await download("Save edited GGG")).inline.asset;
  const face = edited.parts.find((p) => p.name === "drawer_3_panel");
  assert.deepEqual(face.finish.rgb, [74, 133, 154]);
  assert.equal(face.finish.metal, 0.93);
  assert.notDeepEqual(
    edited.parts.find((p) => p.name === "drawer_2_panel").finish.rgb,
    face.finish.rgb,
  );
  assert.equal(edited.parts.find((p) => p.collision).friction, 0);
  assert(Math.abs(edited.joints[3].travel - 0.34704 * 1.5) < 1e-7);
  await button("Open Drawer 3").click();
  await endpoint("100");
  const changed = await visual(["drawer_3_panel"]);
  const panelNode = changed.nodes.find((n) => n.name === "drawer_3_panel");
  const mat =
    changed.materials[changed.meshes[panelNode.mesh].primitives[0].material]
      .pbrMetallicRoughness;
  assert(Math.abs(mat.metallicFactor - 0.93) < 1e-6);
  assert(Math.abs(mat.baseColorFactor[0] - 0.06848) < 0.001);
  assert(
    changed.nodes.some(
      (n) => Math.abs(n.matrix?.[0] - 1.5) < 1e-6 || n.scale?.[0] === 1.5,
    ),
  );
  const editedShot = unzipSync(await download("Save image and state"));
  const observation = JSON.parse(strFromU8(editedShot["observation.json"]));
  assert.equal(observation.edits.scale, 1.5);
  assert.equal(observation.fractions.drawer_3, 1);
  await button("Reset edits").click();
  assert.equal(await scale.inputValue(), "100");
  assert.equal(await drawer.inputValue(), "100");
  assert(await button("Save edited GGG").isDisabled());
  await visit("prop_medical_tape");
  await page.locator(".edit-panel > summary").click();
  await page.getByLabel("Surface finish").selectOption("matte");
  await page.locator('.edit-panel input[type="color"]').fill("#4a859a");
  const scan = await visual(["scan", "medical_tape"]);
  const material = scan.materials[0].pbrMetallicRoughness;
  assert(material.baseColorTexture);
  assert(scan.materials[0].normalTexture);
  assert(Math.abs(material.roughnessFactor - 0.85) < 1e-6);
  assert(Math.abs(material.baseColorFactor[0] - 0.06848) < 0.001);
  await visit("can");
  assert.equal(await panel.count(), 0);
  await visual([]);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator(".edit-panel > summary").click();
  await page.getByLabel("Surface finish").selectOption("gloss");
  assert(await button("Drop test").isVisible());
  assert(
    await page
      .locator(".edit-panel")
      .evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
  );
  const mobileScale = page.getByRole("slider", { name: "Uniform size" });
  await mobileScale.press("Home");
  assert.equal(await button("Drop test").count(), 0);
  const mobileCopy = JSON.parse(await download("Save edited GGG")).inline.asset;
  assert.equal(mobileCopy.name, "can");
  assert(
    mobileCopy.parts
      .filter((p) => p.visible)
      .every((p) => p.finish.roughness === 0.12),
  );
  assert.deepEqual(errors, []);
  console.log(
    "Mesh input, transition data, interlock, key layouts and posed GLB exports passed.",
  );
} finally {
  await browser.close();
}
