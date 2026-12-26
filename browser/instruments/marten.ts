import type { Instrument } from "./types.ts";
export const marten = {
  id: "marten_rotary_index",
  kind: "rotaryFile",
  controls: [
    { action: "Next card", part: "wheel_1" },
    { action: "Previous card", part: "wheel_0" },
    { action: "Next card", part: "coin_1" },
    { action: "Previous card", part: "coin_0" },
  ],
  guidance:
    "Turn the right wheel for the next number or the left wheel for the previous one. Index rolls continuously. Each 45 degree step places another tab upright. Reset for card one.",
  press(s, key) {
    return {
      ...s,
      value:
        ((Math.round(s.value * 8) + (key === "Next card" ? 7 : 1)) % 8) / 8,
    };
  },
  move: (s, key, x) => (key === "index" ? { ...s, value: x } : s),
  pose: (s) => ({ index: s.value }),
  readout: (s) =>
    Math.abs(s.value * 8 - Math.round(s.value * 8)) > 0.05
      ? "TURN"
      : "CARD " + (1 + ((8 - Math.round(s.value * 8)) % 8)),
} as const satisfies Instrument;
