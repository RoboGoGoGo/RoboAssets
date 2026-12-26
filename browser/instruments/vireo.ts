import type { Instrument } from "./types.ts";
export const vireo = {
  id: "vireo_service_call",
  kind: "serviceCall",
  emitter: "pilot",
  controls: [
    { action: "Call", part: "plunger", key: "call" },
    { action: "Call", part: "legend", key: "call" },
    { action: "Acknowledge", part: "return_pad" },
    { action: "Acknowledge", part: "rail" },
  ],
  guidance:
    "Press CALL to raise the flag and light the pilot. Press the top rail all the way down to clear the request.",
  press(s, key) {
    return { ...s, value: key === "Call" ? 1 : 0 };
  },
  move: (s, key, x) => (key === "flag" ? { ...s, value: x } : s),
  pose: (s) => ({ flag: s.value }),
  illuminated: (s) => s.value > 0,
  readout: (s) => (s.value ? "HELP" : "READY"),
} as const satisfies Instrument;
