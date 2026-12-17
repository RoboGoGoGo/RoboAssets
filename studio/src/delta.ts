import type { Vec3 } from "./catalog";
import { fractionAt, type Asset, type Control, type Rig } from "./assets.ts";

type Delta = NonNullable<Rig["controller"]>;

// A delta platform has three independent coordinates. Its 17 URDF joint
// positions are dependent variables, including both hinges of each rod.
export function deltaPositions(c: Delta, xyz: Vec3) {
  if (!c.limits.every(([lo, hi], i) => lo <= xyz[i] && xyz[i] <= hi))
    throw Error("Delta displacement outside the supported workspace");
  const [x, y, z] = xyz;
  const values: Record<string, number> = {};
  c.azimuths.forEach((a, index) => {
    const i = index + 1;
    const along = x * Math.cos(a) + y * Math.sin(a) - c.offset;
    const side = -x * Math.sin(a) + y * Math.cos(a);
    const down = c.drop - z;
    const reach = Math.hypot(along, down);
    const ratio =
      (reach ** 2 + side ** 2 + c.upper ** 2 - c.lower ** 2) /
      (2 * c.upper * reach);
    const theta = Math.atan2(down, along) - Math.acos(ratio);
    const phi = Math.atan2(
      down - c.upper * Math.sin(theta),
      along - c.upper * Math.cos(theta),
    );
    const beta = Math.asin(side / c.lower);
    values[`drive_${i}`] = theta - c.theta;
    for (const suffix of ["a", "b"]) {
      values[`elbow_${i}${suffix}`] = phi - c.phi - (theta - c.theta);
      values[`swing_${i}${suffix}`] = beta;
    }
    if (i === 1) {
      values.level_roll = -beta;
      values.level_pitch = c.phi - phi;
    }
  });
  return values;
}

const axes = ["tool_x", "tool_y", "tool_z"];
export function controls(asset: Asset): Control[] {
  const c = asset.rig?.controller;
  if (!c) return asset.joints;
  return c.limits.map(([lo, hi], i) => ({
    name: axes[i],
    lower: lo,
    travel: hi - lo,
    pivot: null,
  }));
}

export function jointFractions(asset: Asset, input: Record<string, number>) {
  const c = asset.rig?.controller;
  if (!c) return input;
  const target = c.limits.map(([lo, hi], i) => {
    const value = input[axes[i]];
    return value === undefined
      ? 0
      : Math.min(hi, Math.max(lo, lo + (hi - lo) * value));
  }) as Vec3;
  const q = deltaPositions(c, target);
  return Object.fromEntries(
    asset.joints.map((j) => [j.name, fractionAt(j, q[j.name])]),
  );
}
