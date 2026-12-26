import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const peaks = [165, 205, 235];
function move(s: State, k: string, x: number) {
  if (s.running) return { ...s, message: "Stop the profile before adjustment" };
  if (k === "left") return { ...s, port: x };
  if (k === "right") return { ...s, starboard: x };
  if (k === "dial") return { ...s, channel: Math.round(2 * x), elapsed: 0 };
  return s;
}
function stage(s: State): [string, number] {
  const t = s.elapsed,
    peak = peaks[s.channel];
  if (t < 5) return ["PRE", 22 + ((110 - 22) * t) / 5];
  if (t < 9) return ["SOAK", 110 + 5 * (t - 5)];
  if (t < 13) return ["PEAK", 130 + ((peak - 130) * (t - 9)) / 4];
  return ["COOL", peak - ((peak - 22) * (t - 13)) / 8];
}
export const zinnia = {
  id: "zinnia_reflow_plate",
  kind: "reflowTable",
  emitter: "status",
  controls: [
    { action: "Left fence", part: "left_handle" },
    { action: "Right fence", part: "right_handle" },
    { action: "Profile", part: "knob" },
    { action: "Profile", part: "index" },
    { action: "Run or stop", part: "key", key: "start" },
  ],
  guidance:
    "Set both fences along the guides and turn the dial for profile A, B or C. Run steps through preheat, soak, peak and cooldown. Run again aborts and resets the demonstration. The time and temperature display is illustrative.",
  move,
  press(s, k) {
    if (k === "Left fence") return move(s, "left", s.port ? 0 : 1);
    if (k === "Right fence") return move(s, "right", s.starboard ? 0 : 1);
    if (k === "Profile") return move(s, "dial", ((s.channel + 1) % 3) / 2);
    return { ...s, elapsed: 0, running: !s.running };
  },
  pose: (s) => ({ left: s.port, right: s.starboard, dial: s.channel / 2 }),
  advance(s, dt) {
    const elapsed = Math.min(21, s.elapsed + dt);
    return { ...s, elapsed, running: elapsed < 21 };
  },
  readout(s) {
    if (!s.running) return s.elapsed === 21 ? "DONE" : "ABC"[s.channel] + " 22";
    const [label, t] = stage(s);
    return label + " " + Math.round(t);
  },
} as const satisfies Instrument;
