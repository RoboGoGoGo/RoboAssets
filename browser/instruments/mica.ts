import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const seconds = (s: State) => [90, 180, 300, 60][s.channel];

function move(s: State, key: string, value: number): State {
  if (key === "lid") {
    if (s.memory > 0 && value < 1)
      return { ...s, message: "Lower the basket first" };
    return {
      ...s,
      value,
      running: false,
      mode: "",
      elapsed: 0,
      message: s.running ? "Cycle interrupted" : "",
    };
  }
  if (key === "basket") {
    if (s.value < 1) return { ...s, message: "Open the lid fully first" };
    return { ...s, memory: value, message: "" };
  }
  return s;
}
export const mica = {
  id: "mica_jewelry_cleaner",
  kind: "ultrasonic",
  emitter: "pulse",
  controls: [
    { action: "Open / close", part: "pull" },
    { action: "Lift / lower", part: "grip_1" },
    { action: "Lift / lower", part: "grip_0" },
    { action: "Time", part: "time_cap", key: "time" },
    { action: "Run / stop", part: "start_cap", key: "start" },
  ],
  guidance:
    "Open fully to lift the basket. Lower it and close the cover. Choose Time and Run / stop. Opening cancels a cycle.",
  move,
  press(s, action) {
    if (action === "Open / close") return move(s, "lid", s.value === 1 ? 0 : 1);
    if (action === "Lift / lower") return move(s, "basket", s.memory ? 0 : 1);
    if (action === "Time") {
      if (s.running) return { ...s, message: "Stop the cycle first" };
      return { ...s, channel: (s.channel + 1) % 4, mode: "" };
    }
    if (s.value > 0 || s.memory > 0)
      return { ...s, message: "Close the lid first" };
    return { ...s, running: !s.running, elapsed: 0, mode: "" };
  },
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    if (elapsed >= seconds(s))
      return { ...s, mode: "done", running: false, elapsed: 0 };
    return { ...s, elapsed };
  },
  pose: (s) => ({ lid: s.value, basket: s.memory }),
  readout(s) {
    if (s.memory) return "LIFTED";
    if (s.value) return "OPEN";
    return s.mode === "done"
      ? "DONE"
      : Math.ceil(seconds(s) - s.elapsed) + " SEC";
  },
} as const satisfies Instrument;
