import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function position(s: State, key: string, x: number) {
  if (key === "booklet")
    return s.value
      ? { ...s, message: "Release the clamp first" }
      : { ...s, memory: x, elapsed: 0 };
  if (key === "jaw" && x !== s.value)
    return { ...s, value: x, running: false, elapsed: 0 };
  return s;
}
export const quill = {
  id: "quill_spine_binder",
  kind: "thermalBinder",
  emitter: "pilot",
  controls: [
    { action: "Seat or lift", part: "cover" },
    { action: "Seat or lift", part: "board" },
    { action: "Clamp", part: "handle" },
    { action: "Clamp", part: "clamp" },
    { action: "Bind", part: "start_key", key: "start" },
    { action: "Stop", part: "stop_key", key: "stop" },
  ],
  guidance:
    "Seat the booklet fully and close the clamp. Bind heats for six seconds, then cools for four. Stop or release the clamp to interrupt. Open the clamp before lifting.",
  move: position,
  press(s, key) {
    if (key === "Seat or lift")
      return position(s, "booklet", s.memory === 1 ? 0 : 1);
    if (key === "Clamp") return position(s, "jaw", s.value ? 0 : 1);
    if (key === "Stop") return { ...s, running: false, elapsed: 0 };
    if (s.memory !== 1 || s.value !== 1)
      return { ...s, message: "Seat the booklet and close the clamp" };
    return s.running ? s : { ...s, elapsed: 0, running: true };
  },
  pose: (s) => ({ jaw: s.value, booklet: s.memory }),
  illuminated: (s) => s.running && s.elapsed < 6,
  advance(s, dt) {
    const elapsed = Math.min(10, s.elapsed + dt);
    return { ...s, elapsed, running: elapsed < 10 };
  },
  readout: (s) =>
    s.memory !== 1
      ? "LOAD"
      : s.value !== 1
        ? "CLAMP"
        : s.running
          ? s.elapsed < 6
            ? "HEAT " + Math.ceil(6 - s.elapsed)
            : "COOL " + Math.ceil(10 - s.elapsed)
          : s.elapsed === 10
            ? "DONE"
            : "READY",
} as const satisfies Instrument;
