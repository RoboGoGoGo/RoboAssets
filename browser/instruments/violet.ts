import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function slide(s: State, x: number) {
  return { ...s, value: x, running: s.running && x === 0 };
}
export const violet = {
  id: "violet_fabric_shaver",
  kind: "lintShaver",
  emitter: "pilot",
  controls: [
    { action: "Power", part: "power_key", key: "power" },
    { action: "Lint cup", part: "tab" },
    { action: "Lint cup", part: "front" },
  ],
  guidance:
    "Seat the cup and press Power. Watch the marked vane under the foil. Lint cup pulls the tray out and stops the motor. Reseat it and press Power to restart.",
  press(s, key) {
    if (key === "Lint cup") return slide(s, s.value ? 0 : 1);
    return s.value
      ? { ...s, message: "Seat the lint cup before starting" }
      : { ...s, running: !s.running };
  },
  move(s, key, x) {
    if (key === "cup") return slide(s, x);
    if (key === "cutter") return { ...s, turns: x, running: false };
    return s;
  },
  pose: (s) => ({ cutter: s.turns, cup: s.value }),
  advance: (s, dt) => ({ ...s, turns: (s.turns + dt * 0.8) % 1 }),
  readout: (s) => (s.value ? "CUP OUT" : s.running ? "SHAVING" : "OFF"),
} as const satisfies Instrument;
