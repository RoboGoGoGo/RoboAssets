import type { Instrument } from "./types.ts";
export const swift = {
  id: "swift_arc_camera",
  kind: "cameraArm",
  emitter: "tally",
  controls: [
    { action: "Store A", part: "mark_a_cap", key: "mark_a" },
    { action: "Store B", part: "mark_b_cap", key: "mark_b" },
    { action: "Go", part: "go_cap", key: "go" },
    { action: "Stop", part: "stop_cap", key: "stop" },
  ],
  guidance:
    "Aim using Sweep. Store A and B at two different angles. Go travels to the opposite mark at 18 degrees per second. Stop holds position and Go resumes. The defaults span the whole arc.",
  press(s, key) {
    if (key === "Stop") return { ...s, running: false, mode: "" };
    if (key === "Store A")
      return { ...s, running: false, mode: "A", memory: s.value, channel: 0 };
    if (key === "Store B")
      return { ...s, running: false, mode: "B", level: s.value, channel: 1 };
    if (s.memory === s.level)
      return { ...s, message: "Choose two different marks" };
    const channel =
      s.value === s.memory ? 0 : s.value === s.level ? 1 : s.channel;
    return { ...s, running: true, channel, mode: channel ? "TO A" : "TO B" };
  },
  advance(s, dt) {
    const goal = s.channel ? s.memory : s.level;
    if (Math.abs(goal - s.value) <= dt / 7 + 1e-10)
      return {
        ...s,
        value: goal,
        running: false,
        channel: 1 - s.channel,
        mode: s.channel ? "A" : "B",
      };
    return { ...s, value: s.value + (Math.sign(goal - s.value) * dt) / 7 };
  },
  move: (s, key, value) =>
    key === "sweep" ? { ...s, value, running: false, mode: "" } : s,
  pose: (s) => ({ sweep: s.value }),
  readout: (s) =>
    (s.mode ? s.mode + " " : "") + (126 * s.value).toFixed(1) + " DEG",
} as const satisfies Instrument;
