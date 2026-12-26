import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function wind(s: State) {
  if (s.turns === 1) return s;
  if (s.value !== 1) return { ...s, message: "Insert the token fully first" };
  if (s.seconds >= 60) return { ...s, message: "Maximum credit" };
  return {
    ...s,
    seconds: Math.min(60, s.seconds + 15),
    mode: "return",
    turns: 1,
    running: true,
  };
}
export const marlin = {
  id: "marlin_parking_meter",
  kind: "parkingMeter",
  controls: [
    { action: "Insert token", part: "token" },
    { action: "Wind", part: "grip" },
    { action: "Wind", part: "line" },
    { action: "Wind", part: "cap" },
  ],
  guidance:
    "Insert the captive token and wind to the stop. Credit increases by 15 minutes, up to 60. The handle springs back and the token resets. One second is a minute. Reset device clears credit.",
  press(s, key) {
    if (s.mode === "return") return s;
    if (key === "Insert token")
      return { ...s, value: s.value === 1 ? 0 : 1, turns: 0 };
    return wind(s);
  },
  move(s, key, x) {
    if (s.mode === "return") return s;
    if (key === "coin") return { ...s, value: x, turns: 0 };
    if (key === "wind" && s.value === 1)
      return x === 1 ? wind(s) : { ...s, turns: x };
    return s;
  },
  pose: (s) => ({ coin: s.value, wind: s.turns, pointer: s.seconds / 60 }),
  advance(s, dt) {
    const seconds = Math.max(0, s.seconds - dt);
    const returning = s.mode === "return";
    const turns = returning ? Math.max(0, s.turns - 2 * dt) : s.turns;
    return {
      ...s,
      seconds,
      value: returning ? 0 : s.value,
      turns,
      mode: returning && turns ? "return" : "",
      running: seconds > 0 || (returning && turns > 0),
    };
  },
  readout: (s) => (s.seconds ? Math.ceil(s.seconds) + " MIN" : "EXPIRED"),
} as const satisfies Instrument;
