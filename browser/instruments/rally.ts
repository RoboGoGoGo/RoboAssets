import type { Instrument } from "./types.ts";
const targets = ["port", "memory", "value", "turns", "starboard"] as const;
const keys = ["Far left", "Left", "Center", "Right", "Far right"];
export const rally = {
  id: "rally_knockdown_game",
  kind: "knockdown",
  controls: keys.flatMap((action, i) =>
    ["center", "ring", "disk"].map((tag) => ({
      action,
      part: "target_" + (i + 1) + "_" + tag,
    })),
  ),
  guidance:
    "Tap a numbered disk to lower it onto its pad. Raised or partially lowered disks earn no points. Tap again to stand it up. Reset device returns the entire row.",
  press(s, key) {
    const field = targets[keys.indexOf(key)];
    return field ? { ...s, [field]: s[field] === 1 ? 0 : 1 } : s;
  },
  move(s, key, x) {
    const field = targets[Number(key.slice(-1)) - 1];
    return field ? { ...s, [field]: x } : s;
  },
  pose: (s) =>
    Object.fromEntries(
      targets.map((field, i) => ["target_" + (i + 1), s[field]]),
    ),
  readout: (s) =>
    targets.reduce(
      (n, field, i) => n + (s[field] === 1 ? [2, 3, 5, 3, 2][i] : 0),
      0,
    ) + " / 15",
} as const satisfies Instrument;
