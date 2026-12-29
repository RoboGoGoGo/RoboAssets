import { roomParts } from "./roomSetup.ts";
import { strToU8, zipSync, unzlibSync } from "fflate";
import { loadAsset, request, type Instance } from "./assets.ts";
import type { Catalog, Item } from "./catalog";

const encode = (value: unknown) => strToU8(JSON.stringify(value, null, 2));

// Store each geometry once, including repeated instances across several rooms.
// A layout's native export uses the compound contacts on which it was tested.
export async function collect(
  catalog: Catalog,
  items: Item[],
  signal: AbortSignal,
  progress: (n: number, total: number) => void,
) {
  const selection = new Map(items.map((item) => [item.name, item]));
  const parts = new Map<string, string[]>();
  for (const item of items)
    if (item.kind !== "model") parts.set(item.name, roomParts(item));
  const placed = new Set([...parts.values()].flat());
  const ids = new Set([...selection.keys(), ...placed]);
  if (!ids.size) throw new Error("No assets selected");
  const files: Record<string, Uint8Array> = {};
  const sets: Record<string, Instance[]> = {};
  const queue = Array.from(ids);
  const objects = queue.filter(
    (id) => catalog.byName.get(id)?.kind === "model",
  );
  const license = await request("/catalog/LICENSE-CONTENT.txt", signal);
  files["LICENSE-CONTENT.txt"] = new Uint8Array(await license.arrayBuffer());
  let count = 0;
  progress(0, ids.size);
  async function worker() {
    while (queue.length) {
      signal.throwIfAborted();
      const id = queue.shift()!;
      const item = selection.get(id) ?? catalog.byName.get(id)!;
      const asset = await loadAsset(catalog, item, signal);
      if (item.kind === "model") {
        files[`objects/${id}.glb`] = asset.glb;
        files[`objects/${id}.ggg`] =
          placed.has(id) && asset.placed ? asset.placed : asset.native;
        if (asset.rig && asset.urdf) {
          files[`robots/${id}.urdf`] = asset.urdf;
          files[`robots/${id}.rig.json`] = encode(asset.rig);
        }
      } else {
        files[`layouts/${id}.glb`] = asset.glb;
        files[`layouts/${id}.json`] = asset.native;
        for (const { object } of asset.instances) {
          if (!object) continue;
          const variant = asset.variants?.[object];
          if (!variant || !/^[a-z0-9_]+$/.test(object))
            throw Error("Missing installed object in " + id);
          const stem = "objects/" + object;
          if (files[stem + ".ggg"]) continue;
          const decode = (s: string) =>
            Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
          files[stem + ".glb"] = unzlibSync(decode(variant.file));
          files[stem + ".ggg"] = decode(variant.native);
        }
        sets[id] = asset.instances.map((row, i) => ({
          ...row,
          asset: row.asset ?? parts.get(id)![i],
        }));
      }
      progress(++count, ids.size);
    }
  }
  await Promise.all(Array.from({ length: Math.min(6, queue.length) }, worker));
  signal.throwIfAborted();
  const captures = objects.flatMap((id) => {
    const item = catalog.byName.get(id);
    if (
      item?.kind === "model" &&
      (item.supplement === "props" || item.supplement === "imported") &&
      item.quality
    ) {
      const { source, creator, license, note } = item.quality.origin;
      return [
        {
          id,
          source,
          credit: creator,
          license:
            item.supplement === "imported" && license === "CC BY 4.0"
              ? "https://creativecommons.org/licenses/by/4.0/"
              : license,
          changes: note,
        },
      ];
    }
    if (
      item?.kind === "model" &&
      item.supplement === "construction" &&
      item.quality
    )
      return [
        {
          id,
          source: item.quality.origin.source,
          credit:
            "LDraw · " +
            item.quality.origin.creator +
            " and contributors listed in the GLB",
          license: "https://creativecommons.org/licenses/by/4.0/",
          changes:
            "Triangulated, centered, converted to metres and recolored. Separate rigid proxy.",
        },
      ];
    if (
      item?.kind !== "model" ||
      item.quality?.definition !== "data/captures.json"
    )
      return [];
    return [
      {
        id,
        source: item.quality.origin.source,
        credit: item.product
          ? "© 2020 Google LLC, Scanned Objects by Google Research"
          : "Poly Haven · " + item.quality.origin.note,
        license: item.product
          ? "https://creativecommons.org/licenses/by/4.0/"
          : "https://creativecommons.org/publicdomain/zero/1.0/",
        changes:
          "Converted to GLB with centered geometry, compressed textures and a separate rigid box proxy.",
      },
    ];
  });
  if (captures.length) files["object-sources.json"] = encode(captures);
  const sources: [string, string][] = [];
  if (ids.has("rg_mobile_duo")) {
    sources.push(
      ["mobile_dual_arm.NOTICE.txt", "NOTICE.txt"],
      ["mobile_dual_arm.urdf", "mobile_dual_arm.urdf"],
    );
  }
  if (ids.has("panda_arm") || ids.has("mobile_panda")) {
    sources.push(
      ["panda.NOTICE.txt", "panda.NOTICE.txt"],
      ["panda.json", "panda.json"],
    );
  }
  if (sources.length) {
    const license = await request("/catalog/LICENSE.txt", signal);
    files["LICENSE.txt"] = new Uint8Array(await license.arrayBuffer());
  }
  for (const [name, destination] of sources) {
    const source = await request(catalog.base + name, signal);
    files["robots/source/" + destination] = new Uint8Array(
      await source.arrayBuffer(),
    );
  }
  files["index.json"] = encode({
    version: catalog.version,
    attribution: "RoboGoGoGo RoboAssets contributors",
    license: "https://creativecommons.org/licenses/by/4.0/",
    source: "https://github.com/RoboGoGoGo/RoboAssets",
    units: "metres, radians",
    coordinates: "Z up for placements and GGG. GLB files use glTF Y up.",
    selection: items.map((i) => i.name),
    objects,
    catalogStatus: Object.fromEntries(
      objects.map((id) => {
        const model = catalog.byName.get(id);
        return [
          id,
          model?.kind === "model" ? model.quality?.status : undefined,
        ];
      }),
    ),
    reviewNotes: Object.fromEntries(
      objects.flatMap((id) => {
        const model = catalog.byName.get(id);
        return model?.kind === "model" && model.quality?.review
          ? [[id, model.quality.review]]
          : [];
      }),
    ),
    origins: Object.fromEntries(
      objects.map((id) => {
        const model = catalog.byName.get(id);
        const base =
          model?.kind === "model" && model.mount?.arm
            ? catalog.byName.get(model.mount.arm)
            : model;
        return [id, base?.kind === "model" ? base.quality?.origin : undefined];
      }),
    ),
    environments: Object.fromEntries(
      items.flatMap((i) =>
        i.kind === "environment"
          ? [
              [
                i.name,
                {
                  robots: i.robots?.filter(
                    (id) => i.robot === "preset" || i.robot === id,
                  ),
                  availableRobots: i.robots,
                  description: i.robot ? i.description : undefined,
                  access: i.access,
                },
              ],
            ]
          : [],
      ),
    ),
    sets: Object.fromEntries(
      items
        .filter((i) => i.kind !== "model")
        .map((i) => [i.name, sets[i.name]]),
    ),
  });
  return zipSync(files, { level: 2 });
}
