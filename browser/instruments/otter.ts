import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";

function start(s: State, plate: number, hold: boolean) {
  return {
    ...s,
    value: plate,
    hold,
    running: true,
    mode: "OPENING",
    elapsed: 0,
  };
}

export const otter = {
  id: "otter_pet_passage",
  kind: "petPassage",
  emitter: "status",
  controls: [
    { action: "Treadle", part: "mat" },
    { action: "Treadle", part: "stripe" },
    ...Array.from({ length: 9 }, (_, i) => ({
      action: "Treadle",
      part: "tread_" + i,
    })),
    { action: "Hold open", key: "hold", part: "hold_cap" },
    { action: "Auto", key: "auto", part: "auto_cap" },
  ],
  guidance:
    "Tap the treadle to open. Tap again to unload it. In Auto the door waits three seconds after opening and unloading before closing. Hold open keeps it clear. Slide either panel to pause. The treadle is a manual simulation input.",
  press(s, key) {
    if (key === "Treadle") return start(s, s.value ? 0 : 1, s.hold);
    if (key === "Auto" && !s.value && !s.port && !s.starboard)
      return { ...s, hold: false, mode: "", running: false };
    return start(s, s.value, key === "Hold open");
  },
  move(s, key, x) {
    if (key === "plate") return start(s, x >= 0.5 ? 1 : 0, s.hold);
    if (key === "left" || key === "right") {
      if (s.value || s.hold)
        return { ...s, message: "Release the treadle and select Auto first" };
      return {
        ...s,
        [key === "left" ? "port" : "starboard"]: x,
        running: false,
        mode: "MANUAL",
      };
    }
    return s;
  },
  advance(s, dt) {
    let { port, starboard, mode, elapsed } = s;
    if (mode === "OPENING") {
      const time = 1 - Math.min(port, starboard);
      port = Math.min(1, port + dt);
      starboard = Math.min(1, starboard + dt);
      if (dt < time) return { ...s, port, starboard };
      dt -= time;
      if (s.value || s.hold)
        return {
          ...s,
          port,
          starboard,
          running: false,
          mode: s.hold ? "HELD" : "OPEN",
        };
      mode = "WAIT";
    }
    if (mode === "WAIT") {
      elapsed += dt;
      if (elapsed < 3) return { ...s, port, starboard, mode, elapsed };
      dt = elapsed - 3;
      mode = "CLOSING";
    }
    port = Math.max(0, port - dt);
    starboard = Math.max(0, starboard - dt);
    return {
      ...s,
      port,
      starboard,
      mode: port || starboard ? mode : "",
      running: !!(port || starboard),
      elapsed: 0,
    };
  },
  pose: (s) => ({ plate: s.value, left: s.port, right: s.starboard }),
  illuminated: (s) => s.port === 1 && s.starboard === 1,
  readout: (s) => s.mode || "CLOSED",
} as const satisfies Instrument;
