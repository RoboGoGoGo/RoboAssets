import type { Instrument } from "./types.ts";
export const barlow = {
  id: "barlow_thickness_gauge",
  kind: "thicknessGauge",
  controls: [
    { action: "Lift", part: "handle" },
    { action: "Lift", part: "crown" },
    { action: "Release", part: "tip" },
    { action: "Release", part: "stem" },
  ],
  guidance:
    "Lift to open 20 mm, or slide the probe or pointer to a chosen gap. Major dots are 1 mm and small dots are 0.25 mm. Release for a slowed spring return. Studio shows the gap without sensing a workpiece.",
  press(s, key) {
    return key === "Lift"
      ? { ...s, value: 1, running: false }
      : { ...s, running: s.value > 0, elapsed: 0, memory: s.value };
  },
  move: (s, key, x) =>
    key === "probe" || key === "needle"
      ? { ...s, value: x, running: false }
      : s,
  advance(s, dt) {
    // Critically damped return, slowed to make the last few divisions visible.
    const elapsed = s.elapsed + dt;
    const gap = s.memory * (1 + 10 * elapsed) * Math.exp(-10 * elapsed);
    return {
      ...s,
      elapsed,
      value: gap < 0.00025 ? 0 : gap,
      running: gap >= 0.00025,
    };
  },
  pose: (s) => ({ probe: s.value, needle: s.value }),
  readout: (s) => (s.value * 20).toFixed(2) + " mm",
} as const satisfies Instrument;
