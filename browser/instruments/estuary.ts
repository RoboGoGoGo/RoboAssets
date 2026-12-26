import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function station(s: State) {
  const p = s.value * 3;
  return Math.abs(Math.round(p) - p) < 0.08 ? "ABCD"[Math.round(p)] : "";
}
export const estuary = {
  id: "estuary_monitor_router",
  kind: "monitorRoute",
  emitter: "lens",
  controls: [
    { action: "Route", part: "bus_ring" },
    { action: "Route", part: "pointer" },
    { action: "Trim", part: "gain_ring" },
    { action: "Mute", part: "key", key: "mute" },
  ],
  guidance:
    "Route selects A to D. Drag the bronze ring between stations to disconnect. Trim adjusts the shared level in steps of 25 or turn the inner dial continuously. Press Mute to silence or restore the selected route. Local readout only.",
  press(s, key) {
    if (key === "Route")
      return { ...s, value: ((Math.round(s.value * 3) + 1) % 4) / 3 };
    if (key === "Trim")
      return { ...s, memory: ((Math.round(s.memory * 4) + 1) % 5) / 4 };
    return { ...s, muted: !s.muted };
  },
  move(s, key, x) {
    if (key === "bus") return { ...s, value: x };
    if (key === "gain") return { ...s, memory: x };
    return s;
  },
  pose: (s) => ({ bus: s.value, gain: s.memory }),
  illuminated: (s) => !!station(s) && !s.muted && s.memory > 0,
  readout(s) {
    const name = station(s);
    return name
      ? name +
          " " +
          (s.muted
            ? "CUT"
            : String(Math.round(s.memory * 100)).padStart(2, "0"))
      : "OPEN";
  },
} as const satisfies Instrument;
