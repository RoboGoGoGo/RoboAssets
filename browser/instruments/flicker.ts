import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
const rate = (s: State) => [24, 25, 30][s.channel];
function clap(s: State, value: number): State {
  const snap = s.value > 0 && !value;
  return {
    ...s,
    value,
    running: s.running && !snap,
    mode: snap ? "clap" : "",
    message: "",
  };
}
const pair = (n: number) => String(n).padStart(2, "0");
export const flicker = {
  id: "flicker_timecode_slate",
  kind: "slate",
  emitter: "lamp",
  controls: [
    { action: "Open / clap", part: "grip" },
    { action: "Open / clap", part: "clapper" },
    { action: "FPS", part: "rate_cap", key: "rate" },
    { action: "Run / stop", part: "run_cap", key: "run" },
    { action: "Zero", part: "clear_cap", key: "clear" },
  ],
  guidance:
    "Select FPS at zero. Run the clock, raise the stick, and clap it shut to freeze the frame. Run resumes. Zero clears the time.",
  press(s, key) {
    if (key === "Open / clap") return clap(s, s.value ? 0 : 1);
    if (key === "Zero") return { ...s, mode: "", running: false, elapsed: 0 };
    if (key === "FPS") {
      if (s.running || s.elapsed > 0)
        return { ...s, message: "Zero the clock first" };
      return { ...s, mode: "rate", channel: (s.channel + 1) % 3 };
    }
    return { ...s, running: !s.running, mode: "" };
  },
  advance: (s, dt) => ({ ...s, elapsed: (s.elapsed + dt) % 86400 }),
  pose: (s) => ({ stick: s.value }),
  move: (s, key, value) => (key === "stick" ? clap(s, value) : s),
  readout(s) {
    const fps = rate(s);
    if (s.mode === "rate") return fps + " FPS";
    const total = Math.floor(s.elapsed * fps + 1e-8) % (86400 * fps);
    const seconds = Math.floor(total / fps);
    return [
      Math.floor(seconds / 3600),
      Math.floor(seconds / 60) % 60,
      seconds % 60,
      total % fps,
    ]
      .map(pair)
      .join(":");
  },
} as const satisfies Instrument;
