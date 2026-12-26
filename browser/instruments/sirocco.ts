import type { Instrument } from "./types.ts";
const angles = ["port", "starboard", "value", "memory"] as const;
export const sirocco = {
  id: "sirocco_wall_register",
  kind: "airRegister",
  controls: [
    { action: "Open", key: "open", part: "open_key" },
    { action: "Stop", key: "stop", part: "stop_key" },
    { action: "Close", key: "close", part: "close_key" },
  ],
  guidance:
    "Open and Close drive all four vanes. Stop or adjust a single vane to pause. Vane 1 is at the top. The display shows mean angle, without an airflow calculation.",
  press(s, key) {
    return {
      ...s,
      running: key !== "Stop",
      mode: key === "Open" ? "OPEN" : key === "Close" ? "SHUT" : "",
    };
  },
  advance(s, dt) {
    const target = s.mode === "OPEN" ? 1 : 0;
    const next = { ...s };
    for (const axis of angles) {
      const gap = target - s[axis];
      next[axis] =
        Math.abs(gap) <= dt / 4 + 1e-9
          ? target
          : s[axis] + (Math.sign(gap) * dt) / 4;
    }
    next.running = angles.some((field) => next[field] !== target);
    return next;
  },
  move(s, key, x) {
    if (!/^vane_[1-4]$/.test(key)) return s;
    return {
      ...s,
      running: false,
      mode: "",
      [angles[Number(key.slice(-1)) - 1]]: x,
    };
  },
  pose: (s) => ({
    vane_1: s.port,
    vane_2: s.starboard,
    vane_3: s.value,
    vane_4: s.memory,
  }),
  readout: (s) =>
    (s.running ? s.mode + " " : "") +
    (21.5 * (s.value + s.port + s.starboard + s.memory)).toFixed(1) +
    "°",
} as const satisfies Instrument;
