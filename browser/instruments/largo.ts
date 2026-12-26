import type { Instrument } from "./types.ts";
const speed: Record<string, number> = {
  Play: 1,
  "Fast forward": 6,
  Rewind: -6,
};
export const largo = {
  id: "largo_reel_deck",
  kind: "reelDeck",
  emitter: "lamp",
  controls: [
    { action: "Rewind", key: "rewind", part: "rewind_key" },
    { action: "Stop", key: "stop", part: "stop_key" },
    { action: "Play", key: "play", part: "play_key" },
    { action: "Fast forward", key: "wind", part: "wind_key" },
  ],
  guidance:
    "Play the silent 60 second cue. Rewind and Fast forward run six times faster. Stop to hold the counter. Both fixed-radius reels turn in step and stop at the leader. Drag either reel to jog within the current turn.",
  press(s, key) {
    const rate = speed[key] ?? 0;
    return {
      ...s,
      mode: key,
      running: rate > 0 ? s.elapsed < 60 : rate < 0 && s.elapsed > 0,
    };
  },
  advance(s, dt) {
    const t = Math.max(0, Math.min(60, s.elapsed + dt * speed[s.mode]));
    return { ...s, elapsed: t, running: speed[s.mode] > 0 ? t < 60 : t > 0 };
  },
  move(s, key, x) {
    if (key !== "feed" && key !== "takeup") return s;
    return {
      ...s,
      running: false,
      elapsed: Math.min(60, (Math.floor(s.elapsed * 0.24) + x) / 0.24),
    };
  },
  pose(s) {
    const angle = (s.elapsed * 0.24) % 1;
    return { feed: angle, takeup: angle };
  },
  readout: (s) => String(Math.floor(s.elapsed)).padStart(3, "0"),
} as const satisfies Instrument;
