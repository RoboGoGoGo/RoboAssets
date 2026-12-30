import * as T from "three";

// Studio's room shadow map covers several metres. Resolve contact at a
// smaller scale in the article's own coordinates. Only the underside near
// the supporting plane contributes, so a long handle can clear the shelf.
type Vertex = { x: number; y: number; z: number };
const pitchLimit = 0.0015;

function project(
  pixels: Float32Array,
  width: number,
  a: Vertex,
  b: Vertex,
  c: Vertex,
) {
  if (Math.min(a.y, b.y, c.y) > 0.055) return;
  const dx = b.x - a.x,
    dz = b.z - a.z;
  const ex = c.x - a.x,
    ez = c.z - a.z;
  const det = dx * ez - ex * dz;
  if (Math.abs(det) < 1e-9) return;
  const right = Math.max(a.x, b.x, c.x),
    back = Math.max(a.z, b.z, c.z);
  for (let z = Math.ceil(Math.min(a.z, b.z, c.z)); z <= back; z++) {
    for (let x = Math.ceil(Math.min(a.x, b.x, c.x)); x <= right; x++) {
      const u = ((x - a.x) * ez - (z - a.z) * ex) / det;
      const v = (dx * (z - a.z) - dz * (x - a.x)) / det;
      if (u < 0 || v < 0 || u + v > 1) continue;
      const y = a.y * (1 - u - v) + u * b.y + v * c.y;
      const i = z * width + x;
      pixels[i] = Math.max(pixels[i], Math.exp(-Math.max(0, y) / 0.013));
    }
  }
}

function blur(values: Float32Array, stride: number) {
  const out = new Float32Array(values.length);
  for (let i = 2 * stride; i < values.length - 2 * stride; i++) {
    out[i] =
      (values[i - 2 * stride] +
        4 * values[i - stride] +
        6 * values[i] +
        4 * values[i + stride] +
        values[i + 2 * stride]) /
      16;
  }
  return out;
}

export function stockShadow(item: T.Object3D) {
  item.updateWorldMatrix(true, true);
  const inverse = item.matrixWorld.clone().invert();
  const limits = new T.Box3();
  const parts: { vertices: T.Vector3[]; index: T.BufferAttribute | null }[] =
    [];
  item.traverse((node) => {
    if (!(node instanceof T.Mesh) || node.userData.guide) return;
    const matrix = inverse.clone().multiply(node.matrixWorld);
    const position = node.geometry.getAttribute("position");
    if (!position) return;
    const vertices = [];
    for (let i = 0; i < position.count; ++i) {
      const vertex = new T.Vector3()
        .fromBufferAttribute(position, i)
        .applyMatrix4(matrix);
      limits.expandByPoint(vertex);
      vertices.push(vertex);
    }
    parts.push({ vertices, index: node.geometry.index });
  });
  if (Math.abs(limits.min.y) > 0.003) return;
  const size = limits.getSize(new T.Vector3());
  const pitch = Math.max(pitchLimit, size.x / 80, size.z / 80);
  const width = Math.ceil(size.x / pitch) + 13,
    height = Math.ceil(size.z / pitch) + 13;
  let values = new Float32Array(width * height);
  for (const { vertices, index } of parts) {
    for (const p of vertices) {
      p.x = 6 + (p.x - limits.min.x) / pitch;
      p.z = 6 + (limits.max.z - p.z) / pitch;
    }
    const at = (i: number) => vertices[index ? index.getX(i) : i];
    for (let i = 0; i < (index?.count ?? vertices.length); i += 3)
      project(values, width, at(i), at(i + 1), at(i + 2));
  }
  for (let n = 0; n < 2; n++) values = blur(blur(values, 1), width);
  const rgba = new Uint8Array(4 * values.length).fill(255);
  values.forEach((value, i) => {
    rgba[i * 4 + 3] = Math.round(138 * value);
  });
  const contact = contactPlane(rgba, width, height, pitch);
  contact.position.set(
    limits.min.x + ((width - 13) * pitch) / 2,
    0.00018,
    limits.max.z - ((height - 13) * pitch) / 2,
  );
  return contact;
}

export function contactPlane(
  rgba: Uint8Array,
  width: number,
  height: number,
  pitch: number,
) {
  const map = new T.DataTexture(rgba, width, height);
  map.magFilter = map.minFilter = T.LinearFilter;
  map.needsUpdate = true;
  const contact = new T.Mesh(
    new T.PlaneGeometry(width * pitch, height * pitch),
    new T.MeshBasicMaterial({
      color: 0x21160c,
      map,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    }),
  );
  contact.rotation.x = -Math.PI / 2;
  contact.userData.ground = true;
  contact.userData.guide = true;
  contact.raycast = () => {};
  return contact;
}
