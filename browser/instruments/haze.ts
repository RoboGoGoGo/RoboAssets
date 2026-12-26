import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const targets = [65, 55, 45];
const humidity = (s: State) => 72 - s.seconds;
function move(s: State, k: string, x: number) {
  if (k === "tank")
    return {
      ...s,
      port: x,
      running: false,
      value: 0,
      memory: x === 1 ? 0 : s.memory,
    };
  return k === "flap" ? { ...s, value: x, running: false } : s;
}
export const haze = {
  id: "haze_dehumidifier",
  kind: "humidityControl",
  emitter: "pilot",
  controls: [
    { action: "Dry", part: "power_key", key: "power" },
    { action: "Target", part: "setpoint_key", key: "setpoint" },
    { action: "Pull tank", part: "handle" },
    { action: "Pull tank", part: "panel" },
  ],
  guidance:
    "Select 65, 55 or 45 percent. Dry starts or stops an accelerated cycle from 72 percent. The tank fills after a drop of ten points. Pull it out fully to empty, close and restart. Reset device restores room humidity.",
  move,
  press(s, key) {
    if (key === "Pull tank") return move(s, "tank", s.port === 1 ? 0 : 1);
    if (key === "Target")
      return { ...s, channel: (s.channel + 1) % 3, running: false, value: 0 };
    if (s.port || s.memory >= 10)
      return { ...s, message: "Empty and reseat the tank" };
    if (s.running || humidity(s) <= targets[s.channel])
      return { ...s, running: false, value: 0 };
    return { ...s, running: true, elapsed: 0 };
  },
  pose: (s) => ({ tank: s.port, flap: s.value }),
  advance(s, dt) {
    const goal = 72 - targets[s.channel];
    const change = Math.min(dt, 10 - s.memory, goal - s.seconds);
    const seconds = s.seconds + change,
      memory = s.memory + change;
    const running = seconds < goal && memory < 10;
    const elapsed = s.elapsed + change;
    return {
      ...s,
      seconds,
      memory,
      running,
      elapsed,
      value: running ? 0.65 - 0.35 * Math.cos(elapsed * Math.PI) : 0,
    };
  },
  readout: (s) =>
    s.port === 1
      ? "EMPTY"
      : s.port
        ? "TANK"
        : s.memory >= 10
          ? "FULL"
          : Math.ceil(humidity(s)) + "/" + targets[s.channel] + "%",
} as const satisfies Instrument;
