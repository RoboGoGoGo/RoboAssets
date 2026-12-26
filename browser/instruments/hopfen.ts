import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function move(s: State, key: string, x: number) {
  if (key === "carriage") {
    if (s.value) return { ...s, message: "Raise the bell first" };
    return { ...s, port: x, hold: x === 1 ? false : s.hold };
  }
  if (key !== "ram" && key !== "lever") return s;
  if (s.port) return { ...s, message: "Push the sled fully home" };
  return { ...s, value: x, hold: x === 1 || s.hold };
}
export const hopfen = {
  id: "hopfen_crown_capper",
  kind: "bottleCapper",
  controls: [
    { action: "Bottle sled", part: "tab" },
    { action: "Bottle sled", part: "nose" },
    { action: "Bottle sled", part: "bottle" },
    { action: "Press lever", part: "grip" },
    { action: "Press lever", part: "rod" },
    { action: "Release", part: "stop" },
    { action: "Release", part: "bell" },
  ],
  guidance:
    "Seat the bottle. Pull the lever through a full quarter turn to seat the crown. Release the lever before withdrawing the sled. Full withdrawal resets the practice bottle. Both sliders drive the same stroke in Studio.",
  move,
  press(s, k) {
    if (k === "Bottle sled") return move(s, "carriage", s.port ? 0 : 1);
    return move(s, "lever", k === "Release" ? 0 : 1);
  },
  pose: (s) => ({ carriage: s.port, lever: s.value, ram: s.value }),
  readout: (s) =>
    s.port
      ? "OUT"
      : s.value === 1
        ? "PRESSED"
        : s.value
          ? Math.round(30 * s.value) + " mm"
          : s.hold
            ? "CAPPED"
            : "READY",
} as const satisfies Instrument;
