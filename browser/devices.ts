import {
  emptyWash,
  handleLoad,
  racks,
  washActions,
  washInterval,
  washTime,
} from "./wash.ts";
import {
  advanceWater,
  drySink,
  waterActions,
  waterCommand,
  waterMoving,
} from "./water.ts";
import {
  instruments,
  instrumentFor,
  type InstrumentKind,
} from "./instruments/index.ts";
import {
  hatchKeys,
  hatchPress,
  hatchPose,
  hatchReadout,
  moveHatch,
} from "./parcelHatch.ts";
import {
  cabinetKeys,
  cabinetPress,
  cabinetPose,
  cabinetReadout,
} from "./keyCabinet.ts";
import {
  electronics,
  bindElectronics,
  electronicStart,
  electronicPress,
  electronicReadout,
  electronicTick,
  type ElectronicKind,
} from "./electronics.ts";
// Deterministic task models. Time is simulation seconds. Rates are illustrative,
// independent of the calibrated units used by the native RoboPhysics adapter.
export type Positions = Record<string, number>;
type Model = { name: string; family: string; quality?: { status?: string } };
export type Hardware = {
  markings?: { part: string; text?: string; style?: string }[];
  parts: {
    name: string;
    visible: boolean;
    link: string;
    size?: number[];
    center?: number[];
    finish?: { rgb?: number[] };
  }[];
  joints: { name: string; travel: number }[];
};
type Kind =
  | InstrumentKind
  | ElectronicKind
  | "heat"
  | "motor"
  | "water"
  | "brew"
  | "wash"
  | "chill"
  | "microwave"
  | "light"
  | "radio"
  | "keypad"
  | "keyboard"
  | "mouse"
  | "calculator"
  | "scale"
  | "camera"
  | "response"
  | "scope"
  | "throttle"
  | "hatch"
  | "balance"
  | "cabinet"
  | "laminator"
  | "cellTest"
  | "turntable"
  | "ticket"
  | "chess"
  | "telegraph"
  | "pulse"
  | "meter"
  | "linear"
  | "screw"
  | "timer";
export type Spec = {
  kind: Kind;
  start?: string;
  duration?: number;
  target?: number;
  guard?: "lid" | "door" | "portafilter";
  emitter?: string;
};

const profiles = new Map<string, Spec>();
function register(ids: string, spec: Spec) {
  for (const id of ids.split(" ")) {
    if (profiles.has(id)) throw Error("Duplicate operation for " + id);
    profiles.set(id, spec);
  }
}
for (const instrument of instruments) {
  register(instrument.id, {
    kind: instrument.kind,
    emitter: instrumentFor(instrument.id)?.emitter,
  });
}
register("keyboard", { kind: "keyboard" });
register("mouse", { kind: "mouse" });
register(
  "calculator casio_dh12 casio_dm1200 casio_dx120 casio_gx120 casio_dm1600",
  { kind: "calculator" },
);
register("kitchen_timer", { kind: "timer" });
register(
  "pbr_satechi_slim_wireless_keypad pbr_satechi_bluetooth_extended_keypad pbr_keychron_b0_max_ultra_slim_wireless_number_pad_with",
  { kind: "keypad" },
);
register(
  "microwave pbr_gatebo_air_fryer pbr_askebo_built_in pbr_solnebo_microwave pbr_tillreda_microwave pbr_ygsbo_convection",
  { kind: "microwave", guard: "door" },
);
register("sink", { kind: "water", start: "Run water" });
register("oven pbr_orminge_gas pbr_snesslinge_gas pbr_snesslinge_ceramic", {
  kind: "heat",
  start: "Preheat",
  target: 180,
  guard: "door",
});
register(
  "dishwasher pbr_ransberg_narrow pbr_fornaboda_integrated pbr_vintrosa_dishwasher",
  { kind: "wash", start: "Run wash", duration: 60, guard: "door" },
);
register(
  "refrigerator pbr_bergsnas_freezer pbr_overskadlig_french pbr_lagan_compact pbr_tillreda_mini",
  { kind: "chill", start: "Cool", target: 4 },
);
register("pbr_numrerad_wine", { kind: "chill", start: "Cool", target: 12 });
const shot = {
  kind: "brew",
  start: "Pull shot",
  duration: 10,
  target: 40,
} as const;
register("espresso_machine", { ...shot, guard: "portafilter" });
register("twin_group_espresso_machine", shot);
register("batch_brewer twin_brewer coffee_station", {
  kind: "brew",
  start: "Brew coffee",
  duration: 30,
  target: 480,
});
register("juice_fountain soda_fountain hot_water_tower", {
  kind: "brew",
  start: "Dispense",
  duration: 5,
  target: 250,
});
register("electric_kettle", { kind: "heat", start: "Boil", target: 100 });
register("rice_cooker", {
  kind: "heat",
  start: "Cook rice",
  target: 100,
  duration: 40,
});
register("soup_warmer hot_well_station", {
  kind: "heat",
  start: "Warm",
  target: 75,
});
register("slot_toaster", {
  kind: "heat",
  start: "Toast",
  duration: 15,
  target: 170,
});
register("waffle_iron", {
  kind: "heat",
  start: "Bake",
  target: 185,
  guard: "lid",
});
register(
  "gas_hob induction_hob electric_griddle panini_grill double_contact_grill waffle_station crepe_plate sandwich_press griddle_station range_station",
  { kind: "heat", start: "Heat", target: 190 },
);
register("fryer_station", { kind: "heat", start: "Heat oil", target: 175 });
register("solder_station", { kind: "heat", start: "Heat tip", target: 320 });
register("bench_blender", {
  kind: "motor",
  start: "Blend",
  target: 12000,
  guard: "lid",
});
register("coffee_grinder", {
  kind: "motor",
  start: "Grind",
  target: 9000,
  guard: "lid",
});
register("burr_coffee_grinder", { kind: "motor", start: "Grind", target: 480 });
register("stand_mixer", { kind: "motor", start: "Mix", target: 220 });
register("milk_frother pbr_produkt_frother", {
  kind: "motor",
  start: "Froth",
  target: 8000,
});
register("hot_dog_roller", { kind: "motor", start: "Roll", target: 10 });
register("air_purifier cooling_fan pbr_desk_fan range_hood", {
  kind: "motor",
  start: "Run fan",
  target: 1200,
});
register("turntable_player", { kind: "motor", start: "Spin", target: 33.33 });
register("desk_lantern lamp rotary_dimmer", {
  kind: "light",
  emitter: "diffuser",
});
register("oriole_darkroom_safelight", { kind: "light", emitter: "diffuser" });
register("signal_beacon", { kind: "light", emitter: "lens2" });
register("pocket_radio", { kind: "radio" });
register("kite_response_console", { kind: "response", emitter: "lens" });
register("bower_inspection_scope", { kind: "scope", emitter: "diffuser" });
register("strait_twin_throttle", { kind: "throttle" });
register("relay_parcel_hatch", { kind: "hatch", emitter: "indicator" });
register("gull_hanging_scale", { kind: "balance" });
register("porter_key_cabinet", { kind: "cabinet", emitter: "light" });
register("rook_badge_laminator", {
  kind: "laminator",
  start: "Feed",
  emitter: "lamp",
});
register("meridian_cell_tester", {
  kind: "cellTest",
  start: "Test",
  duration: 2,
});
register("rill_photo_turntable", {
  kind: "turntable",
  start: "Run",
  emitter: "status",
});
register("ferry_queue_dispenser", { kind: "ticket" });
register("tandem_chess_clock", { kind: "chess" });
register("kestrel_twin_paddle_key", { kind: "telegraph", emitter: "signal" });
register("morse_key", {
  kind: "pulse",
  emitter: "plate",
  start: "Send pulse",
  duration: 0.4,
});
register("bench_supply battery_tester", { kind: "meter", start: "Measure" });
register("motorized_slider", { kind: "linear", start: "Extend", duration: 4 });
register("bench_screw_press", { kind: "screw", start: "Advance", duration: 4 });
register("espresso_scale", { kind: "scale" });

const families: Record<string, Spec> = {
  refrigerators: { kind: "chill", start: "Cool", target: 4 },
  desktop_calculators: { kind: "calculator" },
  keypads: { kind: "keypad" },
  cameras: { kind: "camera" },
  portable_lighting: { kind: "light", emitter: "shade" },
};
export function operation(model: Model) {
  const device = electronics(model.name, model.family);
  if (device) return device;
  if (model.quality?.status && model.quality.status !== "active") return;
  return (
    profiles.get(model.name) ??
    (Object.hasOwn(families, model.family) ? families[model.family] : undefined)
  );
}

const layouts: Record<string, string> = {
  pbr_satechi_slim_wireless_keypad:
    "clear / * backspace 7 8 9 - 4 5 6 + 1 2 3 enter 0 decimal",
  pbr_satechi_bluetooth_extended_keypad:
    "F13 F14 F15 esc tab = del prtscn home page_up clear / * - delete end page_down 7 8 9 + 4 5 6 up 1 2 3 enter left down right 0 decimal",
  pbr_keychron_b0_max_ultra_slim_wireless_number_pad_with:
    "knob esc del tab back M1 num_clear / * - M2 7 8 9 + M3 4 5 6 M4 1 2 3 enter fn 0 decimal",
};
const arithmetic: Record<string, string> = {
  decimal: ".",
  equals: "=",
  plus: "+",
  minus: "-",
  multiply: "*",
  divide: "/",
  ac: "Clear",
  c: "Clear",
  percent: "%",
  mr: "MR",
  memory_add: "M+",
  memory_subtract: "M-",
};
const digits = "7 8 9 4 5 6 1 2 3 0".split(" ");
const keypad = [
  "1",
  "2",
  "3",
  "4",
  "5",
  "6",
  "7",
  "8",
  "9",
  "Clear",
  "0",
  "Start",
];
const alphabet = [
  "1234567890-=",
  "QWERTYUIOP[]",
  "ASDFGHJKL;'↵",
  "⇧ZXCVBNM,./⇧",
];
export function bindDevice(model: Model, hardware: Hardware) {
  const spec = operation(model);
  if (!spec) return;
  const { kind } = spec;
  const parts = new Set(
    hardware.parts.filter((p) => p.visible).map((p) => p.name),
  );
  const joints = Object.fromEntries(
    hardware.joints.map((j) => [j.name, j.travel]),
  );
  const legends = new Map(hardware.markings?.map((m) => [m.part, m.text]));
  const actions = new Set<string>();
  const bindings: Record<string, string> = {};
  function add(action: string, part?: string) {
    actions.add(action);
    if (part && parts.has(part)) bindings[part] = action;
  }
  const start =
    spec.start ??
    electronicStart(kind) ??
    (kind === "timer" || kind === "microwave" ? "Start" : "Power on");
  const instrument = instrumentFor(model.name);
  if (instrument) {
    for (const { action, part, key } of instrument.controls) {
      if (!parts.has(part) || (key && !joints[key]))
        throw Error("Missing physical control on " + model.name + ": " + part);
      add(action, part);
    }
  } else if (kind === "response") {
    for (const player of ["Red", "Amber", "Blue"]) {
      add(player, player.toLowerCase() + "_cap");
      add(player, player.toLowerCase() + "_number");
    }
    add("Clear", "clear_cap");
  } else if (kind === "scope") {
    add("Power", "power_cap");
    add("Hold", "capture_cap");
  } else if (kind === "throttle") {
    add("Port +10%", "port_grip");
    add("Starboard +10%", "starboard_grip");
    add("Sync", "match_cap");
    add("Idle", "idle_cap");
  } else if (kind === "hatch") {
    for (const [joint, action] of Object.entries(hatchKeys))
      add(action, joint + "_cap");
  } else if (kind === "balance") {
    add("Power", "power_pad");
    add("Tare", "zero_pad");
    add("Units", "units_pad");
    add("Hold", "hold_pad");
  } else if (kind === "cabinet") {
    for (const [name, action] of Object.entries(cabinetKeys))
      add(action, name + "_key");
    add("Open / close", "pull");
  } else if (kind === "laminator") {
    add("Feed", "run_cap");
    add("Reverse", "reverse_cap");
    add("Stop", "stop_cap");
  } else if (kind === "cellTest") {
    cells.forEach((name, index) => add(name, "plate_" + index));
    add("Next cell", "slider");
    add("Test", "switch");
    add("Stop");
  } else if (kind === "turntable") {
    add("Run", "start_key");
    add("Stop", "stop_key");
    add("Reverse", "reverse_key");
    add("Cycle speed", "rate_key");
    add("Step 15°", "index_key");
  } else if (kind === "ticket") {
    add("Pull ticket", "stub");
    add("Take ticket", "paper");
    add("Return ticket");
    add("Clear");
  } else if (kind === "chess") {
    add("Left paddle", "left_pad");
    add("Right paddle", "right_pad");
    add("Pause / resume", "pause");
    add("Reset clock");
  } else if (kind === "telegraph") {
    add("Dot", "dot_pad");
    add("Dash", "dash_pad");
    add("Stop");
    add("Clear");
  } else if (kind === "keyboard") {
    alphabet.forEach((row, r) =>
      [...row].forEach((k, c) => add(k, "key_" + r + "_" + c)),
    );
    add("Space", "space");
    add("Backspace");
  } else if (kind === "mouse") {
    add("Left click", "button_0");
    add("Right click", "button_1");
    add("Scroll", "wheel");
  } else if (kind === "calculator") {
    for (const k of [
      ...digits,
      ".",
      "+",
      "-",
      "*",
      "/",
      "=",
      "%",
      "Clear",
      "M+",
      "M-",
      "MR",
    ])
      add(k, "key_" + k);
    for (const [id, k] of Object.entries(arithmetic))
      if (parts.has("key_" + id)) add(k, "key_" + id);
    if (model.name === "calculator") {
      const symbols: Record<string, string> = {
        AC: "Clear",
        "÷": "/",
        "×": "*",
        "−": "-",
      };
      for (const [part, text] of legends)
        if (part.startsWith("key_") && text) add(symbols[text] ?? text, part);
    }
  } else if (kind === "keypad") {
    const layout = layouts[model.name];
    if (layout)
      layout.split(" ").forEach((k, i) => {
        const label =
          (
            {
              num_clear: "Clear",
              clear: "Clear",
              decimal: ".",
              enter: "Enter",
              backspace: "Backspace",
              back: "Backspace",
            } as Record<string, string>
          )[k] ?? k;
        add(
          label,
          k === "knob"
            ? "turn_9"
            : "sculpt_" + (6 + 2 * i + (layout.startsWith("knob") ? 3 : 0)),
        );
      });
    else {
      const keys = [...parts].filter((p) => /^key_\d+_\d+$/.test(p));
      for (const part of keys) {
        const key = legends.get(part);
        if (!key) throw Error("Missing key legend " + model.name + "/" + part);
        add(key, part);
      }
      add("Clear");
      add("Enter");
    }
  } else if (kind === "microwave" || kind === "timer") {
    if (kind === "timer") {
      add("+1 min", "key_0_0");
      add("+1 s", "key_0_1");
      add("Start", "key_0_2");
      add("Clear");
    } else keypad.forEach((k, i) => add(k, "key_" + i));
    add("+30 s", "key_12");
    add("Stop", "key_13");
  } else if (model.name === "dishwasher" && parts.has("key_4")) {
    for (const action of washActions) add(action);
    ["Quick", "Normal", "Heavy", start, "Stop"].forEach((key, i) =>
      add(key, "key_" + i),
    );
  } else if (kind === "scale") {
    add("Tare", "key_0");
    add("Units", "key_1");
    add("Add 100 g", "platform");
    add("Unload");
  } else if (kind === "camera") {
    add("Capture", "shutter");
    add("Flash", "flash");
  } else if (
    !electronicStart(kind) &&
    [
      "radio",
      "light",
      "water",
      "brew",
      "motor",
      "chill",
      "heat",
      "wash",
      "pulse",
      "linear",
      "screw",
      "meter",
    ].includes(kind)
  ) {
    add(start, "switch");
    add("Stop");
    if (kind === "radio") {
      add("Tune −", "knob_0");
      add("Tune +", "knob_1");
    }
    if (kind === "water") for (const key of waterActions) add(key);
    if (kind === "brew") add("Empty cup");
    if (model.name === "espresso_machine")
      for (const k of coffeeActions) add(k);
    if (model.name === "slot_toaster") add(start, "tab");
    if (
      kind === "chill" &&
      (model.name === "refrigerator" || model.family === "refrigerators")
    ) {
      add("Colder");
      add("Warmer");
    }
  }
  bindElectronics(model.name, model.family, kind, hardware, add);
  const visible = hardware.parts.filter((p) => p.visible);
  const emitters = new Set<string>();
  if (spec.emitter) emitters.add(spec.emitter);
  if (model.family === "power_strips") emitters.add("target");
  if (model.name === "pbr_satechi_dock5_multi_device_charging_station")
    emitters.add("box_39");
  if (model.name === "pbr_satechi_duo_wireless_charger_power_stand")
    emitters.add("box_12");
  if (kind === "charger" && model.family === "battery_chargers") {
    // In stock/electronics.py the n status LEDs follow the n contacts.
    const bays = (visible.length - 4) / 11;
    if (Number.isInteger(bays)) {
      for (const part of visible.slice(4 + bays, 4 + 2 * bays))
        add("Connect", part.name);
      for (const part of visible.slice(4 + 2 * bays, 4 + 3 * bays))
        emitters.add(part.name);
    }
  }
  if (kind === "light" || kind === "flash" || kind === "projector") {
    for (const p of visible) {
      const rgb = p.finish?.rgb?.join(",");
      if (
        (kind === "light" && rgb === "255,247,231") ||
        (model.family === "led_worklights" && rgb === "233,225,209") ||
        (model.family === "flashlights" && p.name === "body_5") ||
        (model.name.startsWith("pbr_ulanzi") && p.name === "box_1") ||
        (model.family === "projection_units" && p.name.startsWith("oval_")) ||
        (model.family === "portable_projectors" && p.name === "target")
      )
        emitters.add(p.name);
    }
  }
  const guarded = Object.keys(joints).filter((n) =>
    spec.guard === "door" ? /^(door|drop)(_|$)/.test(n) : n === spec.guard,
  );
  // A marked display takes priority over part names such as a microphone screen.
  const marked =
    instrument && hardware.markings?.find((m) => m.style === "display")?.part;
  const display = [
    ...(marked ? [marked] : []),
    "display",
    "lcd",
    "door_display",
    "readout",
    ...(["electronics", "field_meters"].includes(model.family) ||
    model.name === "monitor"
      ? ["screen"]
      : []),
    ...(model.family === "personal_electronics" && kind === "screen"
      ? ["box_3"]
      : []),
    ...(model.family === "lab_instruments" &&
    !/_(waveform_monitor|audio_analyzer)$/.test(model.name)
      ? ["box_13"]
      : []),
    ...(model.family === "portable_receivers"
      ? visible
          .filter(
            (p) =>
              p.name.startsWith("box_") &&
              p.size &&
              p.size[0] > 0.035 &&
              Math.abs(p.size[1] - 0.007) < 1e-6 &&
              p.size[2] > 0.018,
          )
          .map((p) => p.name)
      : []),
    ...(model.family === "checkout_displays" ? ["box_3"] : []),
    ...(model.name === "pbr_monitor" ? ["box_1"] : []),
    ...(model.name === "pbr_laptop" ? ["box_86"] : []),
    ...(model.name === "pbr_label_maker" ? ["box_2"] : []),
    ...(model.name === "pbr_laser_printer" ? ["box_17"] : []),
  ].find((k) => parts.has(k));
  return {
    version: 1,
    id: model.name,
    ...spec,
    rotor:
      model.family === "air_circulators"
        ? {
            hub: "cylinder_2",
            blades: visible
              .filter(
                (p) =>
                  /^plate_\d+$/.test(p.name) &&
                  Math.abs(
                    (p.center?.[1] ?? 0) - (visible[2].center?.[1] ?? 0),
                  ) < 1e-5,
              )
              .map((p) => p.name),
          }
        : undefined,
    emitter: [...emitters][0],
    emitters: emitters.size > 1 ? [...emitters] : undefined,
    start: actions.has(start) ? start : undefined,
    actions: [...actions],
    bindings,
    joints,
    guarded,
    display,
  };
}
export type Device = NonNullable<ReturnType<typeof bindDevice>>;
export function initial() {
  return {
    water: drySink(),
    wash: emptyWash(),
    coffee: { reservoir: 1000, cupX: 0 as number | null },
    running: false,
    port: 0,
    starboard: 0,
    turns: 0,
    source: "",
    mode: "",
    paused: false,
    tone: "",
    brightness: 75,
    volume: 50,
    muted: false,
    channel: 0,
    level: 1,
    queue: 1,
    connected: false,
    receipt: "",
    hold: false,
    max: false,
    peak: 0,
    relative: false,
    coolingOffset: 0,
    elapsed: 0,
    seconds: 0,
    value: 0,
    text: "",
    memory: 0,
    operand: 0,
    operator: "",
    fresh: false,
    shift: false,
    last: "",
    count: 0,
    message: "",
  };
}
export type State = ReturnType<typeof initial>;
function calculate(s: State, k: string) {
  if (k === "Clear" || s.text === "Error") return initial();
  const value = Number(s.text || 0);
  if (k === "MC") s.memory = 0;
  else if (k === "√" || k === "+/−") {
    s.text =
      k === "√"
        ? value < 0
          ? "Error"
          : String(Math.sqrt(value))
        : String(-value);
    s.fresh = true;
  } else if (k === "M+" || k === "M-") s.memory += k === "M+" ? value : -value;
  else if (k === "MR") {
    s.text = String(s.memory);
    s.fresh = true;
  } else if (k === "%") {
    s.text = String(value / 100);
    s.fresh = true;
  } else if (["+", "-", "*", "/", "="].includes(k)) {
    if (s.operator && !s.fresh) {
      const a = s.operand;
      const result =
        s.operator === "+"
          ? a + value
          : s.operator === "-"
            ? a - value
            : s.operator === "*"
              ? a * value
              : a / value;
      if (!Number.isFinite(result)) return { ...initial(), text: "Error" };
      s.text = String(Number(result.toPrecision(12)));
    }
    s.operand = Number(s.text || 0);
    s.operator = k === "=" ? "" : k;
    s.fresh = true;
  } else {
    if (s.fresh) s.text = "";
    if (s.text.length < 12 && !(k === "." && s.text.includes(".")))
      s.text += k === "." && !s.text ? "0." : k;
    s.fresh = false;
  }
  return s;
}
export const coffeeActions = [
  "Remove cup",
  "Move cup aside",
  "Place cup",
  "Refill tank",
  "Empty tank",
];
export type Coffee = State["coffee"];
export function cupUnderJets(c: Coffee) {
  // The tray holds the 65 mm opening 10 mm forward of the spout pair.
  return (
    c.cupX !== null && Math.hypot(Math.abs(c.cupX) + 0.0155, 0.01) <= 0.0305
  );
}
function coffeeGuard(s: State, q: Positions) {
  if ((q.water_tank ?? 0) > 0.01) return "Seat the tank";
  if (!s.coffee.reservoir) return "Refill the tank";
  if (!cupUnderJets(s.coffee)) return "Place the cup under both spouts";
  return "";
}

export function blocked(d: Device, q: Positions) {
  return (
    ((d.id === "dishwasher" || d.id === "oven") &&
      ((q.lower_rack ?? 0) > 0 || (q.upper_rack ?? 0) > 0)) ||
    d.guarded.some((n) => (q[n] ?? 0) > 0.01) ||
    (d.id === "gas_hob" && !(q.valve > 0))
  );
}
export const cells = ["Low cell", "NiMH", "AA"];
function cellVolts(s: State) {
  if (!s.running) return 0;
  return [0.85, 1.2, 1.5][s.channel] * Math.min(1, s.elapsed / 0.3);
}

function rotateStage(s: State, delta: number) {
  const turns = s.turns + (s.mode === "reverse" ? -delta : delta);
  s.turns = turns - Math.floor(turns);
}
const stageRPM = (s: State) => [3, 6, 12][s.channel];

// The optical axis crosses the three targets at 0, 35 and 70 mm.
// Require a centered target and a head height within 1 mm of focus.
function scopeReading(q: Positions) {
  const scan = (q.scan ?? 0) * 70;
  const index = Math.round(scan / 35);
  if (Math.abs(scan - index * 35) > 6) return "ALIGN";
  const travel = (q.focus ?? 0) * 44;
  if (travel < 32) return "LOWER";
  if (travel > 34) return "RAISE";
  return ["BARS", "DOTS", "CROSS"][index];
}

export function press(d: Device, prev: State, k: string, q: Positions): State {
  if (!d.actions.includes(k)) throw Error("Unknown action " + k);
  const s = { ...prev, last: k, message: "", count: prev.count + 1 };
  const instrument = instrumentFor(d.id);
  if (instrument) return instrument.press(s, k, q);
  if (d.kind === "response") {
    if (k === "Clear") s.source = "";
    else if (!s.source) s.source = k;
    else s.message = s.source + " answered first";
    return s;
  }
  if (d.kind === "scope") {
    if (k === "Power") {
      s.connected = !s.connected;
      s.hold = false;
    } else if (!s.connected) s.message = "Switch on the scope first";
    else {
      s.hold = !s.hold;
      if (s.hold) s.text = scopeReading(q);
    }
    return s;
  }
  if (d.kind === "throttle") {
    if (k === "Idle") s.port = s.starboard = 0;
    else if (k === "Sync") s.starboard = s.port;
    else {
      const lever = k === "Port +10%" ? "port" : "starboard";
      s[lever] = Math.min(100, Math.round(100 * s[lever]) + 10) / 100;
    }
    return s;
  }
  if (d.kind === "hatch") return hatchPress(s, k);
  if (d.kind === "balance") {
    if (k === "Power") {
      s.connected = !s.connected;
      s.hold = false;
      s.memory = 0;
    } else if (!s.connected) s.message = "Switch on the scale first";
    else if (k === "Tare") {
      s.memory = q.hook ?? 0;
      s.hold = false;
    } else if (k === "Hold") {
      s.hold = !s.hold;
      s.value = q.hook ?? 0;
      s.message = s.hold ? "Reading held" : "Live";
    } else if (k === "Units") s.shift = !s.shift;
    return s;
  }
  if (d.kind === "cabinet") return cabinetPress(s, k);
  if (d.kind === "calculator") return calculate(s, k);
  if (k === "Clear" || k === "CLR") return initial();
  if (d.kind === "turntable") {
    if (!prev.count) s.turns = q.platter ?? 0;
    if (k === "Run") s.running = true;
    if (k === "Stop") s.running = false;
    if (k === "Reverse") s.mode = s.mode === "reverse" ? "" : "reverse";
    if (k === "Cycle speed") s.channel = (s.channel + 1) % 3;
    if (k === "Step 15°") {
      s.running = false;
      rotateStage(s, 1 / 24);
    }
    return s;
  }
  if (d.id === "dishwasher" && washActions.includes(k))
    return { ...s, ...handleLoad(s.wash, k, q) };
  if (d.id === "dishwasher" && ["Quick", "Normal", "Heavy"].includes(k)) {
    if (!s.running) {
      s.source = k;
      s.elapsed = 0;
    }
    return s;
  }
  if (d.id === "espresso_machine") {
    if (coffeeActions.includes(k)) {
      const coffee = { ...s.coffee };
      if (k === "Refill tank" || k === "Empty tank") {
        if ((q.water_tank ?? 0) < 0.999)
          return { ...s, message: "Remove the tank first" };
        coffee.reservoir = k === "Refill tank" ? 1000 : 0;
      } else
        coffee.cupX =
          k === "Remove cup" ? null : k === "Move cup aside" ? 0.055 : 0;
      return { ...s, coffee, running: false };
    }
    if (k === d.start && coffeeGuard(s, q))
      return { ...s, running: false, message: coffeeGuard(s, q) };
  }
  if (d.kind === "water" && waterActions.includes(k)) {
    const { water, message } = waterCommand(prev.water, k);
    return { ...s, water, message, value: water.basin.volume };
  }
  if (k === "Stop") {
    if (d.id === "dishwasher") s.elapsed = 0;
    s.running = false;
    return s;
  }
  if (d.kind === "laminator") {
    if (!prev.count) s.value = q.feed ?? 0;
    s.mode = k === "Reverse" ? "reverse" : "feed";
    s.running = s.mode === "reverse" ? s.value > 0 : s.value < 1;
    s.elapsed = 0;
    if (!s.running)
      s.message =
        s.value === 1 ? "Reverse to return the sleeve" : "At the input";
    return s;
  }
  if (d.kind === "cellTest") {
    if (k === "Test") {
      s.running = true;
      s.elapsed = 0;
    } else {
      s.running = false;
      s.channel =
        k === "Next cell" ? (s.channel + 1) % cells.length : cells.indexOf(k);
    }
    return s;
  }
  if (d.kind === "ticket") {
    if (k === "Pull ticket") s.hold = true;
    if (k === "Return ticket") s.hold = false;
    if (k === "Take ticket") {
      if (!s.hold) return { ...s, message: "Pull out the paper first" };
      s.receipt = readout(d, s, q);
      s.value = (s.value + 1) % 999;
      s.hold = false;
      s.message = "Issued " + s.receipt;
    }
    return s;
  }
  if (d.kind === "chess") {
    // Each paddle starts the opponent's clock. Only a reset clears a flag fall.
    if (k === "Reset clock") return initial();
    if (prev.mode === "flag") return prev;
    if (!prev.mode) {
      s.mode = "game";
      s.value = 300;
      s.seconds = 300;
    }
    if (k === "Pause / resume") {
      if (!s.source) return prev;
      s.running = !prev.running;
    } else {
      s.source = k === "Left paddle" ? "right" : "left";
      s.running = true;
    }
    s.message = s.running ? "" : "Paused";
    return s;
  }
  if (d.kind === "telegraph") {
    s.running = true;
    s.elapsed = 0;
    s.seconds = k === "Dot" ? 0.3 : 0.9;
    s.text = (s.text + (k === "Dot" ? "." : "-")).slice(-32);
    return s;
  }
  if (electronicPress(d, s, k)) return s;
  if (d.kind === "keyboard" || d.kind === "keypad") {
    if (k === "⇧") s.shift = !s.shift;
    else if (k === "Backspace" || k === "del" || k === "delete" || k === "DEL")
      s.text = s.text.slice(0, -1);
    else {
      const input =
        k === "Enter" || k === "↵" || k === "ENT"
          ? "\n"
          : k === "Space"
            ? " "
            : k === "00"
              ? "00"
              : k.length > 1
                ? "[" + k + "]"
                : s.shift || d.kind === "keypad"
                  ? k
                  : k.toLowerCase();
      s.text = (s.text + input).slice(-256);
      s.shift = false;
    }
  } else if (d.kind === "mouse") s.text = k + " · " + s.count;
  else if (d.kind === "camera") {
    if (k === "Flash") s.shift = !s.shift;
    else s.value++;
  } else if (d.kind === "scale") {
    if (k === "Units") s.shift = !s.shift;
    if (k === "Tare") s.memory = s.value;
    if (k === "Unload") s.value = 0;
    if (k === "Add 100 g") s.value += 100;
  } else if (d.kind === "chill" && (k === "Colder" || k === "Warmer")) {
    s.coolingOffset = Math.min(
      4,
      Math.max(-2, s.coolingOffset + (k === "Warmer" ? 1 : -1)),
    );
    s.message = "Set to " + (d.target! + s.coolingOffset) + " °C";
  } else if (k === "Empty cup") {
    s.value = s.elapsed = 0;
    s.running = false;
  } else if (k.startsWith("Tune"))
    s.value = Math.min(205, Math.max(0, s.value + (k === "Tune +" ? 1 : -1)));
  else if (k === d.start || k === "Start") {
    if (blocked(d, q))
      s.message =
        d.id === "gas_hob"
          ? "Open valve"
          : d.guard === "portafilter"
            ? "Lock portafilter"
            : "Close " + d.guard;
    else if ((d.kind === "microwave" || d.kind === "timer") && !s.seconds)
      s.message = "Set a time";
    else if (!s.running) {
      if (d.kind === "brew" && s.value >= d.target!)
        s.message = "Empty cup first";
      else {
        s.running = true;
        if (
          d.kind !== "brew" &&
          (d.id !== "dishwasher" || s.elapsed >= washTime(s))
        )
          s.elapsed = 0;
      }
    }
  } else if (k === "+30 s" || k === "+1 min" || k === "+1 s")
    s.seconds = Math.min(
      5999,
      s.seconds + (k === "+30 s" ? 30 : k === "+1 min" ? 60 : 1),
    );
  else if (!s.running)
    s.seconds = Math.min(5999, Math.ceil(s.seconds) * 10 + Number(k));
  return s;
}
export function faucet(q: Positions) {
  const hot = q.hot ?? 0;
  // Run water defaults to the cold tap until a mix is selected.
  const cold = hot || q.cold ? (q.cold ?? 0) : 1;
  return {
    rate: 3.45 * (hot + cold),
    temperature: (55 * hot + 15 * cold) / (hot + cold),
    cold,
  };
}
function ovenTarget(q: Positions) {
  return 80 + 120 * (q.temperature ?? 0);
}

export function advance(d: Device, prev: State, dt: number, q: Positions) {
  if (!Number.isFinite(dt) || dt < 0) throw Error("Invalid time step");
  if (d.kind === "water" && (prev.running || waterMoving(prev.water))) {
    const { rate, temperature } = faucet(q);
    const water = advanceWater(
      prev.water,
      dt,
      q.spout ?? 0,
      prev.running ? rate : 0,
      temperature,
    );
    const full = water.basin.volume >= 16;
    return {
      ...prev,
      water,
      value: water.basin.volume,
      elapsed: prev.elapsed + dt,
      running: prev.running && !full,
      message: full
        ? "Basin full"
        : prev.message === "Basin full"
          ? ""
          : prev.message,
    };
  }
  if (!prev.running) return prev;
  if (d.id === "espresso_machine") {
    const reason =
      coffeeGuard(prev, q) || (blocked(d, q) ? "Lock portafilter" : "");
    if (reason) return { ...prev, running: false, message: reason };
    const rate = d.target! / d.duration!;
    const dose = Math.min(
      rate * dt,
      d.target! - prev.value,
      prev.coffee.reservoir,
    );
    const value = prev.value + dose;
    const reservoir = prev.coffee.reservoir - dose;
    const message =
      value >= d.target! ? "Complete" : reservoir <= 0 ? "Refill the tank" : "";
    return {
      ...prev,
      value,
      elapsed: value / rate,
      coffee: { ...prev.coffee, reservoir },
      running: !message,
      message,
    };
  }
  const instrument = instrumentFor(d.id);
  if (instrument?.advance) return instrument.advance(prev, dt, q);
  if (d.kind === "hatch") return moveHatch(prev, dt);
  const s = { ...prev };
  if (blocked(d, q))
    return { ...s, running: false, message: "Interlock stopped cycle" };
  if (d.kind === "turntable") {
    rotateStage(s, (dt * stageRPM(s)) / 60);
    return s;
  }
  if (d.kind === "laminator") {
    // Spend two seconds warming up, then feed at 15 mm/s. Reverse runs cold.
    const reverse = s.mode === "reverse";
    const motion = reverse ? dt : Math.max(0, dt - Math.max(0, 2 - s.elapsed));
    s.elapsed += dt;
    const amount = (motion * 0.015) / d.joints.feed;
    s.value = Math.max(0, Math.min(1, s.value + (reverse ? -amount : amount)));
    if (reverse ? s.value <= 1e-8 : s.value >= 1 - 1e-8) {
      s.running = false;
      s.value = reverse ? 0 : 1;
      s.message = reverse ? "Returned" : "Feed complete";
    }
    return s;
  }
  if (d.kind === "chess") {
    const clock = s.source === "left" ? "value" : "seconds";
    s[clock] = Math.max(0, s[clock] - dt);
    if (s[clock] < 1e-8) {
      s[clock] = 0;
      s.running = false;
      s.mode = "flag";
      s.message =
        s.source === "left" ? "Left time expired" : "Right time expired";
    }
    return s;
  }
  const timer =
    d.kind === "telegraph" || d.kind === "microwave" || d.kind === "timer";
  const remaining =
    d.id === "oven" && q.timer > 0
      ? Math.max(0, 60 * q.timer - s.elapsed)
      : timer
        ? s.seconds
        : d.duration
          ? (d.id === "dishwasher" ? washTime(s) : d.duration) - s.elapsed
          : Infinity;
  const delta = Math.min(dt, remaining);
  if (d.kind === "heat" || d.kind === "chill") {
    const open =
      d.kind === "chill" &&
      Object.keys(d.joints).some((k) => (q[k] ?? 0) > 0.02);
    const level =
      d.id === "gas_hob"
        ? (q.valve ?? 0)
        : "dial" in d.joints
          ? 0.3 + 0.7 * (q.dial ?? 0)
          : 1;
    const setting = d.id === "oven" ? ovenTarget(q) : d.target!;
    const target = open ? 0 : (setting + s.coolingOffset - 20) * level;
    s.value = target + (s.value - target) * Math.exp(-delta / 4);
  }
  if (d.id === "dishwasher") {
    const seconds = washTime(s);
    s.wash = washInterval(
      s.wash,
      s.elapsed / seconds,
      (s.elapsed + delta) / seconds,
    );
  }
  s.elapsed += delta;
  electronicTick(d, s, delta);
  if (timer) s.seconds = Math.max(0, s.seconds - delta);
  if (d.kind === "brew")
    s.value = d.target! * Math.min(1, s.elapsed / d.duration!);
  if (remaining - delta < 1e-8) {
    s.running = false;
    s.message = "Complete";
    if (timer) s.seconds = 0;
  }
  return s;
}
function speed(d: Device, q: Positions) {
  return (
    (d.target ?? 0) * ("dial" in d.joints ? 0.25 + 0.75 * (q.dial ?? 0) : 1)
  );
}
export function readout(d: Device, s: State, q: Positions): string {
  const instrument = instrumentFor(d.id);
  if (instrument) return instrument.readout(s, q);
  const result = electronicReadout(d, s);
  if (result !== undefined) return result;
  const on = s.running;
  switch (d.kind) {
    case "response":
      return s.source || "Ready";
    case "scope":
      if (!s.connected) return "OFF";
      return s.hold ? "H " + s.text : scopeReading(q);
    case "throttle":
      return Math.round(s.port * 100) + " | " + Math.round(s.starboard * 100);
    case "hatch":
      return hatchReadout(s);
    case "balance": {
      if (!s.connected) return "OFF";
      const kg = 5 * ((s.hold ? s.value : (q.hook ?? 0)) - s.memory);
      return (
        (s.hold ? "H " : "") +
        (s.shift ? (1000 * kg).toFixed(0) + " g" : kg.toFixed(2) + " kg")
      );
    }
    case "cabinet":
      return cabinetReadout(s);
    case "laminator": {
      const pos = s.count ? s.value : (q.feed ?? 0);
      if (!s.running && pos === 0) return "Ready";
      if (!s.running && pos === 1) return "At output";
      if (s.running && s.mode === "feed" && s.elapsed < 2)
        return "Heat " + Math.floor(50 * s.elapsed) + "%";
      return (
        (!s.running ? "Held" : s.mode === "reverse" ? "Reverse" : "Feed") +
        " " +
        Math.round(90 * pos) +
        " mm"
      );
    }
    case "cellTest":
      return cells[s.channel] + " · " + cellVolts(s).toFixed(2) + " V";
    case "turntable": {
      const angle =
        Math.round(360 * (s.count ? s.turns : (q.platter ?? 0))) % 360;
      return (
        String(angle).padStart(3, "0") +
        "° " +
        (s.mode === "reverse" ? "CW" : "CCW") +
        " " +
        stageRPM(s) +
        " RPM"
      );
    }
    case "ticket":
      return "A " + String(s.value + 1).padStart(3, "0");
    case "chess": {
      const time = (seconds: number) =>
        [Math.floor(Math.ceil(seconds) / 60), Math.ceil(seconds) % 60]
          .map((n) => String(n).padStart(2, "0"))
          .join(":");
      if (!s.mode) return "05:00   05:00";
      const arrow = s.running ? (s.source === "left" ? "◀" : "▶") : "Ⅱ";
      return time(s.value) + " " + arrow + " " + time(s.seconds);
    }
    case "telegraph":
      return s.text || "Ready";
    case "keyboard":
    case "keypad":
    case "mouse":
      return s.text + (s.shift ? " ⇧" : "") || "Ready";
    case "calculator":
      return (s.text || "0") + (s.operator ? " " + s.operator : "");
    case "scale":
      return s.shift
        ? ((s.value - s.memory) / 28.3495).toFixed(2) + " oz"
        : s.value - s.memory + " g";
    case "camera":
      return s.value + " frames · Flash " + (s.shift ? "on" : "off");
    case "microwave":
    case "timer":
      return [Math.floor(Math.ceil(s.seconds) / 60), Math.ceil(s.seconds) % 60]
        .map((n) => String(n).padStart(2, "0"))
        .join(":");
    case "water": {
      const { rate, temperature } = faucet(q);
      return (
        (on
          ? rate.toFixed(1) + " L/min · " + Math.round(temperature) + " °C"
          : "Off") +
        " · Basin " +
        s.value.toFixed(2) +
        " L" +
        (s.value ? " · " + Math.round(s.water.basin.temperature) + " °C" : "")
      );
    }
    case "brew":
      return Math.round(s.value) + " mL";
    case "wash":
      if (d.id === "dishwasher" && d.joints.spray_arm) {
        if (!on)
          return s.elapsed >= washTime(s) - 1e-8
            ? racks.some(
                (r) =>
                  s.wash[r].loaded &&
                  Math.min(s.wash[r].washed, s.wash[r].rinsed) < 0.999999,
              )
              ? "Partial"
              : "Clean"
            : s.elapsed
              ? "Paused"
              : s.source || "Normal";
        const progress = s.elapsed / washTime(s);
        return progress < 5 / 12 ? "Wash" : progress < 0.75 ? "Rinse" : "Dry";
      }
      return !on
        ? s.message === "Complete"
          ? "Clean"
          : "Idle"
        : s.elapsed < 25
          ? "Wash"
          : s.elapsed < 45
            ? "Rinse"
            : "Dry";
    case "radio":
      return on ? (87.5 + s.value / 10).toFixed(1) + " MHz" : "OFF";
    case "chill":
    case "heat": {
      if (d.id === "oven") {
        const seconds = Math.ceil(
          Math.max(0, 60 * (q.timer ?? 0) - (on ? s.elapsed : 0)),
        );
        return (
          (on || s.message === "Complete"
            ? Math.round(20 + s.value) + " °C"
            : "Off") +
          " · Set " +
          Math.round(ovenTarget(q)) +
          " °C · " +
          (seconds ? seconds + " s" : "Untimed")
        );
      }
      return !on && s.message !== "Complete"
        ? "OFF"
        : Math.round(20 + s.value) + " °C";
    }
    case "motor":
      return on ? Math.round(speed(d, q)) + " rpm" : "OFF";
    case "meter":
      return on
        ? d.id === "battery_tester"
          ? "1.50 V"
          : (12 * (q.dial ?? 0)).toFixed(1) + " V"
        : "OFF";
    case "linear":
    case "screw":
      return (
        Math.round(
          (1000 * (d.joints.ram ?? d.joints.carriage) * s.elapsed) /
            d.duration!,
        ) + " mm"
      );
    default:
      return on ? "ON" : "OFF";
  }
}
export function pose(d: Device, s: State, q: Positions, down = ""): Positions {
  const out = { ...q };
  if (d.kind === "water") {
    out.cold = s.running ? faucet(q).cold : 0;
    out.hot = s.running ? (q.hot ?? 0) : 0;
    return out;
  }
  if (d.id === "microwave" || d.id === "dishwasher") {
    const key = "press_" + down;
    if (key in d.joints) out[key] = 1;
    const rotor = d.id === "microwave" ? "turntable" : "spray_arm";
    if (rotor in d.joints && s.elapsed > 0 && (s.running || !(rotor in q))) {
      const t =
        rotor === "turntable"
          ? s.elapsed / 10
          : 1 -
            Math.abs(1 - ((Math.min(s.elapsed, washTime(s) * 0.75) / 2) % 2));
      out[rotor] = rotor === "turntable" ? t % 1 : t;
    }
    return out;
  }
  const instrument = instrumentFor(d.id);
  if (instrument) {
    Object.assign(out, instrument.pose?.(s, q));
    for (const { key, action } of instrument.controls)
      if (key) out[key] = Number(d.bindings[down] === action);
    return out;
  }
  if (d.kind === "response") {
    const needle = ["", "Red", "Amber", "Blue"].indexOf(s.source) / 3;
    const selected = down.split("_")[0];
    return {
      needle,
      red: Number(selected === "red"),
      amber: Number(selected === "amber"),
      blue: Number(selected === "blue"),
      clear: Number(selected === "clear"),
    };
  }
  if (d.kind === "scope") {
    out.power = Number(down === "power_cap");
    out.capture = Number(down === "capture_cap");
    return out;
  }
  if (d.kind === "throttle")
    return {
      port: s.port,
      starboard: s.starboard,
      match: Number(down === "match_cap"),
      idle: Number(down === "idle_cap"),
    };
  if (d.kind === "hatch") return hatchPose(s, down);
  if (d.kind === "balance" && s.count) {
    for (const name of ["power", "zero", "units", "hold"])
      out[name] = Number(down === name + "_pad");
  }
  if (d.kind === "cabinet") return cabinetPose(s, down);
  if (d.kind === "laminator") {
    out.lower = out.upper = out.feed = s.count ? s.value : (q.feed ?? 0);
    for (const key of ["run", "reverse", "stop"])
      out[key] = down === key + "_cap" ? 1 : s.count ? 0 : (q[key] ?? 0);
    return out;
  }
  if (!s.count) return out;
  if (d.kind === "turntable") {
    out.platter = s.turns;
    for (const key of Object.keys(d.joints)) {
      if (key !== "platter") out[key] = Number(down === key + "_key");
    }
  }
  if (d.kind === "cellTest") {
    out.sample = s.channel / 2;
    out.test = Number(s.running);
    out.needle = cellVolts(s) / 1.5;
  }
  if (d.kind === "ticket") out.ticket = Number(s.hold);
  if (d.kind === "chess") {
    out.left = Number(s.running && s.source === "right");
    out.right = Number(s.running && s.source === "left");
    out.pause = Number(!s.running && s.mode === "game");
  }
  if (d.kind === "telegraph") {
    out.dot = Number(s.running && s.last === "Dot");
    out.dash = Number(s.running && s.last === "Dash");
  }
  if (d.joints.control) out.control = Number(s.running);
  if (d.id === "slot_toaster" && s.running) out.carriage = 1;
  if (d.kind === "linear") out.carriage = s.elapsed / d.duration!;
  if (d.kind === "screw") out.shaft = out.ram = s.elapsed / d.duration!;
  if (d.kind === "motor" && d.joints.shaft) {
    // Slow the preview to avoid strobing. Round trips end on a full turn.
    const turns = Math.max(1, Math.floor(d.joints.shaft / (2 * Math.PI)));
    out.shaft =
      (((s.elapsed * Math.min(1.5, speed(d, q) / 60)) % turns) * 2 * Math.PI) /
      d.joints.shaft;
  }
  if (d.kind === "radio" && d.joints.tuner) out.tuner = s.value / 205;
  return out;
}
