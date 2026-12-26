import type { Instrument } from "./types.ts";
export const cicada = {
  id: "cicada_crossing_button",
  kind: "pedestrianCall",
  emitter: "lamp",
  controls: [
    { action: "Request", key: "request", part: "key" },
    { action: "Request", part: "arrow" },
    ...Array.from({ length: 20 }, (_, i) => ({
      action: "Request",
      part: "pip_" + i,
    })),
  ],
  guidance:
    "Press the arrow to request a crossing. After three seconds, watch the lamp and underside cone during the seven-second walk interval. Extra presses leave the timer alone. Reset to cancel.",
  press: (s) => (s.running ? s : { ...s, running: true, elapsed: 0 }),
  move: (s, key, x) => (key === "turn" && !s.running ? { ...s, turns: x } : s),
  illuminated: (s) => s.running && s.elapsed >= 3,
  advance(s, dt) {
    const elapsed = Math.min(10, s.elapsed + dt);
    const active = Math.max(0, elapsed - Math.max(s.elapsed, 3));
    return {
      ...s,
      elapsed,
      turns: (s.turns + active * 1.5) % 1,
      running: elapsed < 10,
    };
  },
  pose: (s) => ({ turn: s.turns }),
  readout: (s) =>
    !s.running
      ? "STOP"
      : s.elapsed < 3
        ? "WAIT " + Math.ceil(3 - s.elapsed)
        : "WALK " + Math.ceil(10 - s.elapsed),
} as const satisfies Instrument;
