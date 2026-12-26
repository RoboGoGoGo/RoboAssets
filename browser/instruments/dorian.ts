import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  if (k === "head") return { ...s, port: x, hold: false };
  if (k !== "index") return s;
  if (s.port) return { ...s, message: "Lift the head first" };
  return { ...s, channel: Math.round(x * 10), hold: false };
}
export const dorian = {
  id: "dorian_densitometer",
  kind: "densityWheel",
  emitter: "lamp",
  controls: [
    { action: "Step", part: "handle" },
    { action: "Step", part: "platter" },
    { action: "Step", part: "dial" },
    { action: "Head", part: "grip" },
    { action: "Head", part: "optic" },
    { action: "Set reference", part: "zero_key", key: "zero" },
    { action: "Measure", part: "read_key", key: "read" },
  ],
  guidance:
    "With the head raised, select one of ten neutral patches. Lower the head and measure. Set reference subtracts the current density from future readings. Reset restores a white reference. Densities are nominal values from 0 to 1.8.",
  move,
  press(s, k) {
    if (k === "Step") return move(s, "index", ((s.channel % 10) + 1) / 10);
    if (k === "Head") return move(s, "head", s.port ? 0 : 1);
    if (s.port < 1) return { ...s, message: "Seat the measurement head" };
    return {
      ...s,
      hold: true,
      memory: k === "Set reference" ? s.channel % 10 : s.memory,
    };
  },
  pose: (s) => ({ head: s.port, index: s.channel / 10 }),
  illuminated: (s) => s.hold,
  readout: (s) =>
    s.hold
      ? (((s.channel % 10) - s.memory) / 5).toFixed(2)
      : s.port === 1
        ? "READY"
        : "STEP " + (s.channel % 10),
} as const satisfies Instrument;
