import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function open(s: State, value: number): State {
  return {
    ...s,
    running: false,
    value,
    message: value ? "Close the lid to advance" : "",
  };
}
export const mallow = {
  id: "mallow_pet_feeder",
  kind: "feeder",
  controls: [
    { action: "Next bowl", part: "index_cap", key: "index" },
    { action: "Stop", part: "stop_cap", key: "stop" },
    { action: "Open / close", part: "tab" },
  ],
  guidance:
    "Open the lid to refill. Close and press Next bowl to advance. Stop holds the tray between bowls. Opening the lid cancels powered movement.",
  press(s, action) {
    if (action === "Open / close") return open(s, s.value ? 0 : 1);
    if (action === "Stop") s.running = false;
    else if (s.value > 0) s.message = "Close the lid to advance";
    else if (!s.running) {
      if (s.turns === 1) s.turns = 0;
      s.channel = Math.floor(3 * s.turns) + 1;
      s.running = true;
    }
    return s;
  },
  advance(s, dt) {
    const end = s.channel / 3;
    const turns = Math.min(end, s.turns + dt / 3);
    return { ...s, turns, running: turns < end };
  },
  move(s, name, value) {
    if (name === "lid") return open(s, value);
    if (name === "tray") return { ...s, turns: value, running: false };
    return s;
  },
  pose: (s) => ({ tray: s.turns, lid: s.value }),
  readout(s) {
    if (s.value > 0) return "OPEN";
    if (s.running) return "MOVING";
    const pos = s.turns * 3;
    if (Math.abs(pos - Math.round(pos)) > 1e-6) return "PAUSED";
    return "BOWL " + (1 + (Math.round(pos) % 3));
  },
} as const satisfies Instrument;
