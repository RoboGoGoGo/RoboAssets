import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";

// The target center follows a 110 mm arc. Rearm only after the card
// has cleared the read window, so wobbling on the edge cannot add items.
const errorMm = (value: number) => 220 * Math.sin(((1 - value) * Math.PI) / 4);
function sweep(s: State, value: number): State {
  return {
    ...s,
    value,
    hold: s.hold && errorMm(value) < 82,
    running: false,
    message: "",
  };
}
export const turner = {
  id: "turner_counter_scanner",
  kind: "counterScanner",
  emitter: "beam",
  controls: [
    { action: "Swing card", part: "grip" },
    { action: "Read", part: "scan_cap", key: "scan" },
    { action: "Clear", part: "clear_cap", key: "clear" },
  ],
  guidance:
    "Swing the CR-08 sample over the read window. Read counts one aligned pass. Swing clear before the next pass. Clear zeros the tally.",
  press(s, key) {
    if (key === "Clear")
      return { ...s, running: false, hold: false, channel: 0 };
    if (key === "Swing card") return sweep(s, s.value === 1 ? 0 : 1);
    if (s.hold) return { ...s, message: "Swing clear before reading again" };
    if (errorMm(s.value) > 4)
      return { ...s, message: "Align the card over the window" };
    return {
      ...s,
      channel: s.channel + 1,
      hold: true,
      elapsed: 0,
      running: true,
    };
  },
  move: (s, key, value) => (key === "card" ? sweep(s, value) : s),
  pose: (s) => ({ card: s.value }),
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    return { ...s, elapsed, running: elapsed < 0.6 };
  },
  readout: (s) => (s.running ? "CR-08" : String(s.channel)),
} as const satisfies Instrument;
