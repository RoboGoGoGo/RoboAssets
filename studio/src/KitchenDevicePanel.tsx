import { washView, washActions, racks, type Rack } from "../../browser/wash";
import { DishwasherPanel } from "./DishwasherPanel";
import { waterMoving, waterActions } from "../../browser/water";
import { EspressoPanel } from "./EspressoPanel";
import { SinkPanel } from "./SinkPanel";
import { useEffect, useMemo, useState } from "react";
import {
  advance,
  coffeeActions,
  initial,
  pose,
  press,
  readout,
  type Device,
  type Positions,
} from "../../browser/devices";
import { kitchenLabel } from "./kitchen";

export function useKitchenDevice(
  device: Device | undefined,
  action: string,
  amount: number,
  inspect?: () => void,
  rackStock?: Rack[],
) {
  const washer = device?.id === "dishwasher";
  function fresh() {
    const s = initial();
    for (const r of rackStock ?? []) s.wash[r].loaded = true;
    return s;
  }
  const [state, set] = useState(fresh);
  const [down, hold] = useState("");
  useEffect(() => {
    if (!down) return;
    const timer = setTimeout(() => hold(""), 180);
    return () => clearTimeout(timer);
  }, [down, state.count]);
  const [knobs, turn] = useState<Positions>({});
  const espresso = device?.id === "espresso_machine";
  const controls = espresso
    ? ["water_tank", "portafilter", "steam_wand"]
    : device?.id === "sink"
      ? ["hot", "cold"]
      : device?.id === "oven"
        ? ["temperature", "timer"]
        : [];
  const prefix = device?.id + " / ";
  const joint = action.startsWith(prefix) ? action.slice(prefix.length) : "";
  const position = joint ? amount : 0;
  const q = useMemo<Positions>(
    () => (joint ? { [joint]: position, ...knobs } : knobs),
    [joint, position, knobs],
  );
  function reset() {
    set(fresh());
    hold("");
    turn({});
  }
  useEffect(reset, [device, rackStock]);
  function run(key: string) {
    if (!device) return;
    if (device.kind === "water" && key === "Stop") turn({});
    if (washer)
      hold(
        Object.keys(device.bindings).find((k) => device.bindings[k] === key) ??
          "",
      );
    set((s) => press(device, s, key, q));
  }
  function adjust(key: string, value: number) {
    const current =
      device?.kind === "water"
        ? { hot: levels[prefix + "hot"], cold: levels[prefix + "cold"] }
        : knobs;
    const next: Positions = { ...current, [key]: value };
    if (washer) {
      if (key.endsWith("_rack") && value) next.door = 1;
      if (key === "door" && value < 1) next.lower_rack = next.upper_rack = 0;
      set((s) => advance(device, s, 0, next));
    }
    turn(next);
    if (device?.kind === "water")
      set((s) =>
        press(device, s, next.hot || next.cold ? "Run water" : "Stop", next),
      );
  }
  const moving =
    state.running || (device?.kind === "water" && waterMoving(state.water));
  const pouring = !!state.water.pour;
  useEffect(() => {
    if (!device || !moving) return;
    let last = performance.now();
    const tick = () => {
      const now = performance.now();
      const dt = (now - last) / 1000;
      last = now;
      set((s) => advance(device, s, dt, q));
    };
    tick();
    const timer = setInterval(
      tick,
      pouring || washer
        ? 40
        : device.kind === "water"
          ? 120
          : device.kind === "motor"
            ? 80
            : 250,
    );
    return () => clearInterval(timer);
  }, [device, q, moving, pouring, washer]);
  // Only update the 3D pose when a moving control changes. A running
  // compressor or volume reading can refresh the panel independently.
  const positionState =
    washer || espresso || device?.kind === "motor" || device?.kind === "water"
      ? state
      : undefined;
  const running = state.running;
  const levels = useMemo(() => {
    const output: Positions = {};
    if (washer || espresso || device?.id === "oven" || device?.id === "sink") {
      for (const [name, value] of Object.entries(knobs))
        output[prefix + name] = value;
    }
    if (
      device &&
      (washer || running || espresso || device.kind === "water") &&
      device.kind !== "chill"
    ) {
      const current = positionState ?? { ...initial(), running };
      for (const [name, value] of Object.entries(
        pose(device, current, q, down),
      ))
        output[prefix + name] = value;
      if (espresso) {
        output[prefix + "millilitres"] = current.value;
        output[prefix + "reservoir"] = current.coffee.reservoir;
        output[prefix + "cupX"] = current.coffee.cupX ?? -1;
      }
      if (device.kind === "water") {
        output[prefix + "flow"] =
          (output[prefix + "hot"] ?? 0) + (output[prefix + "cold"] ?? 0);
        output[prefix + "litres"] = current.value;
      }
    }
    return output;
  }, [
    device,
    running,
    positionState,
    q,
    prefix,
    knobs,
    espresso,
    washer,
    down,
  ]);
  if (!device) return;
  return {
    levels,
    wash: washer ? washView(state, readout(device, state, q)) : undefined,
    water: device.kind === "water" ? state.water : undefined,
    dials: Object.fromEntries(
      (washer
        ? [
            "door",
            ...racks,
            ...Object.keys(device.bindings).map((k) => "press_" + k),
          ]
        : controls
      ).map((key) => [
        prefix + key,
        (value: number) => {
          if (washer && key.startsWith("press_")) {
            if (value >= 0.65) run(device.bindings[key.slice(6)]);
          } else adjust(key, value);
        },
      ]),
    ),
    panel: (
      <div
        className={
          espresso ? "kitchen-fields espresso-controls" : "kitchen-fields"
        }
        role="group"
        aria-label={kitchenLabel(device.id)}
      >
        <span>
          <strong>{kitchenLabel(device.id)}</strong> ·{" "}
          {readout(device, state, q)}
          {state.message && " · " + state.message}
        </span>
        {(espresso || washer) && (
          <button className="btn" onClick={inspect}>
            {washer ? "Inspect dishwasher" : "Inspect machine"}
          </button>
        )}
        {controls.map((key) => (
          <label key={key}>
            {kitchenLabel(key)}
            <input
              type="range"
              min={0}
              max={1}
              step={0.01}
              value={
                device.kind === "water"
                  ? (levels[prefix + key] ?? 0)
                  : (q[key] ?? 0)
              }
              onChange={(e) => adjust(key, Number(e.target.value))}
            />
          </label>
        ))}
        <div
          className={espresso ? "espresso-shot" : undefined}
          style={espresso ? undefined : { display: "contents" }}
        >
          {device.actions
            .filter((k) => device.kind !== "water" || !waterActions.includes(k))
            .filter((k) => !washer || !washActions.includes(k))
            .filter((k) => !espresso || !coffeeActions.includes(k))
            .map((key) => (
              <button
                key={key}
                className="btn"
                disabled={
                  key === "Stop"
                    ? !state.running &&
                      !(washer && readout(device, state, q) === "Paused")
                    : key === device.start && state.running
                }
                onClick={() => run(key)}
              >
                {key}
              </button>
            ))}
        </div>
        {washer && (
          <DishwasherPanel
            state={state}
            q={q}
            run={run}
            toggle={(name) => adjust(name, q[name] >= 0.5 ? 0 : 1)}
          />
        )}
        {espresso && (
          <EspressoPanel
            coffee={state.coffee}
            travel={q.water_tank ?? 0}
            run={(key) => set((s) => press(device, s, key, q))}
            moveTank={(v) => adjust("water_tank", v)}
          />
        )}
        {device.kind === "water" && (
          <SinkPanel
            water={state.water}
            spout={q.spout ?? 0}
            run={(key) => set((s) => press(device, s, key, q))}
          />
        )}
        <button className="btn" onClick={reset}>
          Reset cycle
        </button>
      </div>
    ),
  };
}
