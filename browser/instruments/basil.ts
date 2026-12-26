import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
function lift(s: State, x: number) {
  return x === 1
    ? { ...s, value: x }
    : { ...s, value: x, turns: 0, text: "", running: false, elapsed: 0 };
}
export const basil = {
  id: "basil_rotary_phone",
  kind: "pulseDial",
  controls: [
    ...["grip", "stripe", "moulding", "bell_0", "bell_1"].map((part) => ({
      action: "Lift or hang up",
      part,
    })),
    ...Array.from({ length: 10 }, (_, i) =>
      ["eye_", "digit_"].map((p) => ({
        action: "Dial " + ((i + 1) % 10),
        part: p + i,
      })),
    ).flat(),
    { action: "Release wheel", part: "rim" },
  ],
  guidance:
    "Lift the receiver. Pick a number to wind to the stop and return. Or drag the dial one tenth per pulse and release the wheel. Ten pulses enter zero. Hang up to cancel and clear.",
  press(s, key) {
    if (key === "Lift or hang up") return lift(s, s.value === 1 ? 0 : 1);
    if (s.value !== 1) return { ...s, message: "Lift the receiver fully" };
    if (s.running) return { ...s, message: "Wait for the return" };
    const pulses =
      key === "Release wheel"
        ? Math.round(s.turns * 10)
        : Number(key.slice(-1)) || 10;
    if (!pulses) return { ...s, turns: 0 };
    return {
      ...s,
      channel: pulses,
      elapsed: key === "Release wheel" ? pulses * 0.06 : 0,
      turns: key === "Release wheel" ? pulses / 10 : 0,
      running: true,
    };
  },
  move(s, key, x) {
    if (key === "receiver") return lift(s, x);
    return key === "dial" && s.value === 1 && !s.running
      ? { ...s, turns: x }
      : s;
  },
  advance(s, dt) {
    const t = s.elapsed + dt;
    const n = s.channel;
    if (t >= n * 0.16)
      return {
        ...s,
        turns: 0,
        text: s.text + String(n % 10),
        running: false,
        elapsed: 0,
        message: "",
      };
    return {
      ...s,
      turns: t < n * 0.06 ? t / 0.6 : Math.max(0, n * 0.16 - t),
      elapsed: t,
    };
  },
  pose: (s) => ({ receiver: s.value, dial: s.turns }),
  readout: (s) =>
    s.value !== 1
      ? "ON HOOK"
      : s.running
        ? "DIALING"
        : s.turns
          ? "PULSES " + Math.round(s.turns * 10)
          : s.text || "READY",
} as const satisfies Instrument;
