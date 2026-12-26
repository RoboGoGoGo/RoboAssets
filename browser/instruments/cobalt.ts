import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, key: string, x: number) {
  if (key === "module")
    return s.value ? { ...s, message: "Unlock first" } : { ...s, memory: x };
  if (key === "cam")
    return s.memory !== 1
      ? { ...s, message: "Seat all eight pins first" }
      : { ...s, value: x };
  if (key === "left") return { ...s, port: x };
  if (key === "right") return { ...s, starboard: x };
  return s;
}
function high(s: State) {
  return s.memory === 1 && s.value === 1 && s.port === 1 && s.starboard === 1;
}
export const cobalt = {
  id: "cobalt_logic_trainer",
  kind: "logicSocket",
  emitter: "lamp",
  controls: [
    { action: "Seat or lift", part: "chip" },
    { action: "Seat or lift", part: "label" },
    { action: "Lock or release", part: "knob" },
    { action: "Lock or release", part: "arm" },
    { action: "Input A", part: "left_key" },
    { action: "Input B", part: "right_key" },
  ],
  guidance:
    "Seat the module and lower the orange lever. Push both switches forward to light the lamp. An intermediate position breaks contact. Lift the lever before raising the module.",
  move,
  press(s, key) {
    if (key === "Seat or lift")
      return move(s, "module", s.memory === 1 ? 0 : 1);
    if (key === "Lock or release") return move(s, "cam", s.value ? 0 : 1);
    return key === "Input A"
      ? move(s, "left", s.port === 1 ? 0 : 1)
      : move(s, "right", s.starboard === 1 ? 0 : 1);
  },
  pose: (s) => ({
    module: s.memory,
    cam: s.value,
    left: s.port,
    right: s.starboard,
  }),
  illuminated: high,
  readout: (s) =>
    s.memory !== 1
      ? "INSERT"
      : s.value !== 1
        ? "LOCK"
        : ![0, 1].includes(s.port) || ![0, 1].includes(s.starboard)
          ? "SET"
          : s.port + "&" + s.starboard + "=" + Number(high(s)),
} as const satisfies Instrument;
