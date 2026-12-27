// The supplementary packs have their own evidence ledger. The frozen core
// quality archive and active review decisions continue to apply to the base set.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { deflateSync } from "node:zlib";
import { unzipSync } from "fflate";
import { checkPreview } from "./release.mjs";

export const ledger = "../src/roboassets/data/construction.json";
export const constructionPacks = Array.from(
  { length: 12 },
  (_, i) => "construction" + String(i + 1).padStart(2, "0"),
);

export function addConstruction(index, folder, version, write) {
  const rows = JSON.parse(readFileSync(ledger, "utf8"));
  const names = new Set(index.map((r) => r.name));
  const entries = [];
  for (const pack of constructionPacks) {
    const file = pack + "-" + version + ".zip";
    const bytes = readFileSync("../docs/" + file);
    const members = unzipSync(bytes);
    const batch = rows.filter((row) => row.pack === pack);
    assert.equal(batch.length, 200);
    assert.deepEqual(
      JSON.parse(Buffer.from(members["index.json"]).toString()),
      batch,
    );
    write(folder + "/" + file, bytes);
    for (const r of batch) {
      const { name, family, title, creator, path } = r;
      assert(/^ldraw_[0-9]+[a-z]?$/.test(name) && !names.has(name), name);
      names.add(name);
      const member = (ext, hash) => {
        const data = Buffer.from(members[name + "." + ext]);
        assert.equal(
          createHash("sha256").update(data).digest("hex"),
          hash,
          name,
        );
        return data;
      };
      const glb = member("glb", r.sha256);
      const native = member("ggg", r.native);
      const image = member("webp", r.preview);
      checkPreview(image, "model", name);
      assert.equal(glb.toString("ascii", 0, 4), "glTF");
      assert.equal(glb.readUInt32LE(8), glb.length);
      assert.equal(native.subarray(0, 6).toString("hex"), "474747014901");
      const packet = {
        name,
        file: deflateSync(glb).toString("base64"),
        native: native.toString("base64"),
        joints: [],
      };
      write(folder + "/" + name + ".json", JSON.stringify(packet));
      write(folder + "/" + name + ".webp", image);
      entries.push({
        kind: "model",
        name,
        family,
        title,
        supplement: "construction",
        pack: file,
        size: r.size.map((x) => +(x * 1000).toFixed(4)),
        motion: "free",
        environment: "workshop",
        interactions: ["grasp", "place"],
        materials: ["plastic"],
        mechanisms: [],
        behavior: null,
        components: [],
        codes: [],
        quality: {
          grade: "Q0",
          kind: "model",
          group: family + "/" + name,
          definition: "data/construction.json",
          collection: "simulation",
          product_variants: [],
          references: [],
          added_batch: pack === "construction12" ? 72 : 71,
          status: "construction",
          mass: r.mass * 1000,
          colliders: 1,
          sites: 2,
          annotation: null,
          origin: {
            kind: "adapted",
            creator,
            source: "https://library.ldraw.org/library/official/" + path,
            license: "CC BY 4.0",
            note:
              "LDraw · " +
              creator +
              ". Converted to metres, triangulated and recolored. The GLB includes contributor credits.",
          },
        },
      });
    }
  }
  assert.equal(entries.length, rows.length);
  // Interleave groups so Latest shows a cross-section of the release.
  const ranks = new Map();
  const order = entries.map((item) => {
    const rank = ranks.get(item.family) ?? 0;
    ranks.set(item.family, rank + 1);
    return { item, rank };
  });
  index.push(...order.sort((a, b) => a.rank - b.rank).map((x) => x.item));
}
