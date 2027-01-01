import * as T from "three";
import type { Joint, Part, Radial } from "./assets";
import type { Vec3 } from "./catalog";
import type { Loft } from "./produce.ts";

// Geometry is already glTF Y-up. Only native points, axes and pivots
// need the same change of basis as examples/export_sets.py.
export function vector([x, y, z]: Vec3) {
  return new T.Vector3(x, z, -y);
}

// Rigid tool recordings use the solver's Z-up world frame. Apply the same
// change of basis to both sides of the rotation and to the moving origin.
export function toolMount(
  t: { rotation: number[][]; translation: number[] },
  offset: Vec3 = [0, 0, 0],
) {
  const axis = (i: number) => vector(t.rotation.map((row) => row[i]) as Vec3);
  return new T.Matrix4()
    .makeBasis(axis(0), axis(2), axis(1).negate())
    .setPosition(vector(t.translation as Vec3).add(vector(offset)));
}

export function motionMatrix(joint: Joint, fraction: number) {
  const distance =
    (joint.lower ?? 0) + joint.travel * Math.min(1, Math.max(0, fraction));
  return jointMatrix(joint, distance);
}

// A solver trace can include small, measured deflections at a compliant stop.
export function jointMatrix(joint: Joint, distance: number) {
  const axis = vector(joint.axis);
  if (!joint.pivot)
    return new T.Matrix4().makeTranslation(axis.multiplyScalar(distance));
  const center = vector(joint.pivot);
  return new T.Matrix4()
    .makeTranslation(center)
    .multiply(new T.Matrix4().makeRotationAxis(axis, distance))
    .multiply(new T.Matrix4().makeTranslation(center.negate()));
}

// The exported rings describe the exterior of the same convex pieces used
// by the native solver. Adjacent pieces share their end faces.
export type Stamp =
  { strips_mm: number[][][] } | { vertices_mm: number[]; faces: number[] };
function loftGeometry(part: Part, loft: Loft | Stamp) {
  if ("vertices_mm" in loft) {
    // The hollow pressing, pierced eye and stem use separate convex hulls.
    const xyz = loft.vertices_mm;
    const positions = new Float32Array(xyz.length);
    for (let i = 0; i < xyz.length; i += 3) {
      positions[i] = xyz[i] / 1000 - part.center[0];
      positions[i + 1] = xyz[i + 2] / 1000 - part.center[2];
      positions[i + 2] = part.center[1] - xyz[i + 1] / 1000;
    }
    const result = new T.BufferGeometry();
    result.setAttribute("position", new T.BufferAttribute(positions, 3));
    result.setIndex(loft.faces);
    result.computeVertexNormals();
    return result;
  }
  const sides = "strips_mm" in loft ? 4 : loft.sides;
  const vertices: number[] = [];
  const faces: number[] = [];
  function sweep(
    rows: number[][],
    sample: (ring: number[], cos: number, sin: number, index: number) => Vec3,
  ) {
    const start = vertices.length / 3;
    for (const [i, ring] of rows.entries()) {
      for (let j = 0; j < sides; j++) {
        const angle = (2 * Math.PI * j) / sides;
        const [x, y, z] = sample(ring, Math.cos(angle), Math.sin(angle), j);
        vertices.push(
          x / 1000 - part.center[0],
          z / 1000 - part.center[2],
          part.center[1] - y / 1000,
        );
        if (i > 0) {
          const a = start + (i - 1) * sides + j;
          const b = start + (i - 1) * sides + ((j + 1) % sides);
          faces.push(a, b, a + sides, b, b + sides, a + sides);
        }
      }
    }
    const last = start + (rows.length - 1) * sides;
    for (let j = 1; j < sides - 1; j++)
      faces.push(start, start + j + 1, start + j, last, last + j, last + j + 1);
  }
  if ("strips_mm" in loft) {
    // Follow each neck, blade and tine separately. The top and bottom
    // need different heights at each station along the curved handle.
    for (const strip of loft.strips_mm)
      sweep(strip, ([left, y, low, right, high], _cos, _sin, i) => [
        i < 2 ? left : right,
        y,
        i === 1 || i === 2 ? high : low,
      ]);
  } else {
    const { axis, rings_mm: rings } = loft;
    sweep(rings, ([x, z, side, grip], cos, sin) => {
      // Lateral branches grow out of a flat seat on the main body.
      const across = loft.branches_mm
        ? T.MathUtils.clamp(sin / Math.cos((2 * Math.PI) / sides), -1, 1)
        : sin;
      const down =
        loft.branches_mm && cos > 0
          ? Math.min(1, cos / Math.cos((2 * Math.PI) / sides))
          : cos;
      return [
        x + (axis === "z" ? side * cos : 0),
        grip * across,
        z + (axis === "x" ? side * down : 0),
      ];
    });
    for (const branch of loft.branches_mm ?? []) {
      sweep(branch, ([x, y, z, rx, rz], cos, sin) => [
        x + rx * cos,
        y,
        z + rz * sin,
      ]);
    }
  }
  const mesh = new T.BufferGeometry();
  mesh.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
  mesh.setIndex(faces);
  mesh.computeVertexNormals();
  return mesh;
}

export function collider(part: Part, hull?: Radial, loft?: Loft | Stamp) {
  if (loft) return loftGeometry(part, loft);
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
