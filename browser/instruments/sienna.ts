import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const leaves = {
  indigo: "port",
  azure: "starboard",
  pine: "turns",
  ochre: "value",
  madder: "memory",
} as const;
function leaf(s: State, name: string, x?: number) {
  if (!Object.hasOwn(leaves, name)) return s;
  const field = leaves[name as keyof typeof leaves];
  return { ...s, [field]: x ?? (s[field] ? 0 : 1) };
}
export const sienna = {
  id: "sienna_pigment_fan",
  kind: "swatchFan",
  controls: [
    { action: "Indigo", part: "indigo_tab" },
    { action: "Azure", part: "azure_tab" },
    { action: "Pine", part: "pine_tab" },
    { action: "Ochre", part: "ochre_tab" },
    { action: "Madder", part: "madder_tab" },
    { action: "Fan all", part: "button" },
  ],
  guidance:
    "Tap a tab to swing one pigment leaf to its stop or return it. Tap the brass pivot to spread all five movable leaves. Tap again to stack them. Compare with the fixed Umber row.",
  move: leaf,
  press(s, key) {
    if (key !== "Fan all") return leaf(s, key.toLowerCase());
    const target = Object.values(leaves).every((field) => s[field] === 1)
      ? 0
      : 1;
    return {
      ...s,
      port: target,
      starboard: target,
      turns: target,
      value: target,
      memory: target,
    };
  },
  pose: (s) => ({
    indigo: s.port,
    azure: s.starboard,
    pine: s.turns,
    ochre: s.value,
    madder: s.memory,
  }),
  readout(s) {
    const count = Object.values(leaves).filter(
      (field) => s[field] === 1,
    ).length;
    return count === 5 ? "24 CHIPS" : count + " / 5 AT STOP";
  },
} as const satisfies Instrument;
