import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
const delays = [5, 10, 20];
function move(s: State, k: string, x: number) {
  if (k !== "film" && k !== "focus") return s;
  return {
    ...s,
    running: false,
    seconds: 0,
    hold: false,
    ...(k === "film" ? { port: x } : { starboard: x }),
  };
}
export const argent = {
  id: "argent_photo_enlarger",
  kind: "negativeExposure",
  emitter: "lamp",
  controls: [
    { action: "Carrier", part: "handle" },
    { action: "Carrier", part: "stop" },
    { action: "Focus", part: "knurl" },
    { action: "Focus", part: "tube" },
    { action: "Seconds", part: "timer_key", key: "timer" },
    { action: "Expose or stop", part: "light_key", key: "light" },
  ],
  guidance:
    "Pull out the carrier to inspect the negative and push it home. Focus advances the lens by 6 mm per press. The sharp mark is at 12 mm. Set 5, 10 or 20 seconds and expose. Moving the lens or film cancels the exposure. The result is a focus indication only.",
  move,
  press(s, k) {
    if (k === "Carrier") return move(s, "film", s.port >= 0.5 ? 0 : 1);
    if (k === "Focus")
      return move(
        s,
        "focus",
        s.starboard === 1 ? 0 : Math.min(1, s.starboard + 0.25),
      );
    if (k === "Seconds")
      return s.running
        ? { ...s, message: "Stop the exposure first" }
        : { ...s, hold: false, channel: (s.channel + 1) % 3 };
    if (s.running) return { ...s, running: false, seconds: 0 };
    if (s.port) return { ...s, message: "Seat the carrier" };
    return { ...s, running: true, hold: false, seconds: delays[s.channel] };
  },
  pose: (s) => ({ film: s.port, focus: s.starboard }),
  advance(s, dt) {
    const seconds = Math.max(0, s.seconds - dt);
    return { ...s, seconds, running: seconds > 0, hold: !seconds };
  },
  readout(s) {
    if (s.port) return "CHECK";
    const sharp = Math.abs(s.starboard - 0.5) <= 1 / 48;
    if (s.running) return Math.ceil(s.seconds) + " s";
    if (s.hold) return sharp ? "SHARP" : "SOFT";
    return (
      delays[s.channel] +
      "s " +
      (sharp ? "OK" : Math.round(24 * s.starboard) + "mm")
    );
  },
} as const satisfies Instrument;
