import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const volumes = [5, 10, 15];
function move(s: State, k: string, x: number) {
  if (k === "guard") return { ...s, port: x, running: false };
  if (k === "rotor" && s.port === 1) return { ...s, turns: x, elapsed: 0 };
  return s;
}
export const reef = {
  id: "reef_dosing_pump",
  kind: "tubeDoser",
  emitter: "status",
  controls: [
    { action: "Shield", part: "grip" },
    { action: "Shield", part: "window" },
    { action: "Volume", part: "volume_key", key: "volume" },
    { action: "Dose or pause", part: "run_key", key: "run" },
    { action: "Index", part: "boss" },
    { action: "Index", part: "witness" },
  ],
  guidance:
    "Choose a volume with the motor off. Close the shield and dose. The demonstration delivers 2.5 mL per revolution. Opening the shield pauses. With it fully open, Index turns one third of a revolution and clears the dose counter.",
  move,
  press(s, k) {
    if (k === "Shield") return move(s, "guard", s.port ? 0 : 1);
    if (k === "Volume")
      return s.running ? s : { ...s, channel: (s.channel + 1) % 3, elapsed: 0 };
    if (k === "Index")
      return s.port === 1
        ? move(s, "rotor", (s.turns + 1 / 3) % 1)
        : { ...s, message: "Open the shield fully first" };
    if (s.port) return { ...s, message: "Close the shield" };
    return {
      ...s,
      running: !s.running,
      elapsed: s.elapsed === volumes[s.channel] ? 0 : s.elapsed,
    };
  },
  pose: (s) => ({ guard: s.port, rotor: s.turns }),
  advance(s, dt) {
    const target = volumes[s.channel];
    const delivered = Math.min(dt * 1.25, target - s.elapsed);
    const elapsed = s.elapsed + delivered;
    return {
      ...s,
      elapsed,
      turns: (s.turns + delivered / 2.5) % 1,
      running: elapsed < target,
    };
  },
  readout: (s) =>
    s.port
      ? "OPEN"
      : s.elapsed === volumes[s.channel]
        ? "DONE"
        : !s.elapsed
          ? volumes[s.channel] + " mL"
          : s.elapsed.toFixed(1) + " mL",
} as const satisfies Instrument;
