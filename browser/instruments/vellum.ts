import type { Instrument } from "./types.ts";
export const vellum = {
  id: "vellum_tracing_board",
  kind: "tracingBoard",
  emitter: "diffuser",
  controls: [
    { action: "Power", part: "light_cap", key: "light" },
    { action: "Brightness", part: "level_cap", key: "level" },
    { action: "Left clip", part: "left_tab" },
    { action: "Right clip", part: "right_tab" },
    { action: "Back 10 mm", part: "grip_0" },
    { action: "Forward 10 mm", part: "grip_1" },
  ],
  guidance:
    "Power lights the tracing surface. Brightness cycles in 25% steps. Lift the clips to place a sheet. Slide Rule continuously or tap the orange grips for 10 mm steps toward the back or front. Read the front edge from the first division.",
  press(s, key) {
    if (key === "Power") return { ...s, connected: !s.connected };
    if (key === "Brightness")
      return s.connected
        ? { ...s, brightness: (s.brightness % 100) + 25 }
        : { ...s, message: "Switch on the panel first" };
    if (key === "Left clip") return { ...s, memory: s.memory ? 0 : 1 };
    if (key === "Right clip") return { ...s, turns: s.turns ? 0 : 1 };
    const mm = s.value * 280 + (key === "Back 10 mm" ? 10 : -10);
    return { ...s, value: Math.min(280, Math.max(0, mm)) / 280 };
  },
  move(s, key, v) {
    if (key === "rule") return { ...s, value: v };
    if (key === "left") return { ...s, memory: v };
    if (key === "right") return { ...s, turns: v };
    return s;
  },
  pose: (s) => ({ rule: s.value, left: s.memory, right: s.turns }),
  illuminated: (s) => s.connected,
  readout: (s) =>
    s.connected
      ? s.brightness + "% " + Math.round(s.value * 280) + " MM"
      : "OFF",
} as const satisfies Instrument;
