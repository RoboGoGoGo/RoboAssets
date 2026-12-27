import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  if (k === "clamp") return { ...s, port: x };
  if (k !== "hammer") return s;
  return {
    ...s,
    running: false,
    value: x,
    channel: s.channel + (x === 1 && s.value < 1 ? 1 : 0),
  };
}
export const lark = {
  id: "lark_cycle_bell",
  kind: "cycleStriker",
  controls: [
    { action: "Fit bar", part: "jaw" },
    { action: "Fit bar", part: "pad" },
    { action: "Strike", part: "paddle" },
    { action: "Strike", part: "bar" },
  ],
  guidance:
    "Fit bar steps the open saddle from 32 to 27 to 22 mm and back. Lift the paddle using Strike. The counter increments when the copper hammer reaches the rim. Drag the hammer to try partial travel. No audio.",
  move,
  press(s, k) {
    if (k === "Fit bar")
      return move(s, "clamp", s.port === 1 ? 0 : Math.min(1, s.port + 0.5));
    if (s.running) return s;
    return { ...s, running: true, elapsed: 0.15 * s.value };
  },
  pose: (s) => ({ clamp: s.port, hammer: s.value }),
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    const contact = s.elapsed < 0.15 && elapsed >= 0.15;
    const value =
      elapsed < 0.15
        ? elapsed / 0.15
        : Math.max(0, 1 - (elapsed - 0.15) / 0.25);
    return {
      ...s,
      value: elapsed >= 0.4 ? 0 : value,
      elapsed,
      channel: s.channel + Number(contact),
      running: elapsed < 0.4,
    };
  },
  readout: (s) => Math.round(32 - 10 * s.port) + " mm / " + s.channel,
} as const satisfies Instrument;
