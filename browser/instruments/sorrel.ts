import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function slide(s: State, x: number) {
  return { ...s, value: x, running: false, elapsed: 0 };
}
const durations = [10, 30, 60];

export const sorrel = {
  id: "sorrel_nursery_light",
  kind: "nurseryLight",
  emitter: "diffuser",
  controls: [
    { action: "Light", key: "power", part: "power_key" },
    { action: "Time", key: "time", part: "time_key" },
    { action: "Move tray", part: "pull" },
    { action: "Adjust height", part: "tab" },
  ],
  guidance:
    "Adjust height raises or lowers the shade. Move tray gives access to six empty pots. Seat it before switching on. Time selects a 10, 30 or 60 second practice cycle while off. Light starts or stops the timer. Emissive diffuser only.",
  press(s, key) {
    if (key === "Adjust height") return { ...s, memory: s.memory ? 0 : 1 };
    if (key === "Move tray") return slide(s, s.value ? 0 : 1);
    if (key === "Time")
      return s.running
        ? { ...s, message: "Stop the cycle first" }
        : { ...s, channel: (s.channel + 1) % 3 };
    if (s.value > 0) return { ...s, message: "Push the tray fully in first" };
    return { ...s, running: !s.running, elapsed: 0 };
  },
  move(s, key, x) {
    if (key === "lift") return { ...s, memory: x };
    if (key === "tray") return slide(s, x);
    return s;
  },
  pose: (s) => ({ tray: s.value, lift: s.memory }),
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    return elapsed >= durations[s.channel]
      ? { ...s, running: false, elapsed: 0 }
      : { ...s, elapsed };
  },
  readout: (s) =>
    s.value
      ? "OUT"
      : (s.running ? "ON " : "SET ") +
        Math.ceil(durations[s.channel] - s.elapsed),
} as const satisfies Instrument;
