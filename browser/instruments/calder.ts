import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const stages = ["WASH", "RINSE", "SPIN", "FULL"];
const length = [12, 8, 6, 26];
function program(s: State) {
  if (s.channel !== 3) return s.channel;
  return s.elapsed < 12 ? 0 : s.elapsed < 20 ? 1 : 2;
}
function move(s: State, key: string, x: number) {
  if (s.running)
    return { ...s, message: "Pause the drum before making adjustments" };
  if (key === "door") return { ...s, port: x };
  if (key === "drawer") return { ...s, starboard: x };
  if (key === "drum") return { ...s, turns: x };
  if (key === "mode")
    return { ...s, channel: Math.round(x * 3), elapsed: 0, paused: false };
  return s;
}
export const calder = {
  id: "calder_front_loader",
  kind: "frontLoader",
  controls: [
    { action: "Door", part: "pull" },
    { action: "Door", part: "grip" },
    { action: "Door", part: "glass" },
    { action: "Door", part: "surround" },
    { action: "Drawer", part: "lip" },
    { action: "Drawer", part: "brand" },
    { action: "Drawer", part: "front" },
    { action: "Program", part: "dial" },
    { action: "Program", part: "face" },
    { action: "Program", part: "index" },
    { action: "Run or pause", key: "start", part: "start_key" },
  ],
  guidance:
    "Open the door and drawer to inspect the interior. Select Wash, Rinse, Spin or Full. Close both and press Run or pause. Pause before opening either panel. Changing program clears elapsed time. The separate drum slider allows hand turning.",
  move,
  press(s, key) {
    if (key === "Door") return move(s, "door", s.port ? 0 : 1);
    if (key === "Drawer") return move(s, "drawer", s.starboard ? 0 : 1);
    if (key === "Program") return move(s, "mode", ((s.channel + 1) % 4) / 3);
    if (s.running) return { ...s, running: false, paused: true };
    if (s.port || s.starboard)
      return { ...s, message: "Close the door and detergent drawer first" };
    return {
      ...s,
      running: true,
      paused: false,
      elapsed: s.paused ? s.elapsed : 0,
    };
  },
  pose: (s) => ({
    door: s.port,
    drawer: s.starboard,
    drum: s.turns,
    mode: s.channel / 3,
  }),
  advance(s, dt) {
    const elapsed = Math.min(length[s.channel], s.elapsed + dt);
    // Integrate each part of the program even when the tab was in the background.
    let turns = s.turns;
    for (let t = s.elapsed; t < elapsed;) {
      const end = Math.min(elapsed, Math.floor(t) + 1);
      const stage = program({ ...s, elapsed: t });
      const rate = stage === 2 ? 1.8 : stage === 1 ? 0.55 : 0.35;
      const direction = stage !== 2 && Math.floor(t / 2) % 2 ? -1 : 1;
      turns += direction * rate * (end - t);
      t = end;
    }
    return {
      ...s,
      turns: turns - Math.floor(turns),
      elapsed,
      running: elapsed < length[s.channel],
    };
  },
  readout: (s) =>
    s.running
      ? stages[program(s)] + " " + Math.ceil(length[s.channel] - s.elapsed)
      : s.port
        ? "DOOR"
        : s.starboard
          ? "DRAWER"
          : s.paused
            ? "PAUSE"
            : s.elapsed >= length[s.channel]
              ? "DONE"
              : stages[s.channel],
} as const satisfies Instrument;
