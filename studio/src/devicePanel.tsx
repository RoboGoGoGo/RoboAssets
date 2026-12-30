import { washActions, washView } from "../../browser/wash";
import { DishwasherPanel } from "./DishwasherPanel";
import { waterMoving, waterActions } from "../../browser/water";
import { EspressoPanel } from "./EspressoPanel";
import { SinkPanel } from "./SinkPanel";
import { instrumentFor } from "../../browser/instruments/index.ts";
import { hatchKeys, slideHatch } from "../../browser/parcelHatch.ts";
import { cabinetKeys, moveDoor } from "../../browser/keyCabinet.ts";
import { useEffect, useMemo, useRef, useState, type RefObject } from "react";
import { zipSync, strToU8 } from "fflate";
import {
  advance,
  bindDevice,
  coffeeActions,
  cells,
  initial,
  pose,
  press,
  readout,
  type Positions,
} from "../../browser/devices.ts";
import { download, type Asset } from "./assets";
import type { Item } from "./catalog";
import type { Settings, Viewer } from "./viewer";

type Recorder = RefObject<((action: object) => void) | undefined>;
export function useDevice(
  item: Item,
  asset: Asset | undefined,
  q: Positions,
  actions: Recorder,
) {
  const device = useMemo(
    () =>
      item.kind === "model" && asset?.model
        ? bindDevice(item, asset.model)
        : undefined,
    [item, asset],
  );
  const instrument = device && instrumentFor(device.id);
  const [state, set] = useState(initial);
  const [down, hold] = useState("");
  const held = useRef(new Set<string>());
  useEffect(() => {
    if (!down) return;
    const timer = setTimeout(() => hold(""), 180);
    return () => clearTimeout(timer);
  }, [down, state.count]);
  const moving =
    state.running || (device?.kind === "water" && waterMoving(state.water));
  const pouring = !!state.water.pour;
  useEffect(() => {
    if (!device || !moving) return;
    set((s) => advance(device, s, 0, q));
    let last = performance.now();
    const timer = setInterval(
      () => {
        const now = performance.now();
        const dt = (now - last) / 1000;
        last = now;
        set((s) => advance(device, s, dt, q));
      },
      pouring ||
        instrument?.advance ||
        device.rotor ||
        device.joints.turntable ||
        device.joints.spray_arm ||
        device.kind === "motor" ||
        device.kind === "turntable" ||
        device.kind === "hatch" ||
        device.kind === "laminator" ||
        device.kind === "cellTest"
        ? 50
        : 150,
    );
    return () => clearInterval(timer);
  }, [device, instrument, moving, pouring, q]);
  const fractions = useMemo(
    () => (device ? pose(device, state, q, down) : q),
    [device, state, q, down],
  );
  if (!device) return;
  const text = readout(device, state, fractions);
  function run(k: string, part?: string) {
    actions.current?.({
      kind: "press",
      key: k,
      part,
      source: part ? "mesh" : "control",
    });
    set((s) => press(device!, s, k, q));
    hold(
      part ??
        Object.keys(device!.bindings).find((p) => device!.bindings[p] === k) ??
        "",
    );
  }
  function manual(next: Positions) {
    if (!Object.keys(next).length) {
      held.current.clear();
      actions.current?.({ kind: "reset" });
      set(initial());
      hold("");
      return;
    }
    if (
      device!.start &&
      device!.joints.control &&
      next.control !== fractions.control
    ) {
      if (next.control >= 0.5 && !state.running) run(device!.start);
      if (next.control < 0.5 && state.running) run("Stop");
    }
    if (device!.kind === "water") {
      if (
        (next.hot ?? 0) !== (fractions.hot ?? 0) ||
        (next.cold ?? 0) !== (fractions.cold ?? 0)
      ) {
        const on = !!(next.hot || next.cold);
        if (on !== state.running) run(on ? "Run water" : "Stop");
      }
      return;
    }
    if (device!.id === "microwave" || device!.id === "dishwasher") {
      // A physical pulse crosses the same activation threshold as a native key.
      for (const [part, action] of Object.entries(device!.bindings)) {
        const joint = "press_" + part;
        if ((next[joint] ?? 0) <= 0.25) held.current.delete(joint);
        if (next[joint] >= 0.65 && !held.current.has(joint)) {
          held.current.add(joint);
          set((s) => press(device!, s, action, next));
        }
      }
      return;
    }
    // Other sliders include the current spring-key pose while it releases.
    const pressed = (key: string) =>
      next[key] >= 0.99 && (fractions[key] ?? 0) < 0.99;
    if (instrument) {
      for (const [joint, value] of Object.entries(next)) {
        if (value !== fractions[joint] && instrument.move)
          set((s) => instrument.move!(s, joint, value));
      }
      for (const { key, action } of instrument.controls)
        if (key && pressed(key)) run(action);
      return;
    }
    if (device!.kind === "response") {
      for (const action of device!.actions) {
        const key = action.toLowerCase();
        if (pressed(key)) run(action);
      }
    }
    if (device!.kind === "scope") {
      if (pressed("power")) run("Power");
      if (pressed("capture")) run("Hold");
    }
    if (device!.kind === "throttle") {
      for (const lever of ["port", "starboard"] as const) {
        const value = next[lever];
        if (value !== undefined && value !== fractions[lever])
          set((s) => ({ ...s, [lever]: value }));
      }
      if (pressed("match")) run("Sync");
      if (pressed("idle")) run("Idle");
    }
    if (device!.kind === "hatch") {
      for (const side of ["front", "rear"]) {
        if (next[side] !== undefined && next[side] !== fractions[side])
          set((s) => slideHatch(s, side, next[side]));
      }
      for (const [joint, action] of Object.entries(hatchKeys)) {
        if (pressed(joint)) run(action, joint + "_cap");
      }
    }
    if (device!.kind === "balance") {
      for (const [part, action] of Object.entries(device!.bindings)) {
        const joint = part.slice(0, -4);
        if (pressed(joint)) run(action);
      }
    }
    if (device!.kind === "cabinet") {
      if (next.door !== undefined && next.door !== fractions.door)
        set((s) => moveDoor(s, next.door));
      if (next.release !== undefined && next.release !== fractions.release) {
        if (next.release < 0.5 && state.hold) run("Lock");
        if (next.release >= 0.5 && !state.hold)
          set((s) => ({ ...s, message: "Enter 314 first" }));
      }
      for (const [joint, action] of Object.entries(cabinetKeys))
        if (pressed(joint)) run(action);
    }
    if (device!.kind === "laminator") {
      for (const j of ["feed", "upper", "lower"]) {
        if (next[j] !== undefined && next[j] !== fractions[j]) {
          set((s) => ({
            ...s,
            running: false,
            count: s.count || 1,
            message: "Manual feed",
            value: next[j],
          }));
          break;
        }
      }
      for (const [part, key] of Object.entries(device!.bindings)) {
        const joint = part.slice(0, -4);
        if (pressed(joint)) run(key);
      }
    }
    if (device!.kind === "cellTest") {
      if (next.sample !== undefined && next.sample !== fractions.sample)
        run(cells[Math.round(2 * next.sample)]);
      else if (next.test >= 0.99 && !state.running) run("Test");
      else if (next.test <= 0.01 && state.running) run("Stop");
    }
    if (device!.kind === "turntable") {
      if (next.platter !== undefined && next.platter !== fractions.platter)
        set((s) => ({ ...s, running: false, turns: next.platter }));
      for (const [part, key] of Object.entries(device!.bindings)) {
        const joint = part.slice(0, -4);
        if (pressed(joint)) run(key);
      }
    }
    if (device!.kind === "ticket") {
      if (next.ticket >= 0.99 && !state.hold) run("Pull ticket");
      if (next.ticket <= 0.01 && state.hold) run("Return ticket");
    }
    if (device!.kind === "chess") {
      for (const [key, action] of [
        ["left", "Left paddle"],
        ["right", "Right paddle"],
        ["pause", "Pause / resume"],
      ]) {
        if (pressed(key)) run(action);
      }
    }
    if (device!.kind === "telegraph") {
      for (const [key, action] of [
        ["dot", "Dot"],
        ["dash", "Dash"],
      ]) {
        if (pressed(key)) run(action);
      }
    }
    if (device!.joints.tuner && next.tuner !== fractions.tuner)
      set((s) => ({ ...s, value: 205 * next.tuner }));
  }
  return {
    device,
    state,
    run,
    manual,
    reset: () => {
      held.current.clear();
      actions.current?.({ kind: "reset" });
      set(initial());
      hold("");
    },
    fractions,
    feedback: {
      text,
      wash: device.id === "dishwasher" ? washView(state) : undefined,
      coffee: device.id === "espresso_machine" ? state.coffee : undefined,
      water: device.kind === "water" ? state.water : undefined,
      down,
      on:
        instrument?.illuminated?.(state) ??
        (device.kind === "response"
          ? Boolean(state.source)
          : device.kind === "scope"
            ? state.connected
            : device.kind === "cabinet"
              ? state.hold
              : state.running),
      value: state.value,
      brightness: state.brightness,
      tone: state.tone,
      turns: state.turns,
    },
  };
}

type Session = NonNullable<ReturnType<typeof useDevice>>;
export function DevicePanel({
  session,
  moveTank,
  moveRack,
  reset,
}: {
  session: Session;
  moveTank: () => void;
  moveRack: (name: string) => void;
  reset: () => void;
}) {
  const { device, state, run, feedback } = session;
  return (
    <section
      className="inspector-section device-panel"
      aria-label="Device controls"
    >
      <div className="section-head">
        <h2>Operate</h2>
        <button className="reset" onClick={reset}>
          Reset device
        </button>
      </div>
      <output data-running={state.running}>{feedback.text}</output>
      <div className="robot-poses">
        {device.actions
          .filter((k) => device.id !== "dishwasher" || !washActions.includes(k))
          .filter((k) => device.kind !== "water" || !waterActions.includes(k))
          .filter(
            (k) =>
              device.id !== "espresso_machine" || !coffeeActions.includes(k),
          )
          .map((k) => (
            <button
              type="button"
              className="btn"
              key={k}
              onClick={() => run(k)}
              disabled={
                k === "Stop"
                  ? !state.running &&
                    !(device.id === "dishwasher" && feedback.text === "Paused")
                  : state.running && (k === device.start || k === "Start")
              }
            >
              {k}
            </button>
          ))}
      </div>
      {device.id === "dishwasher" && (
        <DishwasherPanel
          state={state}
          q={session.fractions}
          run={run}
          toggle={moveRack}
        />
      )}
      {device.kind === "water" && (
        <SinkPanel
          water={state.water}
          spout={session.fractions.spout ?? 0}
          run={run}
        />
      )}
      {device.id === "espresso_machine" && (
        <EspressoPanel
          coffee={state.coffee}
          travel={session.fractions.water_tank ?? 0}
          run={run}
          moveTank={moveTank}
        />
      )}
      <p role="status">
        {state.message ||
          (state.running
            ? "Running"
            : state.last
              ? "Last input · " + state.last
              : "Ready")}
      </p>
      <p>
        {device.id === "espresso_machine"
          ? "Lock the portafilter and center the cup for a 40 mL shot. Remove the tank to refill it. "
          : device.kind === "water"
            ? "Turn the taps or choose Run water. Swing the spout to change where the water lands. "
            : device.actions.includes("Colder")
              ? "Set the temperature here. Select a door or drawer on the model to open it. "
              : Object.keys(device.bindings).length > 0
                ? "Use the buttons or select a control on the model. "
                : "Panel controls only. "}
        {device.rotor
          ? "Blade motion is a visual preview. The physical mesh stays rigid. "
          : null}
        {instrumentFor(device.id)?.guidance}
        {device.kind === "response"
          ? "The first pad sets the pointer and lights the indicator. Clear unlocks the pads and parks the pointer. "
          : null}
        {device.kind === "scope"
          ? "Power the light, center a target with Scan and lower the head using Focus. Hold freezes the readout. The targets use simulated focus. "
          : null}
        {device.kind === "throttle"
          ? "Set port and starboard power independently in percent. Sync copies port to starboard once. Idle returns both to zero. "
          : null}
        {device.kind === "hatch"
          ? "Close one shutter before raising the other. Stop holds the current position. Keep the opening clear when closing. "
          : null}
        {device.kind === "balance"
          ? "Power on and pull Hook. Tare sets the current extension as zero. Hold freezes the reading while the hook moves. "
          : null}
        {device.kind === "cabinet"
          ? "Use the training code 314 to retract the catch. Pull the handle or drag Door. Close the door before locking. "
          : null}
        {device.kind === "laminator"
          ? "Feed warms for two seconds before moving the badge. Reverse returns it without heating. Stop holds it in place. "
          : null}
        {device.kind === "cellTest"
          ? "Select a simulated cell and press Test. The needle returns to zero after two seconds. Changing the cell releases the button. "
          : null}
        {device.kind === "turntable"
          ? "RPM cycles through 3, 6 and 12. Step pauses the motor and advances 15 degrees in the selected direction. Drag Platter to position by hand. "
          : null}
        {device.kind === "ticket"
          ? "Pull the stub, then select the extended paper to take a number. Return leaves the queue unchanged. "
          : null}
        {device.kind === "chess"
          ? "Press your paddle to start the other player's clock. The center key pauses and resumes the game. "
          : null}
        {device.kind === "telegraph"
          ? "Press the left paddle for a dot or the right for a dash. Clear erases the signal history. "
          : null}
        {device.kind === "charger"
          ? "Connect adds a simulated battery. Stop disconnects it. "
          : null}
        {device.kind === "probe" ? "Sample advances a test signal. " : null}
        {device.kind === "camera"
          ? "Capture counts frames. Use Scene capture for images. "
          : null}
        Simulated outputs are estimates.
      </p>
    </section>
  );
}

export function CapturePanel({
  actions,
  item,
  viewer,
  settings,
  session,
}: {
  actions: Recorder;
  item: Item;
  viewer: Viewer;
  settings: Settings;
  session?: Session;
}) {
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(false);
  const unavailable =
    settings.mode !== "solid" ||
    !!settings.explode ||
    settings.isolate ||
    settings.driving ||
    settings.dropping ||
    settings.gripping;
  const [instruction, setInstruction] = useState("");
  const [before, setBefore] = useState<{
    frame: ReturnType<typeof frame>;
    events: object[];
    time: number;
  }>();
  useEffect(
    () => () => {
      actions.current = undefined;
    },
    [actions],
  );
  function frame() {
    viewer.apply(settings);
    const { png, ...camera } = viewer.capture();
    const record = {
      schema: "roboassets-observation/1",
      id: item.name,
      kind: item.kind,
      origin: item.kind === "model" ? item.quality?.origin : undefined,
      review: item.kind === "model" ? item.quality?.review : undefined,
      device: session?.device,
      state: session?.state,
      feedback: settings.feedback,
      fractions: settings.fractions,
      edits: settings.edits,
      roomView: settings.roomView,
      camera,
    };
    return { png, record };
  }
  function capture() {
    const { png, record } = frame();
    download(
      zipSync(
        {
          "rgb.png": png,
          "observation.json": strToU8(JSON.stringify(record, null, 2)),
        },
        { level: 0 },
      ),
      item.name + "-observation.zip",
    );
  }
  function pair() {
    const time = performance.now();
    if (!before) {
      const events: object[] = [];
      setBefore({ frame: frame(), time, events });
      actions.current = (action) =>
        events.push({ ms: performance.now() - time, ...action });
      return;
    }
    const after = frame();
    const record = {
      schema: "roboassets-transition/1",
      instruction: instruction.trim(),
      durationMs: time - before.time,
      actions: before.events,
      before: before.frame.record,
      after: after.record,
    };
    download(
      zipSync(
        {
          "before.png": before.frame.png,
          "after.png": after.png,
          "transition.json": strToU8(JSON.stringify(record, null, 2)),
        },
        { level: 0 },
      ),
      item.name + "-transition.zip",
    );
    cancel();
  }
  function cancel() {
    actions.current = undefined;
    setBefore(undefined);
  }
  async function save() {
    setSaving(true);
    setError(false);
    try {
      download(await viewer.visual(), item.name + "-posed.glb");
    } catch (err) {
      console.error("Pose export failed", err);
      setError(true);
    } finally {
      setSaving(false);
    }
  }
  return (
    <section className="inspector-section">
      <h2>Scene capture</h2>
      <label className="capture-task">
        Task instruction
        <input
          value={instruction}
          placeholder="Start a ten-second cycle"
          onChange={(e) => setInstruction(e.target.value)}
        />
      </label>
      <div className="robot-poses">
        <button
          className="btn"
          disabled={unavailable || !instruction.trim()}
          onClick={pair}
        >
          {before ? "Save after and download pair" : "Capture before"}
        </button>
        {before && (
          <button className="btn" onClick={cancel}>
            Discard pair
          </button>
        )}
      </div>
      {before && (
        <p role="status">
          Before image saved locally. Operate the model, then capture the
          result.
        </p>
      )}
      <div className="robot-poses">
        <button className="btn" disabled={unavailable} onClick={capture}>
          Save image and state
        </button>
        <button className="btn" disabled={unavailable || saving} onClick={save}>
          {saving ? "Exporting…" : "Save posed GLB"}
        </button>
      </div>
      <p>
        {unavailable
          ? "Return to the complete solid view and stop motion tests to capture."
          : "The image includes camera and action data in a separate JSON file. The GLB is a visual snapshot in metres."}
      </p>
      {error && (
        <p role="alert">
          Could not export this pose. The original file is available below.
        </p>
      )}
    </section>
  );
}
