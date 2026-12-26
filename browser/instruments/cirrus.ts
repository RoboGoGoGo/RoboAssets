import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  return k === "gap"
    ? { ...s, port: x }
    : k === "angle"
      ? { ...s, starboard: x }
      : s;
}
export const cirrus = {
  id: "cirrus_air_diffuser",
  kind: "ductPoppet",
  controls: [
    { action: "Cone", part: "knob" },
    { action: "Cone", part: "disc" },
    { action: "Cone", part: "cone" },
    { action: "Damper", part: "lever" },
    { action: "Damper", part: "valve" },
  ],
  guidance:
    "Pull the face cone and turn the side lever. Drag gap and angle for finer adjustment. The opening index multiplies cone travel by the unblocked fraction of the butterfly disc. No air simulation.",
  move,
  press(s, k) {
    if (k === "Cone")
      return move(s, "gap", s.port >= 1 ? 0 : Math.min(1, s.port + 0.25));
    return move(
      s,
      "angle",
      s.starboard >= 1 ? 0 : Math.min(1, s.starboard + 0.5),
    );
  },
  pose: (s) => ({ gap: s.port, angle: s.starboard }),
  readout: (s) =>
    "OPEN " +
    Math.round(100 * s.port * (1 - Math.cos((s.starboard * Math.PI) / 2))) +
    "%",
} as const satisfies Instrument;
