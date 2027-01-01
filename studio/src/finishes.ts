import * as T from "three";

export type Pattern = "oak" | "oak_cross" | "stone" | "brushed";
type Tile = Exclude<Pattern, "oak_cross"> | "satin";
const size = 256;
const pixels = new Map<Tile, Uint8Array>();

// Periodic value noise. The lattice wraps before interpolation so the mip chain
// can repeat in both directions without a seam.
export function noise(u: number, v: number, w: number, h: number) {
  const x = u * w,
    y = v * h;
  const i = Math.floor(x),
    j = Math.floor(y);
  const a = x - i,
    b = y - j;
  function sample(s: number, t: number) {
    let n = Math.imul((s & (w - 1)) + 257 * (t & (h - 1)) + 1, 0x45d9f3b);
    n = Math.imul(n ^ (n >>> 16), 0x45d9f3b);
    return (n >>> 0) / 4294967296 - 0.5;
  }
  return (
    (1 - b) * ((1 - a) * sample(i, j) + a * sample(i + 1, j)) +
    b * ((1 - a) * sample(i, j + 1) + a * sample(i + 1, j + 1))
  );
}

function intensity(tile: Tile, u: number, v: number) {
  // Fine tool marks vary the width of reflected highlights across the grain.
  // A lower-frequency pass breaks up the long strokes at grazing angles.
  if (tile === "satin")
    return 0.86 + 0.11 * noise(u, v, 16, 16) + 0.15 * noise(u, v, 256, 256);
  if (tile === "brushed")
    return 0.8 + 0.29 * noise(u, v, 4, 256) + 0.12 * noise(u, v, 16, 64);
  if (tile === "stone")
    return (
      0.83 +
      0.15 * noise(u, v, 8, 8) +
      0.1 * noise(u, v, 32, 32) +
      0.17 * noise(u, v, 256, 256)
    );
  const bend = v + 0.075 * noise(u, v, 4, 4) + 0.012 * noise(u, v, 8, 16);
  const growth =
    0.5 + 0.5 * Math.sin(2 * Math.PI * 24 * bend + 3 * noise(u, bend, 4, 16));
  return (
    0.82 +
    0.25 * noise(u, bend, 4, 32) +
    0.22 * noise(u, bend, 16, 256) -
    0.15 * growth ** 4
  );
}

// Only the immutable bytes outlive a model. Each root owns and releases its
// WebGL textures, even when several models are compared in the same renderer.
function texture(tile: Tile) {
  let data = pixels.get(tile);
  if (!data) {
    data = new Uint8Array(size * size * 4);
    for (let i = 0; i < size * size; i++) {
      const value = intensity(
        tile,
        (i % size) / size,
        Math.floor(i / size) / size,
      );
      data.fill(Math.min(255, Math.round(255 * value)), 4 * i, 4 * i + 3);
      // glTF packs roughness in green and metallic in blue. Leave metallic
      // at unity so the material retains the authored metallic factor.
      if (tile === "satin" || tile === "brushed") data[4 * i + 2] = 255;
      data[4 * i + 3] = 255;
    }
    pixels.set(tile, data);
  }
  const map = new T.DataTexture(data, size, size);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.magFilter = T.LinearFilter;
  map.minFilter = T.LinearMipmapLinearFilter;
  map.generateMipmaps = true;
  map.needsUpdate = true;
  return map;
}

// Local vertices are still Z-up metres. Project obliquely across the end
// faces too, keeping the welded edges and the original triangle count.
function coordinates(
  geometry: T.BufferGeometry,
  pattern: Pattern | "satin",
  name: string,
) {
  const p = geometry.getAttribute("position");
  if (!geometry.boundingBox) geometry.computeBoundingBox();
  const [x, y, z] = geometry.boundingBox!.getSize(new T.Vector3()).toArray();
  const along =
    pattern === "oak_cross" ? 0 : z > Math.max(x, y) ? 2 : y > x ? 1 : 0;
  const across = (along + 1) % 3,
    depth = (along + 2) % 3;
  const [length, width] =
    pattern === "satin"
      ? [0.16, 0.16]
      : pattern === "brushed"
        ? [0.21, 0.085]
        : pattern === "stone"
          ? [0.38, 0.38]
          : [0.86, 0.32];
  // Offset repeated boards and tiles deterministically by placement and part.
  let seed = 0;
  for (const ch of name) seed = Math.imul(seed, 31) + ch.charCodeAt(0);
  seed = Math.imul(seed, 0x9e3779b1);
  const uv = new Float32Array(2 * p.count);
  for (let i = 0; i < p.count; i++) {
    const d = p.getComponent(i, depth);
    uv[2 * i] =
      (p.getComponent(i, along) + 0.35 * d) / length + (seed & 255) / 256;
    uv[2 * i + 1] =
      (p.getComponent(i, across) + 0.82 * d) / width + (seed >>> 24) / 256;
  }
  geometry.setAttribute("uv", new T.BufferAttribute(uv, 2));
}

export function applyFinishes(
  root: T.Object3D,
  patterns: Record<string, Pattern>,
) {
  const maps = new Map<Tile, T.DataTexture>();
  const metals: { material: T.MeshStandardMaterial; roughness: number }[] = [];
  const variants = new Map<string, T.MeshStandardMaterial>();
  root.traverse((node) => {
    if (!(node instanceof T.Mesh)) return;
    const name = node.userData.name ?? node.name;

    const source = node.material;
    if (
      !(source instanceof T.MeshStandardMaterial) ||
      source.map ||
      source.normalMap ||
      source.roughnessMap ||
      source.metalnessMap ||
      source.transparent ||
      node.geometry.hasAttribute("uv")
    )
      return;
    // Preserve authored textures, UVs and glossy finishes. Subtle, metric
    // variation keeps otherwise uniform satin surfaces from reflecting as
    // a single perfect sheet. Keep the original base colour and mean roughness.
    const pattern = Object.hasOwn(patterns, name)
      ? patterns[name]
      : source.roughness >= 0.24 && source.roughness <= 0.7
        ? "satin"
        : undefined;
    if (!pattern) return;
    const tile = pattern === "oak_cross" ? "oak" : pattern;
    if (!maps.has(tile)) maps.set(tile, texture(tile));
    // GLB can share a single PBR material across plain and patterned parts.
    const key = source.uuid + tile;
    let material = variants.get(key);
    if (!material) {
      material = source.clone();
      if (tile === "satin") {
        material.metalnessMap = material.roughnessMap = maps.get(tile)!;
        material.roughness /= 0.86;
      } else if (tile === "brushed") {
        material.metalnessMap = material.roughnessMap = maps.get(tile)!;
        metals.push({ material, roughness: source.roughness });
        material.roughness /= 0.8;
      } else {
        material.map = maps.get(tile)!;
        // The map modulates the linear base color around its authored mean.
        material.color.multiplyScalar(1 / (tile === "oak" ? 0.78 : 0.83));
      }
      variants.set(key, material);
    }
    node.material = material;
    coordinates(node.geometry, pattern, name);
  });

  // Only sample the brushed finish on still frames. Preserve original PBR
  // roughness during motion, including extended drive and automatic rotation.
  if (!metals.length) return;
  let detailed = true;
  return (enabled: boolean) => {
    if (enabled === detailed) return;
    detailed = enabled;
    for (const { material, roughness } of metals) {
      material.metalnessMap = material.roughnessMap = enabled
        ? maps.get("brushed")!
        : null;
      material.roughness = enabled ? roughness / 0.8 : roughness;
      material.needsUpdate = true;
    }
  };
}
