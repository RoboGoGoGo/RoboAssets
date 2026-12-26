import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";

// Isothermal estimate. The return draws in room air via a check valve.
// Gauge pressure in kPa, cylinder and receiver volumes in cubic mm.
const gain = (101.325 * Math.PI * 16 ** 2 * 107) / 750000;
function stroke(s: State, value: number): State {
  return {
    ...s,
    value,
    memory: Math.min(100, s.memory + gain * Math.max(0, value - s.value)),
  };
}
export const puff = {
  id: "puff_pressure_trainer",
  kind: "pressureTrainer",
  controls: [
    { action: "Pump / refill", part: "palm" },
    { action: "Pump / refill", part: "cap" },
    { action: "Units", part: "units_cap", key: "units" },
    { action: "Vent", part: "bleed_cap", key: "bleed" },
  ],
  guidance:
    "Push the plunger down to add pressure. Pull up to refill the pump. Units changes the scale. Vent resets the receiver. The simulated gauge saturates at 100 kPa.",
  press(s, action) {
    if (action === "Units") return { ...s, relative: !s.relative };
    if (action === "Vent") return { ...s, memory: 0 };
    return stroke(s, s.value === 1 ? 0 : 1);
  },
  move: (s, name, value) => (name === "stroke" ? stroke(s, value) : s),
  pose: (s) => ({ stroke: s.value }),
  readout: (s) =>
    s.relative
      ? (s.memory / 6.894757).toFixed(2) + " psi"
      : s.memory.toFixed(1) + " kPa",
} as const satisfies Instrument;
