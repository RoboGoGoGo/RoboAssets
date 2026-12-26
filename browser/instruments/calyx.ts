import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const duration = (s: State) => [4, 6, 8, 2][s.channel] * 60;
function move(s: State, k: string, x: number) {
  if (k === "lower") return { ...s, port: x, running: false };
  if (k === "upper") return { ...s, starboard: x, running: false };
  return s;
}
export const calyx = {
  id: "calyx_food_dehydrator",
  kind: "herbDryer",
  emitter: "signal",
  controls: [
    { action: "Dry or pause", part: "power_button", key: "power" },
    { action: "Time", part: "timer_button", key: "timer" },
    { action: "Lower tray", part: "lower_grip" },
    { action: "Upper tray", part: "upper_grip" },
  ],
  guidance:
    "Swing the two trays apart to load. Time selects 2, 4, 6 or 8 hours and resets the countdown when stopped. Close both trays to dry. Each simulated second advances ten minutes. Opening either tray pauses drying.",
  move,
  press(s, k) {
    if (k === "Lower tray") return move(s, "lower", s.port ? 0 : 1);
    if (k === "Upper tray") return move(s, "upper", s.starboard ? 0 : 1);
    if (k === "Time")
      return s.running
        ? { ...s, message: "Pause before adjusting time" }
        : { ...s, channel: (s.channel + 1) % 4, elapsed: 0 };
    if (s.port || s.starboard) return { ...s, message: "Close both trays" };
    return {
      ...s,
      running: !s.running,
      elapsed: s.elapsed >= duration(s) ? 0 : s.elapsed,
    };
  },
  pose: (s) => ({ lower: s.port, upper: s.starboard }),
  advance(s, dt) {
    const elapsed = Math.min(duration(s), s.elapsed + dt * 10);
    return { ...s, elapsed, running: elapsed < duration(s) };
  },
  readout(s) {
    if (s.port || s.starboard) return "OPEN";
    const m = Math.ceil(duration(s) - s.elapsed);
    return m
      ? Math.floor(m / 60) + ":" + String(m % 60).padStart(2, "0")
      : "DONE";
  },
} as const satisfies Instrument;
