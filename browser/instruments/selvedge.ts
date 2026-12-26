import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function fold(s: State, key: string, x: number) {
  if (key === "left" && !s.memory && !s.turns) return { ...s, value: x };
  if (key === "right" && !s.value && !s.turns) return { ...s, memory: x };
  if (key === "hem" && !s.value && !s.memory) return { ...s, turns: x };
  return s;
}

export const selvedge = {
  id: "selvedge_folding_board",
  kind: "garmentBoard",
  controls: [
    { action: "Left wing", part: "left_grip" },
    { action: "Left wing", part: "left_tag" },
    { action: "Right wing", part: "right_grip" },
    { action: "Right wing", part: "right_tag" },
    { action: "Hem", part: "hem_grip" },
    { action: "Hem", part: "hem_tag" },
  ],
  guidance:
    "Fold the numbered leaves in order. Use the same grip again to return each leaf before starting the next one.",
  press(s, key) {
    if (key === "Left wing") return fold(s, "left", s.value ? 0 : 1);
    if (key === "Right wing") return fold(s, "right", s.memory ? 0 : 1);
    return fold(s, "hem", s.turns ? 0 : 1);
  },
  move: fold,
  pose: (s) => ({ left: s.value, right: s.memory, hem: s.turns }),
  readout: (s) =>
    s.value
      ? "RETURN LEFT"
      : s.memory
        ? "RETURN RIGHT"
        : s.turns
          ? "RETURN HEM"
          : "FLAT",
} as const satisfies Instrument;
