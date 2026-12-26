import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function adjust(s: State, key: string, x: number) {
  if (key === "wand")
    return {
      ...s,
      value: x,
      ...(x < s.value ? { memory: 0, running: false } : {}),
    };
  if (key !== "valve") return s;
  if (x && s.value < 0.6)
    return { ...s, message: "Lower the wand at least 60% first" };
  if (x && s.peak >= 70)
    return { ...s, message: "Reset device for another cycle" };
  return { ...s, memory: x, running: x > 0 };
}

export const clover = {
  id: "clover_steam_trainer",
  kind: "steamTrainer",
  controls: [
    { action: "Move wand", part: "handle" },
    { action: "Move wand", part: "gland" },
    { action: "Turn valve", part: "knob" },
  ],
  guidance:
    "Lower the wand at least 60% to enable the valve. Vary the opening to change the illustrative warming rate. Lift the wand to interrupt. The display holds the reading and stops at 90°C. Reset for another trial. No real measurement.",
  press(s, key) {
    return key === "Move wand"
      ? adjust(s, "wand", s.value ? 0 : 1)
      : adjust(s, "valve", s.memory ? 0 : 1);
  },
  move: adjust,
  pose: (s) => ({ wand: s.value, valve: s.memory }),
  advance(s, dt) {
    const peak = Math.min(70, s.peak + s.memory * dt * 3);
    return { ...s, peak, ...(peak >= 70 ? { memory: 0, running: false } : {}) };
  },
  readout: (s) => (20 + s.peak).toFixed(1) + " C",
} as const satisfies Instrument;
