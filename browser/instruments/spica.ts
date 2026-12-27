import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  return k === "squeeze" ? { ...s, value: x } : s;
}
function gap(x: number) {
  const a = 0.21 * x;
  return -4 + 40 * Math.sin(a) + 37 * (1 - Math.cos(a));
}
export const spica = {
  id: "spica_spoke_gauge",
  kind: "probeGap",
  controls: [
    { action: "Squeeze", part: "handle" },
    { action: "Squeeze", part: "roller" },
    { action: "Release", part: "fixed_grip" },
    { action: "Hold reading", part: "scale" },
  ],
  guidance:
    "Squeeze for full clearance or drag for intermediate travel. Read the signed gap between the roller and the support line. Release lets the arm close. Hold reading freezes the number while the arm can still move. This measures displacement only.",
  move,
  press(s, k) {
    if (k === "Hold reading")
      return { ...s, hold: !s.hold, memory: gap(s.value) };
    return move(s, "squeeze", k === "Squeeze" ? 1 : 0);
  },
  pose: (s) => ({ squeeze: s.value }),
  readout: (s) =>
    (s.hold ? "HOLD " : "") +
    (s.hold ? s.memory : gap(s.value)).toFixed(2) +
    " mm",
} as const satisfies Instrument;
