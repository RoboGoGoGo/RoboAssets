import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, k: string, x: number) {
  return k === "valve" ? { ...s, value: x, running: false } : s;
}
export const shoal = {
  id: "shoal_float_valve",
  kind: "floatValve",
  controls: [
    { action: "Lower float", part: "float" },
    { action: "Lower float", part: "equator" },
    { action: "Raise float", part: "arm" },
    { action: "Refill or pause", part: "valve_case" },
    { action: "Refill or pause", part: "face" },
  ],
  guidance:
    "Lower the float to simulate drawdown. Refill or pause lets the float rise as the valve closes. The display shows the remaining volume to the illustrative 400 mL setpoint. Raise float shuts it off directly.",
  move,
  press(s, k) {
    if (k === "Lower float") return move(s, "valve", 1);
    if (k === "Raise float") return move(s, "valve", 0);
    return { ...s, running: s.value > 0 && !s.running };
  },
  pose: (s) => ({ valve: s.value }),
  advance(s, dt) {
    const gap = s.value * Math.exp(-dt * 0.72);
    return gap < 0.0025
      ? { ...s, value: 0, running: false }
      : { ...s, value: gap };
  },
  readout: (s) => (s.value ? Math.ceil(400 * s.value) + " mL LOW" : "FULL"),
} as const satisfies Instrument;
