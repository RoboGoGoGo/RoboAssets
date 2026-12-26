import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function strokes(s: State) {
  return (s.channel + 1) * 4;
}
function move(s: State, k: string, x: number) {
  if (k !== "tip") return s;
  return {
    ...s,
    running: false,
    elapsed: Math.acos(1 - 2 * x) / Math.PI,
    value: x,
  };
}
export const sepia = {
  id: "sepia_print_rocker",
  kind: "trayAgitator",
  emitter: "pilot",
  controls: [
    { action: "Strokes", part: "strokes_key", key: "strokes" },
    { action: "Rock or pause", part: "drive_key", key: "drive" },
    { action: "Tip", part: "tray" },
    { action: "Tip", part: "saddle" },
  ],
  guidance:
    "Choose four, eight or twelve strokes. Each takes two seconds. Rock starts, pauses or resumes. Tip takes manual control, discarding the previous count. The next run continues from the current tilt. A full sequence ends level.",
  move,
  press(s, k) {
    if (k === "Strokes")
      return s.running
        ? { ...s, message: "Pause the rocker first" }
        : move({ ...s, channel: (s.channel + 1) % 3 }, "tip", s.value);
    if (k === "Tip") return move(s, "tip", s.value >= 0.5 ? 0 : 1);
    return {
      ...s,
      running: !s.running,
      elapsed: s.elapsed >= strokes(s) * 2 ? 0 : s.elapsed,
    };
  },
  pose: (s) => ({ tip: s.value }),
  advance(s, dt) {
    const elapsed = Math.min(strokes(s) * 2, s.elapsed + dt);
    return {
      ...s,
      elapsed,
      running: elapsed < strokes(s) * 2,
      value: (1 - Math.cos(Math.PI * elapsed)) / 2,
    };
  },
  readout: (s) =>
    s.elapsed >= 2 * strokes(s)
      ? "LEVEL"
      : strokes(s) - Math.floor(s.elapsed / 2) + "X",
} as const satisfies Instrument;
