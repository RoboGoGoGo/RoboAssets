import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const recipes = ["SOFT", "FIRM", "CHILL"];
const limits = [14, 21, 8];
function move(s: State, k: string, x: number) {
  if (k === "lid") return { ...s, port: x, running: false };
  if (k === "dasher" && !s.running) return { ...s, turns: x };
  return s;
}
export const sorbet = {
  id: "sorbet_gelato_freezer",
  kind: "gelatoFreezer",
  emitter: "indicator",
  controls: [
    { action: "Lift lid", part: "pull" },
    { action: "Lift lid", part: "lid" },
    { action: "Index", part: "cap" },
    { action: "Recipe", part: "recipe_pad", key: "recipe" },
    { action: "Churn or pause", part: "motor_pad", key: "motor" },
  ],
  guidance:
    "With the lid raised, Index turns the paddle a quarter turn by hand. Select Soft, Firm or Chill and close the lid. Soft and Firm chill for three seconds before churning. Chill keeps the paddle still. Opening pauses the cycle.",
  move,
  press(s, k) {
    if (k === "Lift lid") return move(s, "lid", s.port ? 0 : 1);
    if (k === "Index")
      return s.port === 1
        ? move(s, "dasher", (s.turns + 0.25) % 1)
        : { ...s, message: "Fully open the lid first" };
    if (k === "Recipe")
      return s.running
        ? { ...s, message: "Pause before choosing a recipe" }
        : { ...s, channel: (s.channel + 1) % 3, elapsed: 0 };
    if (s.port) return { ...s, message: "Close the lid" };
    return {
      ...s,
      running: !s.running,
      elapsed: s.elapsed === limits[s.channel] ? 0 : s.elapsed,
    };
  },
  pose: (s) => ({ lid: s.port, dasher: s.turns }),
  advance(s, dt) {
    const limit = limits[s.channel];
    const elapsed = Math.min(limit, s.elapsed + dt);
    const motion = Math.max(0, elapsed - Math.max(s.elapsed, 3));
    const turns =
      s.channel === 2
        ? s.turns
        : (s.turns + motion * (s.channel === 1 ? 0.4 : 0.57)) % 1;
    return { ...s, elapsed, turns, running: elapsed < limit };
  },
  readout: (s) =>
    s.port
      ? "OPEN"
      : s.elapsed === limits[s.channel]
        ? "DONE"
        : !s.running
          ? recipes[s.channel]
          : s.channel === 2 || s.elapsed < 3
            ? "COOL"
            : "MIX " + Math.ceil(limits[s.channel] - s.elapsed),
} as const satisfies Instrument;
