import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function tray(s: State, value: number): State {
  return {
    ...s,
    value,
    running: false,
    message: s.running ? "Brush stopped" : "",
    elapsed: 0,
  };
}
export const badger = {
  id: "badger_boot_cleaner",
  kind: "bootBrush",
  emitter: "active",
  controls: [
    { action: "Start / stop", part: "pedal", key: "switch" },
    { action: "Open / close", part: "pull" },
  ],
  guidance:
    "Close the dirt tray and press the pedal. The brush runs for 30 seconds. Press again or pull the tray to stop. Drag Brush to inspect by hand.",
  press(s, action) {
    if (action === "Open / close") return tray(s, s.value ? 0 : 1);
    if (s.value > 0) return { ...s, message: "Close the tray first" };
    return { ...s, running: !s.running, elapsed: 0 };
  },
  move(s, name, value) {
    if (name === "tray") return tray(s, value);
    if (name === "brush")
      return { ...s, running: false, turns: value, elapsed: 0 };
    return s;
  },
  advance(s, dt) {
    const elapsed = Math.min(30, s.elapsed + dt);
    const turns = s.turns + (elapsed - s.elapsed) * 1.5;
    return {
      ...s,
      turns: turns - Math.floor(turns),
      elapsed,
      running: elapsed < 30,
    };
  },
  pose: (s) => ({ brush: s.turns, tray: s.value }),
  readout: (s) =>
    s.value
      ? "TRAY OPEN"
      : s.running
        ? Math.ceil(30 - s.elapsed) + " s"
        : "OFF",
} as const satisfies Instrument;
