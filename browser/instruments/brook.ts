import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

// A short controlled pulse for repeatable taps. The dose is estimated at
// nominal supply pressure. L2 models the tanks and the spring mechanically.
const flow = 69.56;
function valve(s: State, value: number, mode = "manual"): State {
  return { ...s, value, mode, elapsed: 0, running: value > 0 };
}
export const brook = {
  id: "brook_paw_fountain",
  kind: "fountain",
  controls: [
    { action: "Tap", part: "pad" },
    { action: "Hold down", part: "pedal" },
    { action: "Release", part: "valve_seat" },
  ],
  guidance:
    "Tap depresses the pedal for 0.3 seconds. Hold down or set Valve to keep dispensing. Release stops flow. The panel estimates total delivery at constant pressure, up to 15 L.",
  press(s, action) {
    if (action === "Release") return valve(s, 0);
    if (s.memory >= 15000) return { ...s, message: "Supply empty" };
    return valve(s, 1, action === "Tap" ? "tap" : "manual");
  },
  advance(s, dt) {
    const tap = s.mode === "tap";
    const seconds = tap ? Math.min(0.3 - s.elapsed, dt) : dt;
    const elapsed = s.elapsed + seconds;
    const memory = Math.min(15000, s.memory + seconds * s.value * flow);
    const next = { ...s, elapsed, memory };
    return (tap && elapsed >= 0.3) || memory >= 15000 ? valve(next, 0) : next;
  },
  readout: (s) => Math.round(s.memory) + " mL",
  pose: (s) => ({ valve: s.value }),
  move: (s, name, value) =>
    name === "valve" && s.memory < 15000 ? valve(s, value) : s,
} as const satisfies Instrument;
