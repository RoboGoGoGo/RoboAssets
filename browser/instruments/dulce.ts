import type { Instrument } from "./types.ts";

export const dulce = {
  id: "dulce_syrup_station",
  kind: "syrupPump",
  controls: [
    { action: "Cocoa", part: "cocoa_pad", key: "cocoa" },
    { action: "Vanilla", part: "vanilla_pad", key: "vanilla" },
    { action: "Slide cup", part: "handle" },
  ],
  guidance:
    "Slide the cup to the left stop for 15 ml of cocoa or the right for 10 ml of vanilla. Full strokes count up to 100 ml. Reset device clears the counter. The glass remains empty.",
  press(s, key) {
    if (key === "Slide cup") return { ...s, value: s.value === 1 ? 0 : 1 };
    const left = key === "Cocoa";
    if (s.value !== (left ? 0 : 1))
      return { ...s, message: "Center the cup under the nozzle" };
    const ml = left ? 15 : 10;
    if (s.port + s.starboard + ml > 100)
      return { ...s, message: "Dose would exceed 100 ml" };
    return left
      ? { ...s, port: s.port + ml }
      : { ...s, starboard: s.starboard + ml };
  },
  move: (s, key, x) => (key === "cup" ? { ...s, value: x } : s),
  pose: (s) => ({ cup: s.value }),
  readout: (s) => s.port + s.starboard + " ML",
} as const satisfies Instrument;
