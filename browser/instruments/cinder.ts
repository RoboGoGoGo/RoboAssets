import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

const stages = ["WARM", "HOLD", "COOL"];
// Accelerated simulated phase lengths, in seconds.
const programs = [
  [8, 6, 12],
  [15, 12, 20],
  [23, 24, 30],
];
function lift(s: State, value: number): State {
  return s.running
    ? { ...s, message: "Stop the cycle first" }
    : { ...s, value, mode: "", message: "" };
}
export const cinder = {
  id: "cinder_bell_kiln",
  kind: "kiln",
  emitter: "signal",
  controls: [
    { action: "Lift / lower", part: "handle" },
    { action: "Program", part: "program_cap", key: "program" },
    { action: "Run / stop", part: "cycle_cap", key: "cycle" },
  ],
  guidance:
    "Lift the hood to load the shelf. Lower it and choose a program. Run / stop starts or cancels an accelerated three-phase simulation. The lift locks during a cycle.",
  press(s, key) {
    if (key === "Lift / lower") return lift(s, s.value ? 0 : 1);
    if (key === "Program")
      return s.running
        ? { ...s, message: "Stop before selecting a program" }
        : { ...s, channel: (s.channel + 1) % programs.length, mode: "" };
    if (s.value > 0) return { ...s, message: "Lower the hood first" };
    return {
      ...s,
      running: !s.running,
      mode: s.running ? "" : "WARM",
      elapsed: 0,
    };
  },
  move: (s, key, value) => (key === "hood" ? lift(s, value) : s),
  pose: (s) => ({ hood: s.value }),
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    let end = 0;
    for (const [i, length] of programs[s.channel].entries()) {
      end += length;
      if (elapsed < end) return { ...s, elapsed, mode: stages[i] };
    }
    return { ...s, elapsed: 0, mode: "DONE", running: false };
  },
  readout: (s) =>
    s.value ? "OPEN" : s.mode || "P" + (s.channel + 1) + " IDLE",
} as const satisfies Instrument;
