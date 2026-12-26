import type { Instrument } from "./types.ts";
export const koa = {
  id: "koa_wheel_stand",
  kind: "wheelStand",
  controls: [
    { action: "Spin or stop", part: "rim" },
    { action: "Spin or stop", part: "marker" },
    { action: "Near probe", part: "near_wheel" },
    { action: "Near probe", part: "near_end" },
    { action: "Far probe", part: "far_wheel" },
    { action: "Far probe", part: "far_end" },
  ],
  guidance:
    "Set the near and far probes independently. Spin or stop, or drag Wheel. Read near / far gaps in mm at the probe centers. The deliberately tilted rim has 5.8 mm total lateral travel there.",
  press(s, key) {
    if (key === "Near probe") return { ...s, port: s.port === 1 ? 0 : 1 };
    if (key === "Far probe")
      return { ...s, starboard: s.starboard === 1 ? 0 : 1 };
    return { ...s, running: !s.running };
  },
  move(s, key, x) {
    if (key === "near") return { ...s, port: x };
    if (key === "far") return { ...s, starboard: x };
    return key === "wheel" ? { ...s, turns: x, running: false } : s;
  },
  pose: (s) => ({ near: s.port, far: s.starboard, wheel: s.turns }),
  advance: (s, dt) => ({ ...s, turns: (s.turns + dt / 6) % 1 }),
  readout(s) {
    // Probe centers in wheel coordinates are x=-174, z=-232 mm in the fixed frame.
    const a = 2 * Math.PI * s.turns;
    const offset = 0.01 * (-174 * Math.cos(a) + 232 * Math.sin(a));
    return (
      (17 - 13 * s.port + offset).toFixed(1) +
      " / " +
      (17 - 13 * s.starboard - offset).toFixed(1) +
      " mm"
    );
  },
} as const satisfies Instrument;
