import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, key: string, x: number) {
  if (key === "brake") return { ...s, memory: x };
  if (key !== "turn") return s;
  return s.memory === 1
    ? { ...s, message: "Release the brake before rotating" }
    : { ...s, value: x };
}
export const keel = {
  id: "keel_board_carrier",
  kind: "boardTurner",
  controls: [
    { action: "Flip", part: "wheel" },
    { action: "Flip", part: "board" },
    { action: "Flip", part: "insert" },
    { action: "Brake", part: "slide" },
    { action: "Brake", part: "groove" },
  ],
  guidance:
    "Flip to expose the solder joints or return to the component face. Turn sets intermediate angles. Push the brake fully home to lock. Press Brake again before rotating.",
  move,
  press: (s, key) =>
    key === "Flip"
      ? move(s, "turn", s.value >= 0.5 ? 0 : 1)
      : move(s, "brake", s.memory === 1 ? 0 : 1),
  pose: (s) => ({ turn: s.value, brake: s.memory }),
  readout: (s) =>
    (s.memory === 1 ? "LOCK " : "") +
    (s.value === 1
      ? "SOLDER"
      : s.value === 0
        ? "PARTS"
        : Math.round(s.value * 180) + "°"),
} as const satisfies Instrument;
