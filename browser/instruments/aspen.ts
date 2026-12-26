import type { Instrument } from "./types.ts";

const minutes = [15, 30, 60, 90];
export const aspen = {
  id: "aspen_towel_warmer",
  kind: "warmer",
  emitter: "warm",
  controls: [
    { action: "Power", part: "power_cap", key: "power" },
    { action: "Heat", part: "heat_cap", key: "heat" },
    { action: "Time", part: "timer_cap", key: "timer" },
  ],
  guidance:
    "Swing out the three rails independently. Set Heat and Time, then power on. Changing the duration restarts the timer. Power off to cancel. Heating is simulated.",
  press(s, action) {
    if (action === "Power") {
      s.running = !s.running;
      s.mode = s.running ? "active" : "";
      s.elapsed = 0;
    } else if (action === "Time") {
      s.channel = (s.channel + 1) % minutes.length;
      s.elapsed = 0;
      if (!s.running) s.mode = "setup";
    } else {
      s.max = !s.max;
      if (!s.running) s.mode = "setup";
    }
    return s;
  },
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    if (elapsed >= minutes[s.channel] * 60)
      return { ...s, running: false, elapsed: 0, mode: "done" };
    return { ...s, elapsed };
  },
  readout(s) {
    if (s.mode === "done") return "DONE";
    if (!s.running && !s.mode) return "OFF";
    const seconds = Math.ceil(minutes[s.channel] * 60 - s.elapsed);
    return (
      (s.max ? "HI " : "LO ") +
      Math.floor(seconds / 60) +
      ":" +
      String(seconds % 60).padStart(2, "0")
    );
  },
} as const satisfies Instrument;
