import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function rock(s: State, x: number) {
  if (x === 1 - s.memory)
    return { ...s, value: x, memory: x, turns: s.turns + 1 };
  return { ...s, value: x };
}
export const nimbus = {
  id: "nimbus_rain_gauge",
  kind: "tipCounter",
  controls: [
    { action: "Tip", part: "edge_0" },
    { action: "Tip", part: "edge_1" },
    { action: "Tip", part: "east_front" },
    { action: "Tip", part: "west_front" },
    { action: "Zero", key: "zero", part: "zero_cap" },
  ],
  guidance:
    "Tip the bucket all the way to the opposite stop to count one event. Zero clears the counter in place. Partial movements and returning to the same stop do not count. No calibrated depth or simulated rainfall.",
  press: (s, key) =>
    key === "Tip" ? rock(s, 1 - s.memory) : { ...s, turns: 0 },
  move: (s, key, x) => (key === "bucket" ? rock(s, x) : s),
  pose: (s) => ({ bucket: s.value }),
  readout: (s) => (s.turns === 1 ? "1 TIP" : s.turns + " TIPS"),
} as const satisfies Instrument;
