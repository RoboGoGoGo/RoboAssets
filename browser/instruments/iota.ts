import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, k: string, x: number) {
  return k === "feed" ? { ...s, value: x, running: false } : s;
}
export const iota = {
  id: "iota_component_counter",
  kind: "stripCounter",
  emitter: "pilot",
  controls: [
    { action: "Home", part: "home_key", key: "home" },
    { action: "Step", part: "step_key", key: "step" },
    { action: "Run or pause", part: "scan_key", key: "scan" },
  ],
  guidance:
    "Step advances one pocket. Run scans two pockets per second. The counter shows components over pockets passed, including three empty positions. Home rewinds the strip. Manual feed updates the count in either direction.",
  move,
  press(s, k) {
    if (k === "Home") return move(s, "feed", 0);
    if (k === "Step")
      return move(
        s,
        "feed",
        Math.min(12, Math.floor(12 * s.value + 1e-9) + 1) / 12,
      );
    if (s.value === 1) return { ...s, message: "Rewind before running again" };
    return { ...s, running: !s.running };
  },
  pose: (s) => ({ feed: s.value }),
  advance(s, dt) {
    const next = s.value + dt / 6;
    return next >= 1 - 1e-10
      ? { ...s, value: 1, running: false }
      : { ...s, value: next };
  },
  readout(s) {
    // Pocket centres cross the eye halfway through each pitch.
    const slots = Math.floor(s.value * 12 + 0.5);
    const empty = [3, 7, 10].filter((k) => k <= slots).length;
    return slots - empty + " / " + slots;
  },
} as const satisfies Instrument;
