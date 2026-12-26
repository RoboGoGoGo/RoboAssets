import type { State } from "../devices.ts";
import type { Instrument } from "./types.ts";

// A release admits one passage, including after the operator stops midway.
function rotate(s: State, fraction: number): State {
  if (!s.hold) return { ...s, message: "Press Admit first" };
  const end = ((s.channel % 4) + 1) / 4;
  if (fraction >= end)
    return {
      ...s,
      turns: end,
      hold: false,
      running: false,
      channel: s.channel + 1,
      message: "",
    };
  return { ...s, turns: Math.max(s.turns, fraction), message: "" };
}
export const plover = {
  id: "plover_turnstile",
  kind: "turnstile",
  emitter: "pass_lamp",
  controls: [
    { action: "Admit", part: "admit_cap", key: "admit" },
    { action: "Cancel", part: "cancel_cap", key: "cancel" },
    { action: "Push through", part: "sleeve_2_0" },
    { action: "Push through", part: "sleeve_2_1" },
    { action: "Push through", part: "sleeve_2_2" },
    { action: "Push through", part: "sleeve_2_3" },
  ],
  guidance:
    "Admit unlocks one quarter turn. Push through using a yellow grip or drag Rotor forward. Cancel locks the rotor in place. Admit again to continue.",
  press(s, action) {
    if (action === "Admit")
      return { ...s, hold: true, turns: s.turns === 1 ? 0 : s.turns };
    if (action === "Cancel") return { ...s, hold: false, running: false };
    return s.hold
      ? { ...s, running: true }
      : { ...s, message: "Press Admit first" };
  },
  move(s, key, value) {
    return key === "rotor" ? rotate({ ...s, running: false }, value) : s;
  },
  advance(s, dt) {
    return rotate(s, s.turns + dt / 8);
  },
  illuminated: (s) => s.hold,
  pose: (s) => ({ rotor: s.turns }),
  readout: (s) => (s.hold ? "PASS" : String(s.channel % 1000).padStart(3, "0")),
} as const satisfies Instrument;
