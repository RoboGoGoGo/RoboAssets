import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, k: string, x: number) {
  if (k === "clamp") return { ...s, value: x };
  if (s.value) return { ...s, message: "Close the keeper before bending" };
  if (k === "west") return { ...s, port: x };
  return k === "east" ? { ...s, starboard: x } : s;
}
export const spar = {
  id: "spar_lead_former",
  kind: "leadFormer",
  controls: [
    { action: "Left bend", part: "west_grip" },
    { action: "Left bend", part: "west_jaw" },
    { action: "Right bend", part: "east_grip" },
    { action: "Right bend", part: "east_jaw" },
    { action: "Keeper", part: "pad" },
    { action: "Keeper", part: "bar" },
  ],
  guidance:
    "Close the keeper. Lift either handle to fold the wire through 90 degrees. The sliders allow intermediate angles. Lift the keeper to inspect the pair. Lower it to undo a bend for another trial.",
  move,
  press(s, k) {
    if (k === "Keeper") return move(s, "clamp", s.value ? 0 : 1);
    return k === "Left bend"
      ? move(s, "west", s.port ? 0 : 1)
      : move(s, "east", s.starboard ? 0 : 1);
  },
  pose: (s) => ({ west: s.port, east: s.starboard, clamp: s.value }),
  readout: (s) =>
    s.value
      ? "OPEN"
      : s.port === 1 && s.starboard === 1
        ? "26 mm"
        : Math.round(s.port * 90) + "° / " + Math.round(s.starboard * 90) + "°",
} as const satisfies Instrument;
