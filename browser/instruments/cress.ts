import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function setFlow(s: State, x: number) {
  return {
    ...s,
    value: x,
    running: x > 0,
    elapsed: x && s.running ? s.elapsed : 0,
  };
}
export const cress = {
  id: "cress_irrigation_timer",
  kind: "irrigationTimer",
  emitter: "lamp",
  controls: [
    { action: "Seconds", key: "time", part: "time_cap" },
    { action: "Run / close", key: "run", part: "run_cap" },
    { action: "Turn valve", part: "wing" },
    { action: "Turn valve", part: "hub" },
  ],
  guidance:
    "Choose 10, 20 or 30 seconds while closed. Run opens fully. Drag Valve to vary the opening during the countdown. Press Run again to close early. The display is a timer. Water transfer is available in Python L2.",
  press(s, key) {
    if (key === "Seconds")
      return s.running
        ? { ...s, message: "Close the valve before changing duration" }
        : { ...s, memory: (s.memory + 1) % 3 };
    if (key === "Turn valve") return setFlow(s, s.value > 0 ? 0 : 0.5);
    return setFlow(s, s.running ? 0 : 1);
  },
  move: (s, key, x) => (key === "valve" ? setFlow(s, x) : s),
  pose: (s) => ({ valve: s.value }),
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    return elapsed >= 10 * (s.memory + 1) ? setFlow(s, 0) : { ...s, elapsed };
  },
  readout: (s) =>
    Math.ceil(10 * (s.memory + 1) - s.elapsed) + (s.running ? " RUN" : " SEC"),
} as const satisfies Instrument;
