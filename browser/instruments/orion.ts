import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  if (k === "drag") return { ...s, port: x };
  if (k === "crank") return { ...s, starboard: x, running: false, value: 0 };
  return s;
}
export const orion = {
  id: "orion_hand_cycle",
  kind: "crankCycle",
  emitter: "lamp",
  controls: [
    { action: "Push", part: "grip_0" },
    { action: "Push", part: "grip_1" },
    { action: "Push", part: "arm_1" },
    { action: "Drag", part: "slider" },
    { action: "Cadence", part: "mode_key", key: "mode" },
    { action: "Brake", part: "brake_key", key: "brake" },
  ],
  guidance:
    "Push either handle to add 30 rpm up to 120. Drag increases resistance in four steps and wraps to minimum. Cadence switches between total revolutions and rpm. Brake stops both handles. Manual crank positioning stops the rotor and preserves the distance.",
  move,
  press(s, k) {
    if (k === "Brake") return { ...s, running: false, value: 0 };
    if (k === "Drag")
      return move(s, "drag", s.port >= 1 ? 0 : Math.min(1, s.port + 0.25));
    if (k === "Cadence") return { ...s, hold: !s.hold };
    return { ...s, value: Math.min(2, s.value + 0.5), running: true };
  },
  pose: (s) => ({ crank: s.starboard, drag: s.port }),
  advance(s, dt) {
    const deceleration = 0.125 + 0.375 * s.port;
    const value = Math.max(0, s.value - dt * deceleration);
    const distance = (s.value ** 2 - value ** 2) / (2 * deceleration);
    return {
      ...s,
      value,
      running: value > 0,
      turns: s.turns + distance,
      starboard: (s.starboard + distance) % 1,
    };
  },
  readout: (s) =>
    s.hold ? Math.round(s.value * 60) + " RPM" : s.turns.toFixed(1) + " REV",
} as const satisfies Instrument;
