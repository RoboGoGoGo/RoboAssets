import type { Instrument } from "./types.ts";
const states = ["WAIT", "OPEN", "FINAL", "CLOSED"];
function knob(name: string, action: string) {
  return [
    "wheel",
    "medallion",
    "tick",
    ...Array.from({ length: 4 }, (_, i) => "face_" + i),
    ...Array.from({ length: 24 }, (_, i) => "knurl_" + i),
  ].map((k) => ({ part: name + "_" + k, action }));
}
const step = (x: number) => ((Math.round(4 * x) + 1) % 4) / 4;
export const pennant = {
  id: "pennant_gate_sign",
  kind: "boardingSign",
  controls: [...knob("gate", "Next gate"), ...knob("phase", "Next status")],
  guidance:
    "Turn either wheel by a quarter turn for the next gate or boarding message. The sliders allow partial turns. Align both faces before reading.",
  press: (s, key) =>
    key === "Next gate"
      ? { ...s, value: step(s.value) }
      : { ...s, memory: step(s.memory) },
  move: (s, key, x) =>
    key === "gate"
      ? { ...s, value: x }
      : key === "phase"
        ? { ...s, memory: x }
        : s,
  pose: (s) => ({ gate: s.value, phase: s.memory }),
  readout(s) {
    const g = 4 * s.value,
      p = 4 * s.memory;
    if (
      Math.abs(g - Math.round(g)) > 0.03 ||
      Math.abs(p - Math.round(p)) > 0.03
    )
      return "ALIGN";
    return (Math.round(g) % 4) + 1 + " " + states[Math.round(p) % 4];
  },
} as const satisfies Instrument;
