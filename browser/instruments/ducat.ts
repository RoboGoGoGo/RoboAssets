import type { Instrument } from "./types.ts";
export const ducat = {
  id: "ducat_change_trainer",
  kind: "coinTrainer",
  controls: [
    { action: "5 cents", part: "five_tab" },
    { action: "5 cents", part: "five_pull" },
    { action: "10 cents", part: "ten_tab" },
    { action: "10 cents", part: "ten_pull" },
    { action: "25 cents", part: "quarter_tab" },
    { action: "25 cents", part: "quarter_pull" },
  ],
  guidance:
    "Extend a slide fully to count its token. Return the slide to remove its value. The fixed top tokens show the three sizes.",
  press(s, key) {
    if (key === "5 cents") return { ...s, value: s.value === 1 ? 0 : 1 };
    if (key === "10 cents") return { ...s, memory: s.memory === 1 ? 0 : 1 };
    return { ...s, turns: s.turns === 1 ? 0 : 1 };
  },
  move(s, key, x) {
    if (key === "five") return { ...s, value: x };
    if (key === "ten") return { ...s, memory: x };
    if (key === "quarter") return { ...s, turns: x };
    return s;
  },
  pose: (s) => ({ five: s.value, ten: s.memory, quarter: s.turns }),
  readout: (s) =>
    5 * Number(s.value === 1) +
    10 * Number(s.memory === 1) +
    25 * Number(s.turns === 1) +
    " CENTS",
} as const satisfies Instrument;
