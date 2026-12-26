import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function move(s: State, k: string, x: number) {
  if (k === "media") {
    if (s.port !== 1 || s.starboard !== 1)
      return { ...s, message: "Close both valves for service" };
    return { ...s, value: x, seconds: x === 1 ? 0 : s.seconds, memory: 0 };
  }
  if (k !== "inlet" && k !== "outlet") return s;
  if (s.value)
    return { ...s, message: "Reseat the cartridge before opening a valve" };
  return { ...s, [k === "inlet" ? "port" : "starboard"]: x, running: false };
}
export const kelp = {
  id: "kelp_canister_filter",
  kind: "aquariumFilter",
  emitter: "lamp",
  controls: [
    { action: "Inlet", part: "inlet_handle" },
    { action: "Outlet", part: "outlet_handle" },
    { action: "Service", part: "grip" },
    { action: "Service", part: "cassette" },
    { action: "Prime", part: "push", key: "prime" },
    { action: "Pump", part: "key", key: "pump" },
  ],
  guidance:
    "Both valves start upright and open. Prime twice and pump. Turning a valve stops flow. After 30 simulated litres, turn both handles flat and pull the cartridge fully out to renew it. Reseat, reopen and prime.",
  move,
  press(s, k) {
    if (k === "Inlet") return move(s, "inlet", s.port ? 0 : 1);
    if (k === "Outlet") return move(s, "outlet", s.starboard ? 0 : 1);
    if (k === "Service") return move(s, "media", s.value === 1 ? 0 : 1);
    if (s.port || s.starboard || s.value)
      return { ...s, message: "Seat the cartridge and fully open both valves" };
    if (s.seconds >= 30) return { ...s, message: "Service the cartridge" };
    if (k === "Prime") return { ...s, memory: Math.min(2, s.memory + 1) };
    return s.memory === 2
      ? { ...s, running: !s.running }
      : { ...s, message: "Two primer strokes needed" };
  },
  pose: (s) => ({ inlet: s.port, outlet: s.starboard, media: s.value }),
  advance(s, dt) {
    const seconds = Math.min(30, s.seconds + dt * 2);
    return { ...s, seconds, running: seconds < 30 };
  },
  readout: (s) =>
    s.value
      ? "OUT"
      : s.port === 1 && s.starboard === 1
        ? "CLOSED"
        : s.port || s.starboard
          ? "VALVE"
          : s.seconds === 30
            ? "CHANGE"
            : s.memory < 2
              ? s.memory + " / 2"
              : Math.floor(s.seconds) + " L",
} as const satisfies Instrument;
