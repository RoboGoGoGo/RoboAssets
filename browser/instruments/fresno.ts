import type { Instrument } from "./types.ts";
export const fresno = {
  id: "fresno_panel_light",
  kind: "panelLight",
  emitter: "panel",
  controls: [
    { action: "Power", part: "power_cap", key: "power" },
    { action: "Level", part: "level_cap", key: "level" },
    { action: "Tone", part: "tone_cap", key: "tone" },
  ],
  guidance:
    "Power toggles the diffuser. Level cycles brightness in 25% steps. Tone selects warm or cool white. Set each flag independently. The panel is emissive without projecting a beam.",
  press(s, key) {
    if (key === "Power") return { ...s, connected: !s.connected };
    if (!s.connected) return { ...s, message: "Switch on the light first" };
    if (key === "Level") return { ...s, brightness: (s.brightness % 100) + 25 };
    return { ...s, tone: s.tone === "Cool white" ? "" : "Cool white" };
  },
  illuminated: (s) => s.connected,
  readout: (s) =>
    s.connected ? (s.tone ? "COOL " : "WARM ") + s.brightness + "%" : "OFF",
} as const satisfies Instrument;
