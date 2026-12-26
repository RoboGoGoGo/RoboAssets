import type { Instrument } from "./types.ts";
export const lyra = {
  id: "lyra_slide_viewer",
  kind: "slideViewer",
  emitter: "diffuser",
  controls: [
    { action: "Power", part: "power_cap", key: "power" },
    { action: "Level", part: "level_cap", key: "level" },
    { action: "Left", part: "back_cap", key: "back" },
    { action: "Right", part: "next_cap", key: "next" },
  ],
  guidance:
    "Turn on the light and select Level. Use Left or Right to align the lens with the next test target or drag Carriage by hand. A dash means the pointer is more than 2 mm from an index.",
  press(s, action) {
    if (action === "Power")
      return { ...s, connected: !s.connected, tone: "Cool white" };
    if (!s.connected) return { ...s, message: "Switch on first" };
    if (action === "Level")
      return { ...s, brightness: (s.brightness % 100) + 25 };
    const n = s.value * 3;
    const slot =
      action === "Left" ? Math.ceil(n - 1e-8) - 1 : Math.floor(n + 1e-8) + 1;
    return { ...s, value: Math.max(0, Math.min(3, slot)) / 3 };
  },
  move: (s, key, value) => (key === "carriage" ? { ...s, value } : s),
  pose: (s) => ({ carriage: s.value }),
  illuminated: (s) => s.connected,
  readout(s) {
    if (!s.connected) return "OFF";
    const index = Math.round(s.value * 3);
    return (
      (Math.abs(s.value * 192 - 64 * index) <= 2 ? index + 1 : "-") +
      " / " +
      s.brightness +
      "%"
    );
  },
} as const satisfies Instrument;
