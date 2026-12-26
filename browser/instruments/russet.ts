import type { Instrument } from "./types.ts";
const rpm = [6, 12, 18];

export const russet = {
  id: "russet_roller_toaster",
  kind: "rollerToaster",
  emitter: "element",
  controls: [
    { action: "Run / stop", key: "run", part: "run_cap" },
    { action: "Heat", key: "heat", part: "heat_cap" },
    { action: "Speed", key: "rate", part: "rate_cap" },
    { action: "Crumb pan", part: "pull" },
  ],
  guidance:
    "Close the pan. Run starts all rollers toward the right. Set Speed, then Heat to switch on the element. Open the pan or move a roller to stop the drive and heating. The empty mechanism does not cook food.",
  press(s, key) {
    if (key === "Speed") return { ...s, channel: (s.channel + 1) % rpm.length };
    if (key === "Heat")
      return s.running
        ? { ...s, connected: !s.connected }
        : { ...s, message: "Start the rollers first" };
    if (key === "Crumb pan")
      return {
        ...s,
        memory: s.memory ? 0 : 1,
        running: false,
        connected: false,
      };
    if (s.memory) return { ...s, message: "Close the pan first" };
    return { ...s, running: !s.running, connected: false };
  },
  move(s, key, x) {
    if (key === "crumbs")
      return { ...s, memory: x, running: false, connected: false };
    if (key.startsWith("feed_"))
      return { ...s, value: x, running: false, connected: false };
    return s;
  },
  pose: (s) => ({
    crumbs: s.memory,
    ...Object.fromEntries(
      Array.from({ length: 11 }, (_, i) => ["feed_" + i, s.value]),
    ),
  }),
  advance: (s, dt) => ({
    ...s,
    value: (s.value + (rpm[s.channel] * dt) / 60) % 1,
  }),
  illuminated: (s) => s.connected && s.running,
  readout: (s) =>
    s.memory
      ? "PAN OPEN"
      : (s.running ? (s.connected ? "HOT " : "FEED ") : "OFF ") +
        rpm[s.channel],
} as const satisfies Instrument;
