import type { Instrument } from "./types.ts";

export const secant = {
  id: "secant_angle_rule",
  kind: "angleRule",
  controls: [
    { action: "Miter", key: "miter", part: "miter_key" },
    { action: "Hold", key: "hold", part: "hold_key" },
  ],
  guidance:
    "Rotate Angle to measure between the inner edges. Miter shows the equal cut angle from square for each of two pieces. Hold keeps the measurement while the blade moves.",
  press(s, key, q) {
    if (key === "Miter") return { ...s, relative: !s.relative };
    return { ...s, hold: !s.hold, memory: q.angle ?? 0 };
  },
  readout(s, q) {
    const a = 180 * (s.hold ? s.memory : (q.angle ?? 0));
    return (
      (s.hold ? "H " : "") +
      (s.relative ? "M " + ((180 - a) / 2).toFixed(1) : a.toFixed(1)) +
      "°"
    );
  },
} as const satisfies Instrument;
