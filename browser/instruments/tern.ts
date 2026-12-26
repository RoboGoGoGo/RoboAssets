import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";

const duration = (s: State) => [1, 1.5, 2, 0.5][s.channel];
const lift = (s: State, value: number): State => ({
  ...s,
  value,
  running: false,
  elapsed: 0,
  message: s.running ? "Cycle interrupted" : "",
  mode: "",
});

export const tern = {
  id: "tern_impulse_sealer",
  kind: "sealer",
  controls: [
    { action: "Open / close", part: "grip" },
    { action: "Seconds", part: "time_cap", key: "time" },
    { action: "Go / stop", part: "start_cap", key: "start" },
  ],
  emitter: "indicator",
  guidance:
    "Open the arm to load. Select Seconds, close the arm and choose Go / stop. Keep it closed through the one-second cooling interval. Lifting cancels the cycle.",
  press(s, action) {
    if (action === "Open / close") return lift(s, s.value > 0 ? 0 : 1);
    if (action === "Seconds") {
      if (s.running) s.message = "Stop before changing the pulse";
      else {
        s.channel = (s.channel + 1) % 4;
        s.mode = "";
      }
    } else if (s.running) return lift(s, 0);
    else if (s.value !== 0) s.message = "Close the arm first";
    else {
      s.elapsed = 0;
      s.running = true;
      s.mode = "heat";
    }
    return s;
  },
  advance(s, dt) {
    const elapsed = s.elapsed + dt,
      pulse = duration(s);
    const mode =
      elapsed < pulse ? "heat" : elapsed < pulse + 1 ? "cool" : "done";
    return { ...s, elapsed, mode, running: mode !== "done" };
  },
  readout(s) {
    if (s.value > 0) return "OPEN";
    if (s.mode === "done") return "DONE";
    if (s.mode === "cool") return "COOL";
    const seconds = duration(s) - (s.running ? s.elapsed : 0);
    return seconds.toFixed(1) + " s";
  },
  illuminated: (s) => s.mode === "heat",
  move: (s, name, value) => (name === "arm" ? lift(s, value) : s),
  pose: (s) => ({ arm: s.value }),
} as const satisfies Instrument;
