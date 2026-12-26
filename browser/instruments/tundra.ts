import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function zones(s: State, left: number, right: number) {
  return {
    ...s,
    seconds: left,
    elapsed: right,
    running: left > 0 || right > 0,
  };
}
const minutes = (remaining: number) =>
  remaining ? String(Math.ceil(remaining / 60)) : "--";

export const tundra = {
  id: "tundra_boot_dryer",
  kind: "bootDryer",
  controls: [
    { action: "Left timer", part: "west_cap", key: "west" },
    { action: "Right timer", part: "east_cap", key: "east" },
  ],
  guidance:
    "Adjust Left and Right tube heights before starting. Each key starts or cancels a 30 minute timer on its own side. Moving a tube cancels its timer. The display shows remaining minutes.",
  press(s, key) {
    return key === "Left timer"
      ? zones(s, s.seconds ? 0 : 1800, s.elapsed)
      : zones(s, s.seconds, s.elapsed ? 0 : 1800);
  },
  advance: (s, dt) =>
    zones(s, Math.max(0, s.seconds - dt), Math.max(0, s.elapsed - dt)),
  move(s, key, x) {
    if (key === "left" && x !== s.port)
      return zones({ ...s, port: x }, 0, s.elapsed);
    if (key === "right" && x !== s.starboard)
      return zones({ ...s, starboard: x }, s.seconds, 0);
    return s;
  },
  pose: (s) => ({ left: s.port, right: s.starboard }),
  readout: (s) => "L " + minutes(s.seconds) + " R " + minutes(s.elapsed),
} as const satisfies Instrument;
