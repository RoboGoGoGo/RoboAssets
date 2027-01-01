import * as T from "three";
import type { Joint, Part, Radial } from "./assets";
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

export function collider(part: Part, hull?: Radial) {
  // Radial parts rest on z=0. The assembly positions the mesh at the proxy
  // centre. Return down the inside of a vessel so the mouth stays open.
  if (hull?.foot) {
    const point = (radius: number, height: number) =>
      new T.Vector2(radius, height - part.center[2]);
    const hollow = hull.sections[0][2] > 0;
    return new T.LatheGeometry(
      [
        point(0, 0),
        point(hull.foot, 0),
        ...hull.sections.map(([height, radius]) => point(radius, height)),
        ...(hollow
          ? [...hull.sections]
              .reverse()
              .map(([height, , inner]) => point(inner, height))
          : []),
        point(0, (hollow ? hull.sections[0] : hull.sections.at(-1)!)[0]),
      ],
      hull.sides,
    );
  }
  const [a, b, c] = part.size;
  if (c !== undefined) return new T.BoxGeometry(a, c, b);
  if (b !== undefined) return new T.CylinderGeometry(a, a, b, 32);
  return new T.SphereGeometry(a, 32, 16);
}
