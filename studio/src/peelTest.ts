import * as T from "three";
import { TessellateModifier } from "three/addons/modifiers/TessellateModifier.js";
import { mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";
import trials from "../data/peel-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import { noise } from "./finishes.ts";
import { motionMatrix, vector } from "./geometry.ts";
import type { Vec3 } from "./catalog";

export type PeelTest = (typeof trials)[keyof typeof trials];

export function peelTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(trials, name) || model?.name !== name || !model.compound)
    return;
  const test = trials[name as keyof typeof trials];
  const edge = model.sites?.find((s) => s.name === "edge");
  if (
    edge &&
    test.swivel.members.includes(edge.part) &&
    test.swivel.members.every((k) =>
      model.parts.some((p) => p.visible && p.name === k),
    )
  )
    return test;
}

// Each recorded pose uses the centre of the curved support as the origin
// for the draw. The swivel axis is local to the handle.
export function peelMotion(t: PeelTest, frame: number) {
  const [draw, , turn, , level] = t.samples[frame];
  const angle = t.angle - (draw * 0.001) / t.radius;
  const c = vector(t.center as Vec3),
    r = t.radius + t.offset;
  c.x += r * Math.sin(angle);
  c.y += r * Math.cos(angle);
  const handle = new T.Matrix4()
    .makeTranslation(c)
    .multiply(new T.Matrix4().makeRotationZ(-angle - level - t.roll))
    .multiply(new T.Matrix4().makeRotationY(t.yaw))
    .multiply(
      new T.Matrix4().makeTranslation(vector(t.pivot as Vec3).negate()),
    );
  const blade = handle
    .clone()
    .multiply(motionMatrix(t.swivel as Joint, turn / t.swivel.travel));
  return (name: string) => (t.swivel.members.includes(name) ? blade : handle);
}

// The saved strip angles are changes from the resting curvature. Continue
// exactly one link length along each measured tangent. Average the normals
// at shared edges to keep the strip closed.
export function skinProfile(t: PeelTest, frame: number) {
  const changes = [0, ...t.samples[frame].slice(5)];
  const a = t.start + t.step / 2;
  const r = t.radius + t.height / 2 + 0.00001;
  let x = t.center[0] + r * Math.sin(a) - 0.5 * t.pitch * Math.cos(a);
  let y = t.center[2] + r * Math.cos(a) + 0.5 * t.pitch * Math.sin(a);
  let last = a;
  const points = [];
  for (const [i, delta] of changes.entries()) {
    const angle = a + i * t.step + delta;
    points.push({ x, y, angle: (last + angle) * 0.5 });
    x += t.pitch * Math.cos(angle);
    y -= t.pitch * Math.sin(angle);
    last = angle;
  }
  points.push({ x, y, angle: last });
  return points;
}

// Shape only the top of this test copy of the produce to the solver's
// support. The separate skin keeps the UVs of its original patch.
function shapeTrack(test: PeelTest, skin: T.Mesh) {
  if (test.produce !== "potato") {
    // The longer models have some axial edges over 13 mm. Shorten them on
    // this replay copy so the curved guide stays under the entire strip.
    const source = skin.geometry;
    const fine = new TessellateModifier(0.005, 6).modify(source);
    skin.geometry = mergeVertices(fine, 1e-7);
    fine.dispose();
    source.dispose();
  }
  const g = skin.geometry;
  const v = g.getAttribute("position");
  // The GLB stores centered Z-up vertices under a rotated and translated node.
  skin.updateWorldMatrix(true, false);
  const point = new T.Vector3();
  const inverse = skin.matrixWorld.clone().invert();
  // Long vegetables slope gently beyond the draw. Continue the guide
  // past the exposed end so the rear lip clears the untouched skin.
  const cucumber = test.produce === "cucumber",
    carrot = test.produce === "carrot";
  const [startX, endX, startZ, endZ] = cucumber
    ? [0.029, 0.044, 0.007, 0.014]
    : carrot
      ? [0.03, 0.041, 0.007, 0.013]
      : [0.024, 0.034, 0.008, 0.016];
  for (let i = 0; i < v.count; i++) {
    point.fromBufferAttribute(v, i).applyMatrix4(skin.matrixWorld);
    const { y, z } = point;
    const x = point.x - test.center[0];
    if (
      y < (cucumber ? 0.028 : carrot ? 0.019 : 0.04) ||
      Math.abs(x) > endX ||
      Math.abs(z) > endZ
    )
      continue;
    const surface =
      test.center[2] + Math.sqrt(test.radius ** 2 - x ** 2) - 0.000035;
    const blend =
      (1 - T.MathUtils.smoothstep(Math.abs(x), startX, endX)) *
      (1 - T.MathUtils.smoothstep(Math.abs(z), startZ, endZ));
    point.y = T.MathUtils.lerp(y, surface, blend);
    point.applyMatrix4(inverse);
    v.setXYZ(i, point.x, point.y, point.z);
  }
  v.needsUpdate = true;
  g.computeVertexNormals();
  g.computeBoundingSphere();
  skin.updateWorldMatrix(true, false);
  const ray = new T.Raycaster();
  ray.ray.direction.set(0, -1, 0);
  return (x: number, z: number) => {
    ray.ray.origin.set(x, 0.09, z);
    const uv = ray.intersectObject(skin, false)[0]?.uv;
    if (!uv) throw Error("Missing produce skin coordinates");
    return uv.toArray();
  };
}

function cutSurface(kind: string) {
  const cucumber = kind === "cucumber";
  // Close-up scale on an 11 × 40 mm strip. Small pores and shallow knife marks.
  const w = 256,
    h = 72;
  const pixels = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const u = x / w,
        v = y / h;
      const grain =
        6 * noise(u, v, w, h) +
        7 * noise(u, v, 100, 28) +
        9 * noise(u, v, 20, 6);
      const streaks = 6 * noise(u, v, 3, 50);
      const pore = 17 * T.MathUtils.smoothstep(noise(u, v, 122, 32), 0.3, 0.47);
      const d = grain + streaks - pore;
      pixels.set(
        cucumber
          ? [181 + d + 24 * v, 216 + d, 146 + d, 255]
          : kind === "sweet_potato"
            ? [Math.min(255, 238 + d), 138 + d + 17 * v, 54 + d, 255]
            : kind === "carrot"
              ? [Math.min(255, 239 + d), 121 + d + 14 * v, 42 + d, 255]
              : [Math.min(255, 241 + d), 220 + d, 161 + d, 255],
        4 * (y * w + x),
      );
    }
  const map = new T.DataTexture(pixels, w, h);
  map.colorSpace = T.SRGBColorSpace;
  map.generateMipmaps = true;
  map.magFilter = T.LinearFilter;
  map.minFilter = T.LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return new T.MeshStandardMaterial({
    map,
    bumpMap: map,
    bumpScale: 0.000045,
    roughness: cucumber ? 0.38 : 0.62,
  });
}

export function makePeel(test: PeelTest, food: T.Object3D) {
  const skin = food.getObjectByName("skin");
  if (!(skin instanceof T.Mesh) || Array.isArray(skin.material))
    throw Error("Missing produce surface");
  const sample = shapeTrack(test, skin);
  const root = new T.Group();
  root.visible = false;
  root.add(food);
  const flesh = cutSurface(test.produce);
  const count = test.samples[0].length - 4;
  const base: number[] = [],
    inside = [],
    indices = [],
    uv = [];
  // Keep the track fixed as the strip bends away. Lift it slightly above
  // the surrounding skin to avoid coplanar fragments at oblique angles.
  for (let i = 0; i <= count; i++) {
    const a = test.start + test.step * i;
    const x = test.center[0] + test.radius * Math.sin(a),
      y = test.center[2] + test.radius * Math.cos(a);
    // Follow a scored strip inside the conservative box contacts. The cut
    // face and moving skin share the same outline and small corner radii.
    const t = i / count;
    const end = Math.min(i, count - i) * test.pitch,
      r = 0.0034;
    const corner = r - Math.sqrt(r * r - Math.max(0, r - end) ** 2);
    for (const side of [1, -1]) {
      const z =
        side *
        (test.width / 2 -
          corner -
          0.00045 * (0.5 + noise(t, 0.5 + 0.2 * side, 11, 8)));
      inside.push(t, 0.5 + z / test.width);
      base.push(x, y, z);
      uv.push(...sample(x, z));
    }
    const j = 2 * i;
    if (i < count) indices.push(j, j + 2, j + 1, j + 1, j + 2, j + 3);
  }
  const track = new T.BufferGeometry();
  track.setAttribute("position", new T.Float32BufferAttribute(base, 3));
  track.setAttribute("uv", new T.Float32BufferAttribute(inside, 2));
  track.setIndex(indices);
  track.computeVertexNormals();
  const cut = new T.Mesh(track, flesh);
  cut.receiveShadow = true;
  const peel = new T.BufferGeometry();
  const stride = 2 * (count + 1);
  // Four distinct bands so the sidewalls have a sharp edge.
  const vertices = new T.BufferAttribute(
    new Float32Array(3 * (stride * 4 + 8)),
    3,
  );
  peel.setAttribute("position", vertices);
  const tex = new Float32Array(vertices.count * 2);
  tex.set(uv);
  for (let side = 1; side < 4; side++) tex.set(inside, side * stride * 2);
  peel.setAttribute("uv", new T.BufferAttribute(tex, 2));
  const faces = [...indices];
  for (let side = 1; side < 4; side++)
    faces.push(...indices.map((i) => i + stride * side));
  for (const first of [true, false]) {
    const j = stride * 4 + (first ? 0 : 4);
    const cap = [j, j + 1, j + 2, j, j + 2, j + 3];
    faces.push(...(first ? cap : cap.reverse()));
  }
  peel.setIndex(faces);
  peel.addGroup(0, indices.length, 0);
  peel.addGroup(indices.length, faces.length - indices.length, 1);
  const strip = new T.Mesh(peel, [skin.material, flesh]);
  strip.name = "precut_skin";
  cut.name = "exposed_flesh";
  strip.castShadow =
    strip.receiveShadow =
    skin.castShadow =
    skin.receiveShadow =
      true;
  root.add(cut, strip);

  function apply(frame?: number) {
    root.visible = frame !== undefined;
    if (frame === undefined) return;
    const path = skinProfile(test, frame);
    for (const [i, { x, y, angle }] of path.entries()) {
      const a = test.height * 0.5 * Math.sin(angle),
        b = test.height * 0.5 * Math.cos(angle);
      for (const side of [0, 1, 2, 3]) {
        const px = x + (side < 2 ? a : -a),
          py = y + (side < 2 ? b : -b);
        const z = base[6 * i + (side === 0 || side === 3 ? 2 : 5)];
        vertices.setXYZ(stride * side + 2 * i, px, py, z);
        vertices.setXYZ(stride * ((side + 3) % 4) + 2 * i + 1, px, py, z);
        if (i === 0 || i === count)
          vertices.setXYZ(stride * 4 + (i === 0 ? 0 : 4) + side, px, py, z);
      }
    }
    vertices.needsUpdate = true;
    peel.computeVertexNormals();
    peel.computeBoundingSphere();
    return peelMotion(test, frame);
  }
  return { root, apply };
}
