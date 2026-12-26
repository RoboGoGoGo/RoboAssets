import type { Instrument } from "./types.ts";
function leaf(side: string, action: string) {
  return ["wood", "pull", "stud", "knob"].map((k) => ({
    action,
    part: side + "_" + k,
  }));
}
export const lupin = {
  id: "lupin_shoe_tree",
  kind: "shoeTree",
  controls: [
    ...leaf("near", "Near toe"),
    ...leaf("far", "Far toe"),
    { action: "Heel", part: "handle" },
    { action: "Heel", part: "heel_wood" },
  ],
  guidance:
    "Use the two brass studs to spread the toe pieces. Pull the heel by the round grip. The readout gives total length and maximum width in mm. Activate each control again to release.",
  press(s, key) {
    if (key === "Heel") return { ...s, value: s.value ? 0 : 1 };
    return key === "Near toe"
      ? { ...s, port: s.port ? 0 : 1 }
      : { ...s, starboard: s.starboard ? 0 : 1 };
  },
  move(s, key, x) {
    if (key === "heel") return { ...s, value: x };
    if (key === "near") return { ...s, port: x };
    return key === "far" ? { ...s, starboard: x } : s;
  },
  pose: (s) => ({ heel: s.value, near: s.port, far: s.starboard }),
  readout: (s) =>
    (281 + 35 * s.value).toFixed(1) +
    " × " +
    (97.6 + 8 * (s.port + s.starboard)).toFixed(1) +
    " mm",
} as const satisfies Instrument;
