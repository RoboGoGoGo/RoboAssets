import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function slide(s: State, x: number) {
  return { ...s, value: x, running: x > 0 && s.running, elapsed: 0 };
}

export const chirp = {
  id: "chirp_pickup_pager",
  kind: "pickupPager",
  emitter: "lens",
  controls: [
    { action: "Check out / return", part: "face" },
    { action: "Check out / return", part: "coaster" },
    { action: "Call", key: "page", part: "page_cap" },
    { action: "End", key: "clear", part: "clear_cap" },
  ],
  guidance:
    "Slide 17 to the right stop to check out the pager. Call flashes the red lens. End cancels the message. Returning to the charging contacts also clears it. No wireless link or vibration.",
  press(s, key) {
    if (key === "Check out / return") return slide(s, s.value ? 0 : 1);
    if (key === "End") return { ...s, running: false, elapsed: 0 };
    if (s.value !== 1)
      return { ...s, message: "Slide to the right stop before calling" };
    return { ...s, running: true, elapsed: 0 };
  },
  advance: (s, dt) => ({ ...s, elapsed: (s.elapsed + dt) % 1 }),
  move: (s, key, x) => (key === "pager" ? slide(s, x) : s),
  pose: (s) => ({ pager: s.value }),
  illuminated: (s) => s.running && s.elapsed < 0.5,
  readout: (s) =>
    s.running
      ? "CALL 17"
      : s.value === 1
        ? "OUT 17"
        : s.value
          ? "MOVE"
          : "DOCK",
} as const satisfies Instrument;
