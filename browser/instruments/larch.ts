import type { Instrument } from "./types.ts";
import type { Positions } from "../devices.ts";

function edges(q: Positions) {
  return [
    400 - 300 * (q.width ?? 0),
    300 - 240 * (q.depth ?? 0),
    60 + 260 * (q.height ?? 0),
  ];
}
export const larch = {
  id: "larch_parcel_gauge",
  kind: "parcelGauge",
  controls: [
    { action: "Volume", part: "mode_cap", key: "mode" },
    { action: "Hold", part: "hold_cap", key: "hold" },
  ],
  guidance:
    "Register the box against the rear left corner. Adjust Width, Depth and Height. Volume toggles mm and liters. Hold stores all three nominal measurements while the stops move.",
  press(s, key, q) {
    if (key === "Volume") return { ...s, relative: !s.relative };
    return { ...s, hold: !s.hold, text: edges(q).join(",") };
  },
  readout(s, q) {
    const dims = s.hold ? s.text.split(",").map(Number) : edges(q);
    const reading = s.relative
      ? (dims.reduce((a, b) => a * b, 1) / 1e6).toFixed(2) + " L"
      : dims.map(Math.round).join("x");
    return (s.hold ? "H " : "") + reading;
  },
} as const satisfies Instrument;
