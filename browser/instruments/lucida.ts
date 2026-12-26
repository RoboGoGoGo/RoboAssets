import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";
function move(s: State, k: string, x: number) {
  const left = k.startsWith("left");
  if (k.endsWith("_clip")) {
    if (left ? s.port : s.starboard)
      return { ...s, message: "Close that leaf first" };
    return left ? { ...s, value: x } : { ...s, memory: x };
  }
  if (k !== "left" && k !== "right") return s;
  if ((left ? s.value : s.memory) < 1)
    return { ...s, message: "Turn that clip fully" };
  return left ? { ...s, port: x } : { ...s, starboard: x };
}
export const lucida = {
  id: "lucida_contact_frame",
  kind: "contactPrint",
  controls: [
    { action: "Left clip", part: "left_rib" },
    { action: "Left clip", part: "left_tongue" },
    { action: "Right clip", part: "right_rib" },
    { action: "Right clip", part: "right_tongue" },
    { action: "Left leaf", part: "left_pull" },
    { action: "Left leaf", part: "left_leaf" },
    { action: "Right leaf", part: "right_pull" },
    { action: "Right leaf", part: "right_leaf" },
  ],
  guidance:
    "Loading side up. Turn either clip all the way out to open its leaf. Leave the other clip fastened to keep the far half in registration. Close the leaf to reengage its clip.",
  move,
  press(s, k) {
    if (k === "Left clip") return move(s, "left_clip", s.value === 1 ? 0 : 1);
    if (k === "Right clip")
      return move(s, "right_clip", s.memory === 1 ? 0 : 1);
    if (k === "Left leaf") return move(s, "left", s.port ? 0 : 1);
    return move(s, "right", s.starboard ? 0 : 1);
  },
  pose: (s) => ({
    left_clip: s.value,
    right_clip: s.memory,
    left: s.port,
    right: s.starboard,
  }),
  readout: (s) =>
    [
      s.port ? "OPEN" : s.value ? "FREE" : "HELD",
      s.starboard ? "OPEN" : s.memory ? "FREE" : "HELD",
    ].join(" / "),
} as const satisfies Instrument;
