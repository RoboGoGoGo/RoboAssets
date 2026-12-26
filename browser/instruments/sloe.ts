import type { Instrument } from "./types.ts";
import type { State } from "../devices.ts";
const samples = ["EMPTY", "WATER", "PEAR", "GRAPE", "JAM"];
const brix = ["", "0.0", "12.3", "19.1", "62.8"];
function move(s: State, key: string, x: number) {
  return key === "shade" ? { ...s, port: x, text: "" } : s;
}
export const sloe = {
  id: "sloe_fruit_refractometer",
  kind: "refractometer",
  controls: [
    { action: "Shade", part: "thumb" },
    { action: "Shade", part: "shutter" },
    { action: "Shade", part: "plate" },
    { action: "Sample", part: "prism" },
    { action: "Zero", part: "tare_key", key: "tare" },
    { action: "Read", part: "start_key", key: "start" },
  ],
  guidance:
    "Open the shade and tap the prism for water. Close and zero. Reopen and cycle Sample through pear, grape, jam or empty. Close and read simulated soluble solids in degrees Brix. Reset clears calibration.",
  move,
  press(s, k) {
    if (k === "Shade") return move(s, "shade", s.port ? 0 : 1);
    if (k === "Sample")
      return s.port === 1
        ? { ...s, channel: (s.channel + 1) % samples.length, text: "" }
        : { ...s, message: "Raise the shade fully" };
    if (s.port) return { ...s, message: "Close the shade first" };
    if (k === "Zero")
      return s.channel === 1
        ? { ...s, connected: true, text: "0.0" }
        : { ...s, text: "H2O?" };
    if (!s.channel) return { ...s, text: "EMPTY" };
    return { ...s, text: s.connected ? brix[s.channel] : "ZERO?" };
  },
  pose: (s) => ({ shade: s.port }),
  readout: (s) => s.text || samples[s.channel],
} as const satisfies Instrument;
