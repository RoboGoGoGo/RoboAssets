import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function tread(key: string, action: string, ribs: number) {
  return [
    { action, key, part: key + "_pad" },
    ...[
      "shoe",
      "label",
      "nose",
      ...Array.from({ length: ribs }, (_, i) => "rib_" + i),
    ].map((part) => ({ action, part: key + "_" + part })),
  ];
}
function seek(s: State, t: number) {
  return {
    ...s,
    elapsed: Math.max(0, Math.min(90, t)),
    running: s.running && t < 90,
  };
}
function digits(n: number) {
  return String(Math.floor(n)).padStart(2, "0");
}
export const rosin = {
  id: "rosin_transcription_pedals",
  kind: "footTransport",
  emitter: "pilot",
  controls: [
    ...tread("rewind", "Back 5 s", 5),
    ...tread("play", "Play or pause", 8),
    ...tread("skip", "Forward 5 s", 5),
  ],
  guidance:
    "Tap the center tread for play or pause on a silent 90-second timeline. The two wings skip five seconds in either direction. Play at the end starts again.",
  press(s, key) {
    if (key === "Play or pause")
      return {
        ...s,
        running: !s.running,
        elapsed: s.elapsed >= 90 ? 0 : s.elapsed,
      };
    return seek(s, s.elapsed + (key === "Back 5 s" ? -5 : 5));
  },
  advance: (s, dt) => seek(s, s.elapsed + dt),
  readout: (s) => digits(s.elapsed / 60) + ":" + digits(s.elapsed % 60),
} as const satisfies Instrument;
