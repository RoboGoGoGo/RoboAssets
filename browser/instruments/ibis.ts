import type { Instrument } from "./types.ts";

// Approximate the rod and bob by a 306 mm equivalent pendulum. Include
// the leading finite-amplitude correction at release and light damping.
const decay = 0.04;
function frequency(start: number) {
  const angle = ((start - 0.5) * 64 * Math.PI) / 180;
  return Math.sqrt(9.81 / 0.306) / (1 + (angle * angle) / 16);
}
export const ibis = {
  id: "ibis_gate_timer",
  kind: "gateTimer",
  emitter: "pulse",
  controls: [
    { action: "Release / stop", part: "run_cap", key: "run" },
    { action: "Release / stop", part: "bob" },
    { action: "Clear", part: "clear_cap", key: "clear" },
  ],
  guidance:
    "Pull Swing to either side, then release. Stop freezes the bob and Release resumes the same swing. Clear zeros the beam count without changing position.",
  press(s, key) {
    if (key === "Clear") return { ...s, channel: 0 };
    if (Math.abs(s.memory - 0.5) < 0.005)
      return { ...s, message: "Pull the bob off center" };
    return { ...s, running: !s.running };
  },
  move: (s, key, value) =>
    key === "swing"
      ? { ...s, running: false, value, memory: value, elapsed: 0 }
      : s,
  advance(s, dt) {
    const amplitude = s.memory - 0.5;
    const speed = frequency(s.memory);
    const end = Math.log(Math.abs(amplitude) / 0.005) / decay;
    const elapsed = Math.min(end, s.elapsed + dt);
    // Count every crossing even when multiple passes occur between frames.
    const crossings = (t: number) => Math.floor(0.5 + (speed * t) / Math.PI);
    const channel = s.channel + crossings(elapsed) - crossings(s.elapsed);
    if (elapsed >= end)
      return {
        ...s,
        running: false,
        channel,
        value: 0.5,
        memory: 0.5,
        elapsed: 0,
      };
    return {
      ...s,
      channel,
      elapsed,
      value:
        0.5 +
        amplitude * Math.exp(-decay * elapsed) * Math.cos(speed * elapsed),
    };
  },
  illuminated: (s) => s.running && Math.abs(s.value - 0.5) < 0.095,
  pose: (s) => ({ swing: s.value }),
  readout: (s) => String(s.channel),
} as const satisfies Instrument;
