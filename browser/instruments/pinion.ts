import type { Instrument } from "./types.ts";

export const pinion = {
  id: "pinion_angle_plate",
  kind: "inclinometer",
  controls: [
    { action: "Power", key: "power", part: "power_cap" },
    { action: "Relative", key: "zero", part: "zero_cap" },
    { action: "Hold", key: "hold", part: "hold_cap" },
  ],
  guidance:
    "Use Tilt to set the angle. Power enables the readout. Relative makes the current position zero. Select it again to restore absolute degrees. Hold freezes the display only.",
  press(s, key, q) {
    if (key === "Power") {
      s.connected = !s.connected;
      s.hold = false;
      s.relative = false;
      s.memory = 0;
    } else if (!s.connected) s.message = "Turn on the readout first";
    else if (key === "Relative") {
      if (s.hold) s.message = "Release Hold before setting zero";
      else {
        s.relative = !s.relative;
        s.memory = s.relative ? (q.tilt ?? 0) : 0;
        s.message = s.relative ? "Reference set" : "Absolute angle";
      }
    } else {
      s.hold = !s.hold;
      s.value = q.tilt ?? 0;
    }
    return s;
  },
  readout(s, q) {
    if (!s.connected) return "OFF";
    const angle = 90 * ((s.hold ? s.value : (q.tilt ?? 0)) - s.memory);
    return (
      (s.hold ? "H " : "") + (s.relative ? "Δ " : "") + angle.toFixed(1) + "°"
    );
  },
} as const satisfies Instrument;
