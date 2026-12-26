import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  if (k === "lid") return { ...s, starboard: x, channel: 0, running: false };
  if (k === "reel") return { ...s, port: x, channel: 0, running: false };
  return s;
}
export const halide = {
  id: "halide_spiral_tank",
  kind: "spiralTank",
  controls: [
    { action: "Cover", part: "grip" },
    { action: "Cover", part: "cap" },
    { action: "Cover", part: "bar" },
    { action: "Agitate or stop", part: "ring" },
    { action: "Agitate or stop", part: "flute_0" },
    { action: "Agitate or stop", part: "spindle" },
  ],
  guidance:
    "Open to inspect the spiral, close and press Agitate for a half turn. Repeated presses after each stroke alternate direction. Only full strokes with the cover shut count. Stop interrupts a stroke. Moving the cover or setting the reel position manually resets the count.",
  move,
  press(s, k) {
    if (k === "Cover") return move(s, "lid", s.starboard >= 0.5 ? 0 : 1);
    if (s.running) return { ...s, running: false };
    return {
      ...s,
      running: true,
      memory: s.port >= 0.5 ? s.port - 0.5 : s.port + 0.5,
    };
  },
  pose: (s) => ({ lid: s.starboard, reel: s.port }),
  advance(s, dt) {
    const distance = s.memory - s.port;
    const done = Math.abs(distance) <= dt / 2 + 1e-10;
    return {
      ...s,
      running: !done,
      port: done ? s.memory : s.port + (Math.sign(distance) * dt) / 2,
      channel: s.channel + (done && !s.starboard ? 1 : 0),
    };
  },
  readout: (s) =>
    s.starboard ? "OPEN" : s.running ? "TURN" : s.channel + " HALF",
} as const satisfies Instrument;
