import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const modes = ["OFF", "AUTO", "HEAT", "COOL"];
function active(s: State) {
  const delta = 16 + s.value - (21 + s.memory);
  return delta > 0
    ? s.channel === 1 || s.channel === 2
    : delta < 0 && (s.channel === 1 || s.channel === 3);
}
function set(s: State, change: Partial<State>) {
  const next = { ...s, ...change };
  return { ...next, running: active(next) };
}
export const solstice = {
  id: "solstice_room_thermostat",
  kind: "roomControl",
  emitter: "pilot",
  controls: [
    { action: "Warmer", part: "ring" },
    { action: "Cooler", part: "index" },
    { action: "Mode", part: "power", key: "mode" },
  ],
  guidance:
    "The display shows system mode, room temperature and target in Celsius. Turn the ring between 16 and 28. Mode cycles automatic, heat, cool and off. The simulated room starts at 21 and changes half a degree per second when active.",
  move(s, k, x) {
    return k === "dial" ? set(s, { value: Math.round(12 * x) }) : s;
  },
  press(s, k) {
    if (k === "Mode") return set(s, { channel: (s.channel + 1) % 4 });
    return set(s, {
      value: Math.min(12, Math.max(0, s.value + (k === "Warmer" ? 1 : -1))),
    });
  },
  pose: (s) => ({ dial: s.value / 12 }),
  advance(s, dt) {
    const target = s.value - 5;
    const memory = Math.max(
      s.memory - dt / 2,
      Math.min(s.memory + dt / 2, target),
    );
    return set(s, { memory });
  },
  readout: (s) =>
    modes[s.channel] + " " + Math.round(21 + s.memory) + "/" + (16 + s.value),
} as const satisfies Instrument;
