import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function slide(s: State, x: number) {
  return { ...s, value: x, running: false, turns: 0 };
}
export const lagoon = {
  id: "lagoon_record_cleaner",
  kind: "recordCleaner",
  emitter: "lamp",
  controls: [
    { action: "Set brush", part: "thumb" },
    { action: "Set brush", part: "sled" },
    { action: "Run", key: "cycle", part: "cycle_cap" },
    { action: "Stop", key: "halt", part: "halt_cap" },
  ],
  guidance:
    "Set brush pushes the front pad to the disc. Run starts a four-turn pass at 15 rpm. Stop pauses. Moving the brush or turning the clamp cancels progress. The record stays captive. No liquid or cleaning effect.",
  press(s, key) {
    if (key === "Set brush") return slide(s, s.value ? 0 : 1);
    if (key === "Stop") return { ...s, running: false };
    if (s.value !== 1) return { ...s, message: "Engage the brush first" };
    return { ...s, turns: s.turns === 4 ? 0 : s.turns, running: true };
  },
  move(s, key, x) {
    if (key === "brush") return slide(s, x);
    if (key === "disc") return { ...s, running: false, turns: 0, memory: x };
    return s;
  },
  pose: (s) => ({ brush: s.value, disc: s.memory }),
  advance(s, dt) {
    const turns = Math.min(4, s.turns + 0.25 * dt);
    return {
      ...s,
      turns,
      memory: (s.memory + (turns - s.turns)) % 1,
      running: turns < 4,
    };
  },
  readout: (s) =>
    s.value !== 1
      ? "OPEN"
      : s.turns === 4
        ? "DONE"
        : s.running
          ? Math.floor(s.turns * 25) + "%"
          : s.turns
            ? "HOLD"
            : "READY",
} as const satisfies Instrument;
