import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function swing(s: State, x: number) {
  return { ...s, value: x, running: false, elapsed: 0 };
}

export const linnet = {
  id: "linnet_conference_mic",
  kind: "conferenceMic",
  emitter: "cue",
  controls: [
    { action: "Aim across", part: "capsule" },
    { action: "Aim across", part: "turret" },
    { action: "Talk / mute", key: "talk", part: "paddle" },
  ],
  guidance:
    "Aim across turns the neck a quarter turn or brings it back. Press Talk to light the ring for a 30 second speaking slot. Press again to mute. Moving the microphone clears the slot. No audio recording.",
  press(s, key) {
    if (key === "Aim across") return swing(s, s.value ? 0 : 1);
    return { ...s, elapsed: 0, running: !s.running };
  },
  move: (s, key, x) => (key === "aim" ? swing(s, x) : s),
  pose: (s) => ({ aim: s.value }),
  advance(s, dt) {
    const elapsed = Math.min(s.elapsed + dt, 30);
    return { ...s, elapsed, running: elapsed < 30 };
  },
  readout: (s) => (s.running ? "ON " + Math.ceil(30 - s.elapsed) : "OFF"),
} as const satisfies Instrument;
