import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function selector(s: State, x: number) {
  return { ...s, value: x, hold: false };
}
function sample(s: State) {
  if (!s.value) return "OFF";
  if (s.value !== 0.5 && s.value !== 1) return "SET";
  if (s.memory) return "OPEN";
  return s.value === 0.5 ? "2.18 A" : "60 Hz";
}
export const ember = {
  id: "ember_clamp_meter",
  kind: "splitCore",
  controls: [
    { action: "Open or close", part: "trigger" },
    { action: "Open or close", part: "moving" },
    { action: "Open or close", part: "tab" },
    { action: "Range", part: "lever" },
    { action: "Range", part: "pointer" },
    { action: "Range", part: "rotor" },
    { action: "Hold", part: "hold_key", key: "hold" },
  ],
  guidance:
    "Turn Range to A or Hz. Close the orange jaw for an illustrative reading. Hold freezes a valid reading even if the jaw opens. Turn the selector to clear Hold. The third step returns to Off.",
  press(s, key) {
    if (key === "Range")
      return selector(s, s.value < 0.5 ? 0.5 : s.value < 1 ? 1 : 0);
    if (key === "Open or close") return { ...s, memory: s.memory ? 0 : 1 };
    if (s.hold) return { ...s, hold: false };
    if (s.memory || !(s.value === 0.5 || s.value === 1))
      return { ...s, message: "Choose a range and close the jaw first" };
    return { ...s, hold: true, text: sample(s) };
  },
  move(s, key, x) {
    return key === "gate"
      ? { ...s, memory: x }
      : key === "dial"
        ? selector(s, x)
        : s;
  },
  pose: (s) => ({ gate: s.memory, dial: s.value }),
  readout: (s) => (s.hold ? "H " + s.text : sample(s)),
} as const satisfies Instrument;
