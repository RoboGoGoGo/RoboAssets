import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  if (k === "lock")
    return s.port
      ? { ...s, message: "Shut the fire door first" }
      : { ...s, value: x };
  if (k === "door")
    return s.value < 1
      ? { ...s, message: "Lift the catch first" }
      : { ...s, port: x };
  if (k === "air") return { ...s, memory: x };
  if (k === "ash") return { ...s, starboard: x };
  return s;
}
export const tamarack = {
  id: "tamarack_wood_stove",
  kind: "stoveLatch",
  controls: [
    { action: "Catch", part: "button" },
    { action: "Catch", part: "catch" },
    { action: "Fire door", part: "knob" },
    { action: "Fire door", part: "pane" },
    { action: "Draft", part: "thumb" },
    { action: "Draft", part: "shutter" },
    { action: "Ash pan", part: "pull" },
    { action: "Ash pan", part: "apron" },
  ],
  guidance:
    "Cold stove. Lift the brass catch fully before swinging the door. The catch can rotate again when the door closes. Slide the header shutter to change the draft opening or draw out the ash pan on its runners.",
  move,
  press(s, k) {
    if (k === "Catch") return move(s, "lock", s.value === 1 ? 0 : 1);
    if (k === "Fire door") return move(s, "door", s.port >= 0.5 ? 0 : 1);
    if (k === "Draft")
      return move(s, "air", s.memory === 1 ? 0 : Math.min(1, s.memory + 0.5));
    return move(s, "ash", s.starboard >= 0.5 ? 0 : 1);
  },
  pose: (s) => ({
    lock: s.value,
    door: s.port,
    air: s.memory,
    ash: s.starboard,
  }),
  readout: (s) =>
    (s.port ? "OPEN" : s.value === 1 ? "FREE" : "LATCHED") +
    " " +
    Math.round(s.memory * 100) +
    "%" +
    (s.starboard ? " PAN" : ""),
} as const satisfies Instrument;
