import type { Instrument } from "./types.ts";
export const fjord = {
  id: "fjord_parking_hoop",
  kind: "parkingHoop",
  emitter: "lamp",
  controls: [
    { action: "Move", part: "drive_key", key: "drive" },
    { action: "Stop", part: "halt_key", key: "halt" },
  ],
  guidance:
    "Move lowers or raises the hoop in three seconds. Stop holds the angle. The next move reverses. Drag the hoop slider to position manually. The lamp lights during motion.",
  press(s, key) {
    if (key === "Stop") return { ...s, running: false };
    if (s.running) return s;
    return {
      ...s,
      running: true,
      mode: s.value === 0 || (s.value < 1 && s.mode === "up") ? "down" : "up",
    };
  },
  move: (s, key, x) =>
    key === "hoop"
      ? { ...s, value: x, running: false, mode: x > s.value ? "down" : "up" }
      : s,
  pose: (s) => ({ hoop: s.value }),
  advance(s, dt) {
    const value = Math.max(
      0,
      Math.min(1, s.value + (s.mode === "up" ? -dt : dt) / 3),
    );
    return { ...s, value, running: s.mode === "up" ? value > 0 : value < 1 };
  },
  readout: (s) =>
    s.running
      ? s.mode.toUpperCase()
      : s.value === 0
        ? "LOCK"
        : s.value === 1
          ? "OPEN"
          : "HOLD",
} as const satisfies Instrument;
