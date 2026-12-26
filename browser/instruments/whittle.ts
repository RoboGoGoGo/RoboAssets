import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, key: string, x: number) {
  if (key === "bin") return { ...s, value: x, running: false, elapsed: 0 };
  if (key === "pencil")
    return { ...s, memory: x, running: x === 1 && s.value === 0, elapsed: 0 };
  if (key === "cutter") return { ...s, turns: x, elapsed: 0, running: false };
  return s;
}
export const whittle = {
  id: "whittle_pencil_sharpener",
  kind: "pencilMill",
  emitter: "light",
  controls: [
    { action: "Feed pencil", part: "barrel" },
    { action: "Feed pencil", part: "eraser" },
    { action: "Move drawer", part: "pull" },
    { action: "Move drawer", part: "front" },
  ],
  guidance:
    "Feed pencil starts the three-second cycle when fully down with the drawer closed. Move drawer interrupts the motor. Withdraw and feed again to restart. Captive pencil, no material removal.",
  move,
  press(s, key) {
    return key === "Feed pencil"
      ? move(s, "pencil", s.memory ? 0 : 1)
      : move(s, "bin", s.value ? 0 : 1);
  },
  pose: (s) => ({ cutter: s.turns, pencil: s.memory, bin: s.value }),
  advance(s, dt) {
    const t = Math.min(3, s.elapsed + dt);
    return {
      ...s,
      turns: (s.turns + (t - s.elapsed) * 1.5) % 1,
      elapsed: t,
      running: t < 3,
    };
  },
  readout: (s) =>
    s.value
      ? "DRAWER OPEN"
      : s.running
        ? "RUN"
        : s.elapsed >= 3
          ? "DONE"
          : s.memory
            ? "WITHDRAW"
            : "READY",
} as const satisfies Instrument;
