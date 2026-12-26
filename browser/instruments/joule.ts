import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const volts = [0, 5, 9, 12];
function watts(s: State) {
  return volts[s.channel] * (0.5 + 1.5 * s.value);
}
function move(s: State, k: string, x: number) {
  if (k === "current") return { ...s, value: x };
  if (k === "fan" && !s.running) return { ...s, turns: x };
  return s;
}
export const joule = {
  id: "joule_electronic_load",
  kind: "currentSink",
  emitter: "indicator",
  controls: [
    { action: "Source", part: "jack_0" },
    { action: "Source", part: "jack_1" },
    { action: "Source", part: "plug_0" },
    { action: "Source", part: "plug_1" },
    { action: "Current", part: "dial" },
    { action: "Current", part: "pointer" },
    { action: "Load", part: "enable", key: "load" },
  ],
  guidance:
    "Tap a terminal for a simulated 5, 9 or 12 volt source. The knob selects 0.5 to 2 amps. Load displays watts and turns the fan. Changing source or pressing Load again stops the fan. The disconnected slider lets you inspect the rotor.",
  move,
  press(s, k) {
    if (k === "Source")
      return { ...s, channel: (s.channel + 1) % 4, running: false };
    if (k === "Current")
      return move(
        s,
        "current",
        s.value >= 0.999 ? 0 : Math.floor(s.value * 3 + 1.000001) / 3,
      );
    if (!s.channel) return { ...s, message: "Choose a source first" };
    return { ...s, running: !s.running };
  },
  pose: (s) => ({ fan: s.turns, current: s.value }),
  advance(s, dt) {
    return { ...s, turns: (s.turns + dt * (0.25 + watts(s) / 16)) % 1 };
  },
  readout: (s) =>
    s.running
      ? watts(s).toFixed(1) + " W"
      : s.channel
        ? volts[s.channel] + "V " + (0.5 + 1.5 * s.value).toFixed(1) + "A"
        : "0 W",
} as const satisfies Instrument;
