import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
// Detached pads remain constrained to their own side of the test pane.
function move(s: State, k: string, x: number) {
  if (k !== "inner" && k !== "outer") return s;
  if (!s.hold) return { ...s, port: x, starboard: x };
  return k === "outer" ? { ...s, port: x } : { ...s, starboard: x };
}
export const mako = {
  id: "mako_magnetic_scraper",
  kind: "pairedScraper",
  controls: [
    { action: "Sweep", part: "grip" },
    { action: "Sweep", part: "shell" },
    { action: "Inner pad", part: "keeper" },
    { action: "Inner pad", part: "back" },
    { action: "Couple or release", part: "face" },
    { action: "Align", part: "cursor" },
  ],
  guidance:
    "Sweep moves the pair along the glass. Release to slide the outer handle and inner pad separately. Align brings the handle to the inner pad. Couple within 4 mm to restore tracking.",
  move,
  press(s, k) {
    if (k === "Sweep") return move(s, "outer", s.port >= 0.5 ? 0 : 1);
    if (k === "Inner pad") return move(s, "inner", s.starboard >= 0.5 ? 0 : 1);
    if (k === "Align") return { ...s, port: s.starboard };
    if (!s.hold) return { ...s, hold: true };
    if (Math.abs(s.port - s.starboard) > 0.02000001)
      return { ...s, message: "Align the pads first" };
    return { ...s, port: s.starboard, hold: false };
  },
  pose: (s) => ({ inner: s.starboard, outer: s.port }),
  readout: (s) =>
    s.hold
      ? "GAP " + Math.round(200 * Math.abs(s.port - s.starboard)) + " mm"
      : "PAIRED " + Math.round(s.port * 200) + " mm",
} as const satisfies Instrument;
