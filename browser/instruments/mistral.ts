import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function stop(s: State) {
  return { ...s, channel: 0, running: false };
}
function move(s: State, k: string, x: number) {
  if (k === "cover") return stop({ ...s, port: x });
  if (k !== "level") return s;
  if (x > s.value && s.port < 0.9)
    return { ...s, message: "Open the hood to fill" };
  return stop({ ...s, value: x });
}
export const mistral = {
  id: "mistral_table_humidifier",
  kind: "mistChamber",
  emitter: "lamp",
  controls: [
    { action: "Hood", part: "tab" },
    { action: "Hood", part: "hood" },
    { action: "Refill", part: "bowl" },
    { action: "Refill", part: "wafer" },
    { action: "Mist", part: "switch", key: "mist" },
  ],
  guidance:
    "Raise the hood and refill, then close it. Mist selects low, high or off. The orange bob tracks the remaining charge. At high a full bowl lasts ten seconds. The dry cutoff and lid switch stop the cycle.",
  move,
  press(s, k) {
    if (k === "Hood") return move(s, "cover", s.port > 0.5 ? 0 : 1);
    if (k === "Refill") return move(s, "level", 1);
    if (s.port) return { ...s, message: "Close the hood first" };
    if (!s.value) return { ...s, message: "Fill the bowl first" };
    const channel = (s.channel + 1) % 3;
    return { ...s, channel, running: !!channel };
  },
  pose: (s) => ({ cover: s.port, level: s.value }),
  advance(s, dt) {
    const value = Math.max(0, s.value - (dt * s.channel) / 20);
    return value < 1e-10 ? stop({ ...s, value: 0 }) : { ...s, value };
  },
  readout: (s) =>
    (s.port ? "OPEN" : !s.value ? "DRY" : ["OFF", "LOW", "HIGH"][s.channel]) +
    " " +
    Math.ceil(s.value * 100) +
    "%",
} as const satisfies Instrument;
