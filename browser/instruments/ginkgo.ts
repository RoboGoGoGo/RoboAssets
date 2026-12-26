import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function shift(s: State, t: number) {
  return { ...s, elapsed: t, running: t < 720, mode: t < 720 ? "IN" : "OUT" };
}
export const ginkgo = {
  id: "ginkgo_time_recorder",
  kind: "timeRecorder",
  controls: [
    { action: "Slide card", part: "clip" },
    { action: "Slide card", part: "card" },
    { action: "Clock in", key: "arrive", part: "arrive_key" },
    { action: "Clock out", key: "leave", part: "leave_key" },
  ],
  guidance:
    "Slide the staff card fully down, then clock in. One second represents one minute from 09:00. Remove the card during the shift. Reinsert it to clock out. Drag either hand to set elapsed time during the shift. At 12 hours the shift ends automatically. Reset for the next shift.",
  press(s, key) {
    if (key === "Slide card") return { ...s, value: s.value ? 0 : 1 };
    if (s.value !== 1) return { ...s, message: "Insert the card fully first" };
    if (key === "Clock in") {
      if (s.mode)
        return { ...s, message: "Reset before starting another shift" };
      return shift(s, 0);
    }
    return s.running
      ? { ...s, mode: "OUT", running: false }
      : { ...s, message: "Clock in first" };
  },
  move(s, key, x) {
    if (key === "ticket") return { ...s, value: x };
    if (!s.running) return s;
    if (key === "hours") return shift(s, x * 720);
    if (key === "minutes")
      return shift(s, (Math.floor(s.elapsed / 60) + x) * 60);
    return s;
  },
  pose: (s) => ({
    ticket: s.value,
    hours: s.elapsed / 720,
    minutes: (s.elapsed % 60) / 60,
  }),
  advance: (s, dt) => shift(s, Math.min(720, s.elapsed + dt)),
  readout: (s) =>
    s.mode
      ? s.mode + " " + Math.floor(s.elapsed) + " MIN"
      : s.value === 1
        ? "STAFF 15"
        : "READY",
} as const satisfies Instrument;
