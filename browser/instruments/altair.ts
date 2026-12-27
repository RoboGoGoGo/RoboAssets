import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
const lit = (s: State) => s.port > 0.5 && s.running;
function move(s: State, k: string, x: number) {
  if (k === "power") return { ...s, port: x };
  if (k === "spin")
    return { ...s, turns: x, brightness: 0, seconds: 0, running: false };
  if (k === "aim") return { ...s, starboard: x };
  return s;
}
export const altair = {
  id: "altair_dynamo_light",
  kind: "bottleDynamo",
  emitter: "lens",
  controls: [
    { action: "Switch", part: "switch" },
    { action: "Roll", part: "roller" },
    { action: "Roll", part: "button" },
    { action: "Brake", part: "stripe" },
    { action: "Dip", part: "rim" },
    { action: "Dip", part: "bullet" },
  ],
  guidance:
    "Switch the light on, then roll the dynamo. The roller coasts for six seconds and the lens dims as it slows. Switch off to cut the light or brake to stop the roller. Dip lowers the lamp by 15 degrees per step.",
  move,
  press(s, k) {
    if (k === "Switch") return move(s, "power", s.port > 0.5 ? 0 : 1);
    if (k === "Dip")
      return move(
        s,
        "aim",
        s.starboard >= 1 ? 0 : Math.min(1, s.starboard + 0.5),
      );
    if (k === "Brake") return move(s, "spin", s.turns);
    return { ...s, seconds: 6, running: true, brightness: 100 };
  },
  pose: (s) => ({ power: s.port, spin: s.turns, aim: s.starboard }),
  advance(s, dt) {
    const seconds = Math.max(0, s.seconds - dt);
    const turns = (s.turns + (s.seconds ** 2 - seconds ** 2) / 6) % 1;
    return {
      ...s,
      seconds,
      turns,
      running: seconds > 0,
      brightness: (100 * seconds) / 6,
    };
  },
  illuminated: lit,
  readout: (s) =>
    (lit(s) ? Math.ceil(s.brightness) + "%" : s.port > 0.5 ? "READY" : "OFF") +
    " " +
    Math.round(s.starboard * 30) +
    "°",
} as const satisfies Instrument;
