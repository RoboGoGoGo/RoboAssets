import type { Instrument } from "./types.ts";
function clip(name: string, action: string) {
  return ["leaf", "push", "strap", "line_0", "line_1", "line_2", "line_3"].map(
    (k) => ({ action, part: name + "_" + k }),
  );
}
export const balsa = {
  id: "balsa_trouser_hanger",
  kind: "garmentClip",
  controls: [
    ...clip("left", "Left clip"),
    ...clip("right", "Right clip"),
    { action: "Swivel", part: "wire" },
    { action: "Swivel", part: "sleeve" },
    { action: "Swivel", part: "tip" },
  ],
  guidance:
    "Squeeze the left or right thumb pad. Studio holds it open until pressed again. Swivel steps the hook by 90 degrees. Sliders give continuous movement.",
  press(s, key) {
    if (key === "Left clip") return { ...s, port: s.port ? 0 : 1 };
    if (key === "Right clip") return { ...s, starboard: s.starboard ? 0 : 1 };
    return { ...s, turns: (s.turns + 0.25) % 1 };
  },
  move(s, key, x) {
    if (key === "left") return { ...s, port: x };
    if (key === "right") return { ...s, starboard: x };
    return key === "hook" ? { ...s, turns: x } : s;
  },
  pose: (s) => ({ left: s.port, right: s.starboard, hook: s.turns }),
  readout(s) {
    const clips =
      s.port && s.starboard
        ? "BOTH"
        : s.port
          ? "LEFT"
          : s.starboard
            ? "RIGHT"
            : "CLOSED";
    return clips + " " + Math.round(360 * s.turns) + "°";
  },
} as const satisfies Instrument;
