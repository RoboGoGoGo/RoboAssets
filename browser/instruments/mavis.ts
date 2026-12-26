import type { Instrument } from "./types.ts";

// English lowercase letters in reading order. Dot 1 is upper left,
// dot 4 upper right. Raw patterns outside the alphabet stay visible.
const dots = [
  "1",
  "12",
  "14",
  "145",
  "15",
  "124",
  "1245",
  "125",
  "24",
  "245",
  "13",
  "123",
  "134",
  "1345",
  "135",
  "1234",
  "12345",
  "1235",
  "234",
  "2345",
  "136",
  "1236",
  "2456",
  "1346",
  "13456",
  "1356",
];
const digit = (i: number) => 1 << i;
const alphabet = dots.map((pattern) =>
  [...pattern].reduce((mask, n) => mask | digit(Number(n) - 1), 0),
);

export const mavis = {
  id: "mavis_braille_cell",
  kind: "brailleCell",
  controls: [
    { action: "Dot 1", part: "dot_1_dome" },
    { action: "Dot 2", part: "dot_2_dome" },
    { action: "Dot 3", part: "dot_3_dome" },
    { action: "Dot 4", part: "dot_4_dome" },
    { action: "Dot 5", part: "dot_5_dome" },
    { action: "Dot 6", part: "dot_6_dome" },
    { action: "Clear", key: "clear", part: "clear_cap" },
    { action: "Next letter", key: "next", part: "next_cap" },
  ],
  guidance:
    "Tap dots to set a letter. Read down the left column from 1 to 3 and the right from 4 to 6. Next letter cycles through a–z. Clear retracts all six. Other patterns show their dot numbers.",
  press(s, key) {
    if (key === "Clear") return { ...s, value: 0 };
    if (key === "Next letter")
      return { ...s, value: alphabet[(alphabet.indexOf(s.value) + 1) % 26] };
    return { ...s, value: s.value ^ digit(Number(key.slice(-1)) - 1) };
  },
  move(s, key, x) {
    if (!/^dot_[1-6]$/.test(key)) return s;
    const bit = digit(Number(key.slice(-1)) - 1);
    return { ...s, value: x >= 0.5 ? s.value | bit : s.value & ~bit };
  },
  pose(s) {
    return Object.fromEntries(
      Array.from({ length: 6 }, (_, i) => [
        "dot_" + (i + 1),
        Number(Boolean(s.value & digit(i))),
      ]),
    );
  },
  readout(s) {
    if (!s.value) return "BLANK";
    const i = alphabet.indexOf(s.value);
    const selected = [..."123456"]
      .filter((_, j) => s.value & digit(j))
      .join("");
    return i < 0 ? selected : String.fromCharCode(97 + i) + " " + selected;
  },
} as const satisfies Instrument;
