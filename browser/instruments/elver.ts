import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const speeds = [0.5, 1, 1.5];
function move(s: State, key: string, x: number) {
  if (key === "filter") return { ...s, value: x, running: s.running && !x };
  if (key === "drum") return { ...s, turns: x, running: false };
  return s;
}
export const elver = {
  id: "elver_bench_extractor",
  kind: "crossFlow",
  emitter: "light",
  controls: [
    { action: "Run or stop", part: "run_button", key: "run" },
    { action: "Speed", part: "rate_button", key: "rate" },
    { action: "Lift filter", part: "lift" },
    { action: "Lift filter", part: "top" },
    { action: "Lift filter", part: "core" },
  ],
  guidance:
    "Run or stop the drum. Speed cycles through 30, 60 and 90 illustrative rpm. Lift filter cuts power. Seat it fully before restarting. Manual drum motion stops the motor.",
  move,
  press(s, key) {
    if (key === "Lift filter") return move(s, "filter", s.value ? 0 : 1);
    if (key === "Speed") return { ...s, channel: (s.channel + 1) % 3 };
    if (s.value) return { ...s, message: "Seat the filter first" };
    return { ...s, running: !s.running };
  },
  pose: (s) => ({ drum: s.turns, filter: s.value }),
  advance: (s, dt) => ({ ...s, turns: (s.turns + dt * speeds[s.channel]) % 1 }),
  readout: (s) =>
    s.value ? "FILTER" : (s.running ? "RUN " : "OFF ") + speeds[s.channel] * 60,
} as const satisfies Instrument;
