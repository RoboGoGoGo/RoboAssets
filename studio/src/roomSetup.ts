// The published catalog stores the complete demonstrations. Keep instance
// names stable when removing an optional robot and its supported cargo.
import setups from "../data/room-setups.json" with { type: "json" };
import type { Layout } from "./catalog.ts";

export function omitted(room: Layout) {
  const groups = setups[room.name as keyof typeof setups];
  const skip = new Set<string>();
  for (const [id, cargo] of Object.entries(groups ?? {})) {
    if (room.robot === "preset" || id === room.robot) continue;
    skip.add(id);
    for (const key of cargo) skip.add(key);
  }
  return skip;
}

export function roomParts(room: Layout) {
  const skip = omitted(room);
  const counts = new Map<string, number>();
  return room.parts.filter((key) => {
    const n = (counts.get(key) ?? 0) + 1;
    counts.set(key, n);
    return !skip.has(n === 1 ? key : key + "_" + n);
  });
}

// The fixed room GLBs are static hierarchies with a single binary chunk.
// Reindex the reachable geometry, textures and bytes so downloads contain
// exactly the same objects as the viewer and the native placement list.
type TextureRef = { index: number };
type RoomFile = {
  nodes: { name: string; children?: number[]; mesh?: number }[];
  scenes: { nodes: number[] }[];
  meshes: {
    primitives: {
      attributes: Record<string, number>;
      indices: number;
      material?: number;
    }[];
  }[];
  accessors: { bufferView: number }[];
  materials: {
    normalTexture?: TextureRef;
    pbrMetallicRoughness?: {
      baseColorTexture?: TextureRef;
      metallicRoughnessTexture?: TextureRef;
    };
  }[];
  textures?: { source: number }[];
  images?: { bufferView: number }[];
  bufferViews: { byteOffset?: number; byteLength: number }[];
  buffers: { byteLength: number }[];
};
function compact<T>(items: T[], apply: (map: (i: number) => number) => void) {
  const indices = new Map<number, number>();
  const result: T[] = [];
  apply((i) => {
    if (!indices.has(i)) {
      if (!items[i]) throw Error("Invalid room geometry reference");
      indices.set(i, result.push(items[i]) - 1);
    }
    return indices.get(i)!;
  });
  return result;
}

export function roomGeometry(glb: Uint8Array, skip: Set<string>) {
  if (!skip.size) return glb;
  const data = new DataView(glb.buffer, glb.byteOffset, glb.byteLength);
  const end = 20 + data.getUint32(12, true);
  const file: RoomFile = JSON.parse(
    new TextDecoder().decode(glb.subarray(20, end)),
  );
  file.nodes = compact(file.nodes, (map) => {
    const visit = (ids: number[]): number[] =>
      ids
        .filter((i) => !skip.has(file.nodes[i].name))
        .map((i) => {
          const node = file.nodes[i];
          if (node.children) node.children = visit(node.children);
          return map(i);
        });
    for (const scene of file.scenes) scene.nodes = visit(scene.nodes);
  });
  file.meshes = compact(file.meshes, (map) => {
    for (const n of file.nodes) if (n.mesh !== undefined) n.mesh = map(n.mesh);
  });
  const primitives = file.meshes.flatMap((m) => m.primitives);
  file.accessors = compact(file.accessors, (map) => {
    for (const p of primitives) {
      p.indices = map(p.indices);
      for (const k of Object.keys(p.attributes))
        p.attributes[k] = map(p.attributes[k]);
    }
  });
  file.materials = compact(file.materials, (map) => {
    for (const p of primitives)
      if (p.material !== undefined) p.material = map(p.material);
  });
  if (file.textures && file.images) {
    file.textures = compact(file.textures, (map) => {
      for (const m of file.materials) {
        const p = m.pbrMetallicRoughness;
        for (const texture of [
          m.normalTexture,
          p?.baseColorTexture,
          p?.metallicRoughnessTexture,
        ])
          if (texture) texture.index = map(texture.index);
      }
    });
    file.images = compact(file.images, (map) => {
      for (const tex of file.textures!) tex.source = map(tex.source);
    });
    if (!file.textures.length) {
      delete file.textures;
      delete file.images;
    }
  }
  file.bufferViews = compact(file.bufferViews, (map) => {
    for (const a of [...file.accessors, ...(file.images ?? [])])
      a.bufferView = map(a.bufferView);
  });
  let length = 0;
  const chunks = file.bufferViews.map((v) => {
    const start = end + 8 + (v.byteOffset ?? 0);
    v.byteOffset = length;
    length += (v.byteLength + 3) & ~3;
    return glb.subarray(start, start + v.byteLength);
  });
  file.buffers[0].byteLength = length;
  const json = new TextEncoder().encode(JSON.stringify(file));
  const binary = 20 + ((json.length + 3) & ~3);
  const bytes = new Uint8Array(binary + 8 + length);
  const header = new DataView(bytes.buffer);
  bytes.set(glb.subarray(0, 20));
  header.setUint32(8, bytes.length, true);
  header.setUint32(12, binary - 20, true);
  bytes.set(json, 20);
  bytes.fill(32, 20 + json.length, binary);
  header.setUint32(binary, length, true);
  header.setUint32(binary + 4, 0x004e4942, true);
  chunks.forEach((chunk, i) =>
    bytes.set(chunk, binary + 8 + file.bufferViews[i].byteOffset!),
  );
  return bytes;
}
