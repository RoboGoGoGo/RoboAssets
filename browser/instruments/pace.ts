import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
const targets = [40, 55, 70, 85];
function move(s: State, k: string, x: number) {
  return k === "lock" ? { ...s, port: x, running: s.running && x === 1 } : s;
}
export const pace = {
  id: "pace_cycle_inflator",
  kind: "cycleChuck",
  emitter: "led",
  controls: [
    { action: "Chuck", part: "lever" },
    { action: "Chuck", part: "thumb" },
    { action: "Target", part: "target_key", key: "target" },
    { action: "Inflate or stop", part: "pump_key", key: "pump" },
    { action: "Bleed", part: "bleed_key", key: "bleed" },
  ],
  guidance:
    "Lift the cam to lock the simulated tyre to the chuck. Select a target, start and stop the pump or bleed five simulated psi. Unlock to disconnect. The last tyre pressure is retained. Values are illustrative.",
  move,
  press(s, k) {
    if (k === "Chuck") return move(s, "lock", s.port === 1 ? 0 : 1);
    if (k === "Target")
      return {
        ...s,
        running: false,
        channel: (s.channel + 1) % targets.length,
      };
    if (s.port !== 1) return { ...s, message: "Lock the chuck fully" };
    if (k === "Bleed")
      return { ...s, running: false, value: Math.max(0, s.value - 5) };
    return { ...s, running: !s.running && s.value < targets[s.channel] };
  },
  pose: (s) => ({ lock: s.port }),
  advance(s, dt) {
    const goal = targets[s.channel],
      value = Math.min(goal, s.value + 4 * dt);
    return { ...s, value, running: value < goal };
  },
  readout: (s) =>
    (s.port === 1 ? Math.floor(s.value) : "–") + "/" + targets[s.channel],
} as const satisfies Instrument;
