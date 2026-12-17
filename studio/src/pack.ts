import { strToU8, zipSync } from "fflate";
import { loadAsset, request } from "./assets.ts";
import type { Catalog, Item } from "./catalog";

// Store each model once even when a room contains multiple instances or
// overlaps another saved layout. Keep the original published byte streams.
export async function collect(
  catalog: Catalog,
  items: Item[],
  signal: AbortSignal,
  progress: (n: number, total: number) => void,
) {
  const ids = new Set(
    items.flatMap((i) =>
      i.kind === "model" ? [i.name] : [i.name, ...i.parts],
    ),
  );
  if (!ids.size) throw new Error("No assets selected");
  const files: Record<string, Uint8Array> = {};
  const queue = Array.from(ids);
  const license = await request("/catalog/LICENSE-CONTENT.txt", signal);
  files["LICENSE-CONTENT.txt"] = new Uint8Array(await license.arrayBuffer());
  files["index.json"] = strToU8(
    JSON.stringify(
      {
        version: catalog.version,
        attribution: "RoboGoGoGo RoboAssets contributors",
        license: "https://creativecommons.org/licenses/by/4.0/",
        source: "https://github.com/RoboGoGoGo/RoboAssets",
        units:
          "Metres and radians. GLB uses Y up. Layout JSON and native GGG use Z up.",
        selection: items.map((i) => i.name),
        objects: queue.filter((id) => catalog.byName.get(id)?.kind === "model"),
      },
      null,
      2,
    ),
  );
  let count = 0;
  progress(0, ids.size);
  async function worker() {
    while (queue.length) {
      signal.throwIfAborted();
      const id = queue.shift()!;
      const item = catalog.byName.get(id)!;
      const { glb, native } = await loadAsset(catalog, item, signal);
      const folder = item.kind === "model" ? "objects/" : "layouts/";
      files[folder + id + ".glb"] = glb;
      files[folder + id + (item.kind === "model" ? ".ggg" : ".json")] = native;
      progress(++count, ids.size);
    }
  }
  await Promise.all(Array.from({ length: Math.min(6, queue.length) }, worker));
  signal.throwIfAborted();
  return zipSync(files, { level: 2 });
}
