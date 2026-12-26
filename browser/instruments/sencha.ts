import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
const duration = (s: State) => 60 * (s.channel + 2);
const travel = 1.5;
function move(s: State, key: string, value: number): State {
  if (key !== "basket" && key !== "cup") return s;
  if (s.running) return { ...s, message: "Stop the cycle first" };
  if (key === "cup") {
    if (s.value > 0) return { ...s, message: "Raise the basket first" };
    return { ...s, memory: value, mode: "", message: "" };
  }
  if (s.memory > 0) return { ...s, message: "Return the cup first" };
  return { ...s, value, mode: "", message: "" };
}
export const sencha = {
  id: "sencha_tea_steeper",
  kind: "steeper",
  controls: [
    { action: "Minutes", part: "time_cap", key: "time" },
    { action: "Start / stop", part: "steep_cap", key: "steep" },
    { action: "Lift / lower", part: "grip" },
    { action: "Serve / return", part: "handle" },
  ],
  guidance:
    "Return the cup and choose two to five minutes. Start lowers the basket and begins the countdown. Stop raises it early. Serve only when fully raised.",
  press(s, key) {
    if (key === "Serve / return") return move(s, "cup", s.memory ? 0 : 1);
    if (key === "Lift / lower") return move(s, "basket", s.value ? 0 : 1);
    if (key === "Minutes")
      return s.running
        ? { ...s, message: "Stop before changing time" }
        : { ...s, mode: "", channel: (s.channel + 1) % 4 };
    if (s.running)
      return s.value
        ? { ...s, mode: "lift" }
        : { ...s, mode: "", running: false };
    if (s.memory > 0) return { ...s, message: "Return the cup first" };
    return { ...s, running: true, mode: "brew", elapsed: s.value * travel };
  },
  advance(s, dt) {
    const end = travel + duration(s);
    const elapsed = s.elapsed + dt;
    const lift = s.mode === "lift" || elapsed >= end;
    const value =
      s.mode === "lift"
        ? Math.max(0, s.value - dt / travel)
        : lift
          ? Math.max(0, 1 - (elapsed - end) / travel)
          : Math.min(1, elapsed / travel);
    return {
      ...s,
      value,
      running: !lift || value > 0,
      mode: lift ? (value ? "lift" : "done") : "brew",
      elapsed,
    };
  },
  move,
  pose: (s) => ({ basket: s.value, cup: s.memory }),
  readout(s) {
    if (s.mode === "lift") return "UP";
    if (s.mode === "done") return "DONE";
    if (s.memory) return "OUT";
    const time =
      duration(s) -
      (s.running ? Math.floor(Math.max(0, s.elapsed - travel)) : 0);
    return Math.floor(time / 60) + ":" + String(time % 60).padStart(2, "0");
  },
} as const satisfies Instrument;
