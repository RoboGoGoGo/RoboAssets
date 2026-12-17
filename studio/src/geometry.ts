import * as T from "three";
import type { Joint, Part } from "./assets";
import type { Vec3 } from "./catalog";

// Geometry is already glTF Y-up. Only native points, axes and pivots
// need the same change of basis as examples/export_sets.py.
export function vector([x, y, z]: Vec3) {
  return new T.Vector3(x, z, -y);
}

export function motionMatrix(joint: Joint, fraction: number) {
  const distance =
    (joint.lower ?? 0) + joint.travel * Math.min(1, Math.max(0, fraction));
  const axis = vector(joint.axis);
  if (!joint.pivot)
    return new T.Matrix4().makeTranslation(axis.multiplyScalar(distance));
  const center = vector(joint.pivot);
  return new T.Matrix4()
    .makeTranslation(center)
    .multiply(new T.Matrix4().makeRotationAxis(axis, distance))
    .multiply(new T.Matrix4().makeTranslation(center.negate()));
}

export function collider(part: Part) {
  const [a, b, c] = part.size;
  if (c !== undefined) return new T.BoxGeometry(a, c, b);
  if (b !== undefined) return new T.CylinderGeometry(a, a, b, 32);
  return new T.SphereGeometry(a, 32, 16);
}
