import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function power(s: State) {
  return (s.port >= 0.5 ? 400 : 0) + (s.starboard >= 0.5 ? 600 : 0);
}
function move(s: State, k: string, x: number) {
  const next = { ...s };
  if (k === "low") next.port = x;
  else if (k === "boost") next.starboard = x;
  else if (k === "timer") next.seconds = x * 60;
  else return s;
  next.running = next.seconds > 0 && power(next) > 0;
  return next;
}
export const boreal = {
  id: "boreal_sectional_radiator",
  kind: "radiatorTimer",
  emitter: "lamp",
  controls: [
    { action: "Bank A", part: "low_switch" },
    { action: "Bank B", part: "boost_switch" },
    { action: "Wind", part: "knurl" },
    { action: "Wind", part: "dial" },
    { action: "Cancel", part: "index" },
  ],
  guidance:
    "Select either rocker or both. Wind adds 15 minutes up to an hour. The dial unwinds one minute per second while a bank is on. Both banks off pauses the dial. Cancel clears the timer.",
  move,
  press(s, k) {
    if (k === "Bank A") return move(s, "low", s.port >= 0.5 ? 0 : 1);
    if (k === "Bank B") return move(s, "boost", s.starboard >= 0.5 ? 0 : 1);
    return move(
      s,
      "timer",
      k === "Cancel" ? 0 : Math.min(60, 15 + s.seconds) / 60,
    );
  },
  pose: (s) => ({ low: s.port, boost: s.starboard, timer: s.seconds / 60 }),
  advance(s, dt) {
    const seconds = Math.max(0, s.seconds - dt);
    return { ...s, seconds, running: seconds > 0 };
  },
  readout: (s) =>
    s.seconds
      ? power(s) + "W " + Math.ceil(s.seconds) + "m"
      : power(s)
        ? "WIND"
        : "OFF",
} as const satisfies Instrument;
