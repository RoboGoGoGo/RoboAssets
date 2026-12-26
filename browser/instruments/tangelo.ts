import type { Instrument } from "./types.ts";

export const tangelo = {
  id: "tangelo_citrus_juicer",
  kind: "citrusJuicer",
  emitter: "led",
  controls: [
    { action: "Run / stop", key: "run", part: "run_cap" },
    { action: "Reverse", key: "reverse", part: "reverse_cap" },
    { action: "Tip spout", part: "lip" },
  ],
  guidance:
    "Start or stop the reamer. Reverse while stopped. Tip spout lifts the channel to the parked position. The cone turns at an illustrative 45 rpm. No liquid is generated.",
  press(s, key) {
    if (key === "Tip spout") return { ...s, memory: s.memory ? 0 : 1 };
    if (key === "Run / stop") return { ...s, running: !s.running };
    return s.running
      ? { ...s, message: "Stop before reversing" }
      : { ...s, relative: !s.relative };
  },
  move(s, key, x) {
    if (key === "spout") return { ...s, memory: x };
    if (key === "rotor") return { ...s, value: x, running: false };
    return s;
  },
  pose: (s) => ({ rotor: s.value, spout: s.memory }),
  advance: (s, dt) => ({
    ...s,
    value: (((s.value + (s.relative ? -1 : 1) * dt * 0.75) % 1) + 1) % 1,
  }),
  readout: (s) =>
    (s.running ? "45 RPM " : "OFF ") + (s.relative ? "REV" : "FWD"),
} as const satisfies Instrument;
