import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function move(s: State, k: string, x: number) {
  if (k === "shoe")
    return { ...s, port: x, running: false, paused: s.paused || s.running };
  if (k === "drum" && !s.running)
    return { ...s, turns: x === 1 ? 0 : x, elapsed: 0, paused: false };
  return s;
}
export const tide = {
  id: "tide_aquarium_feeder",
  kind: "rimFeeder",
  controls: [
    { action: "Fit rim", part: "pull" },
    { action: "Fit rim", part: "pressure" },
    { action: "Portions", part: "count_key", key: "count" },
    { action: "Feed or pause", part: "run_key", key: "run" },
  ],
  guidance:
    "Fit rim seats the shoe. Portions chooses one or two turns. Feed or pause rotates the drum. Loosening the shoe pauses the motor. Turn the drum slider to inspect the opening. Return the slot to the top to start a fresh run.",
  move,
  press(s, k) {
    if (k === "Fit rim") return move(s, "shoe", s.port ? 0 : 1);
    if (k === "Portions")
      return s.running || s.paused
        ? { ...s, message: "Finish the current run first" }
        : { ...s, channel: 1 - s.channel, elapsed: 0 };
    if (s.port !== 1) return { ...s, message: "Seat the rim clamp first" };
    if (s.running) return { ...s, running: false, paused: true };
    if (!s.paused && s.turns)
      return { ...s, message: "Set the slot upright first" };
    return {
      ...s,
      running: true,
      elapsed: s.paused ? s.elapsed : 0,
      paused: false,
    };
  },
  pose: (s) => ({ shoe: s.port, drum: s.turns }),
  advance(s, dt) {
    const elapsed = Math.min(1 + s.channel, s.elapsed + dt / 2);
    return {
      ...s,
      elapsed,
      turns: elapsed % 1,
      running: elapsed < 1 + s.channel,
    };
  },
  readout: (s) =>
    s.running
      ? Math.floor(s.elapsed + 0.5) + " / " + (1 + s.channel)
      : s.paused
        ? "PAUSE"
        : s.elapsed === s.channel + 1
          ? "DONE"
          : s.channel
            ? "TWO"
            : "ONE",
} as const satisfies Instrument;
