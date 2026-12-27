import type { Asset } from "./assets.ts";
import { vector } from "./geometry.ts";
import { linkTransforms } from "./pose.ts";

type Datum = [part: string, face: -1 | 0 | 1];
type Gauge = [label: string, axis: 0 | 2, lower: Datum, upper: Datum];

// The selected box faces stay parallel throughout the stroke. A zero selects
// the axis of the part, for example the center of a cutting wire.
const gauges: Record<string, Gauge> = {
  maris_potato_ricer: ["Platen to die", 2, ["die_row_6", 1], ["plate", -1]],
  silken_tofu_press: ["Press clearance", 2, ["drain_0", 1], ["plate", -1]],
  lento_cake_leveler: ["Wire height", 2, ["board", 1], ["wire", 0]],
  camellia_tea_sachet_wringer: ["Jaw gap", 0, ["screen_3", 1], ["pad", -1]],
  cirque_expanding_trivet: ["Overall width", 0, ["edge_0", -1], ["edge_1", 1]],
  pippin_bottle_capper: ["Crown to seat", 2, ["crown", 1], ["seat", -1]],
  scripta_cookbook_stand: ["Finger spacing", 0, ["tip_0", 0], ["tip_1", 0]],
};

export function equipmentMeasurement(
  asset: Asset,
  fractions: Record<string, number>,
  scale = 1,
) {
  const model = asset.model;
  if (!model || !Object.hasOwn(gauges, model.name)) return;
  const [label, axis, lower, upper] = gauges[model.name];
  const transforms = linkTransforms(asset, fractions);
  function coordinate([id, face]: Datum) {
    const part = model!.parts.find((p) => p.name === id)!;
    const point = vector(part.center);
    const shift = transforms.get(part.link);
    if (shift) point.applyMatrix4(shift);
    return (axis === 0 ? point.x : point.y) + (face * part.size[axis]) / 2;
  }
  const distance = (coordinate(upper) - coordinate(lower)) * 1000 * scale;
  return { label, mm: Math.abs(distance) < 1e-8 ? 0 : distance };
}
