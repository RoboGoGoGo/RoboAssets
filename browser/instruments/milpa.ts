import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, key: string, value: number): State {
  if (key === "lever") {
    if (s.memory > 0 && value < 1)
      return { ...s, message: "Close the plate first" };
    return { ...s, value, message: "" };
  }
  if (key === "lid") {
    if (s.value < 1 && value > 0)
      return { ...s, message: "Raise the lever fully" };
    return { ...s, memory: value, message: "" };
  }
  return s;
}
export const milpa = {
  id: "milpa_tortilla_press",
  kind: "tortillaPress",
  controls: [
    { action: "Lift / press", part: "handle" },
    { action: "Open / close", part: "lift" },
  ],
  guidance:
    "Raise the long handle before lifting the plate by the side tab. Load the round bed, close the plate and lower the lever to press.",
  press(s, key) {
    return key === "Lift / press"
      ? move(s, "lever", s.value === 1 ? 0 : 1)
      : move(s, "lid", s.memory ? 0 : 1);
  },
  move,
  pose: (s) => ({ lever: s.value, lid: s.memory }),
  readout: (s) =>
    s.memory === 1
      ? "OPEN"
      : s.memory
        ? "LIFTING"
        : s.value === 1
          ? "RELEASED"
          : s.value
            ? "LEVER"
            : "PRESSED",
} as const satisfies Instrument;
