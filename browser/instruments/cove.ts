import type { Instrument } from "./types.ts";
export const cove = {
  id: "cove_entry_intercom",
  kind: "intercom",
  emitter: "lamp",
  controls: [
    { action: "Call", part: "call_cap", key: "call" },
    { action: "Mic", part: "talk_cap", key: "talk" },
    { action: "End call", part: "end_cap", key: "end" },
    { action: "Privacy", part: "finger" },
  ],
  guidance:
    "Call starts a two-second simulated connection. Mic toggles mute once connected. End call also cancels dialing. Privacy slides the shield across the lens. No audio or video is captured.",
  press(s, action) {
    if (action === "End call") {
      s.running = s.connected = s.muted = false;
      s.elapsed = 0;
    } else if (action === "Call" && !s.connected) s.running = true;
    else if (action === "Mic") {
      if (s.connected) s.muted = !s.muted;
      else s.message = "Connect first";
    } else if (action === "Privacy") s.value = s.value === 1 ? 0 : 1;
    return s;
  },
  advance(s, dt) {
    const elapsed = s.elapsed + dt;
    return { ...s, elapsed, connected: elapsed >= 2, running: elapsed < 2 };
  },
  pose: (s) => ({ shutter: s.value }),
  move: (s, key, value) => (key === "shutter" ? { ...s, value } : s),
  illuminated: (s) => s.connected && !s.muted,
  readout(s) {
    if (s.running) return "RINGING";
    if (s.connected)
      return s.muted ? "MUTED" : s.value === 1 ? "VOICE" : "TALK";
    return s.value === 1 ? "PRIVATE" : "READY";
  },
} as const satisfies Instrument;
