import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function setPlunger(s: State, x: number) {
  return { ...s, value: x, running: false, elapsed: 0 };
}
export const lode = {
  id: "lode_desoldering_pump",
  kind: "suctionStroke",
  controls: [
    { action: "Cock", part: "button" },
    { action: "Cock", part: "shaft" },
    { action: "Trigger", part: "release", key: "trigger" },
    ...[0, 1, 2, 3].map((i) => ({
      action: "Trigger",
      part: "tread_" + i,
      key: "trigger",
    })),
  ],
  guidance:
    "Press the orange end fully to latch. Trigger runs the return stroke in slow motion and increments the counter at full extension. Drag the plunger to reset a partial stroke.",
  move(s, k, x) {
    return k === "plunger" ? setPlunger(s, x) : s;
  },
  press(s, k) {
    if (s.running) return s;
    if (k === "Cock") return setPlunger(s, 1);
    if (s.value !== 1) return { ...s, message: "Cock the pump fully first" };
    return { ...s, running: true, elapsed: 0 };
  },
  pose: (s) => ({ plunger: s.value }),
  advance(s, dt) {
    const elapsed = Math.min(0.6, s.elapsed + dt);
    const running = elapsed < 0.6;
    return {
      ...s,
      elapsed,
      running,
      value: running ? Math.cos((Math.PI * elapsed) / 1.2) : 0,
      memory: s.memory + Number(!running),
    };
  },
  readout: (s) =>
    s.running
      ? "DRAW"
      : s.value === 1
        ? "LATCHED"
        : s.value
          ? "PARTIAL"
          : "STROKES " + s.memory,
} as const satisfies Instrument;
