import type { Matrix4 } from "three";
import { fractionAt, interactionPoints, type Asset } from "./assets.ts";
import { controls, jointFractions } from "./delta.ts";
import { motionMatrix, vector } from "./geometry.ts";

type Fractions = Record<string, number>;

export function preset(asset: Asset, name: string) {
  const rig = asset.rig!;
  const values = rig.poses[name];
  const target = rig.controller?.targets[name];
  return Object.fromEntries(
    controls(asset).map((j, i) => [
      j.name,
      fractionAt(j, target ? target[i] : values[j.name]),
    ]),
  );
}

export function matchesPose(asset: Asset, input: Fractions, target: Fractions) {
  return controls(asset).every(
    (j) => Math.abs((input[j.name] ?? fractionAt(j)) - target[j.name]) < 1e-8,
  );
}

export function sampleAt(asset: Asset, fractions: Fractions) {
  const samples = asset.rig?.samples;
  if (!samples) return;
  return Object.keys(samples).find((name) =>
    matchesPose(asset, fractions, preset(asset, name)),
  );
}

// Both the renderer and inspector follow the same displacements. A child
// pivot and axis are expressed in the neutral asset frame.
export function linkTransforms(asset: Asset, input: Fractions) {
  const transforms = new Map<string, Matrix4>();
  const fractions = jointFractions(asset, input);
  for (const j of asset.joints) {
    const local = motionMatrix(j, fractions[j.name] ?? fractionAt(j));
    const parent = j.parent && transforms.get(j.parent);
    if (parent) local.premultiply(parent);
    transforms.set(j.name, local);
  }
  return transforms;
}

export function posedPoints(asset: Asset, input: Fractions) {
  const points = interactionPoints(asset.model!);
  if (!points.length || !asset.joints.length) return points;
  const transforms = linkTransforms(asset, input);
  for (const point of points) {
    const motion = transforms.get(point.link);
    if (!motion) continue;
    const p = vector(point.position).applyMatrix4(motion);
    point.position = [p.x, -p.z, p.y];
  }
  return points;
}
