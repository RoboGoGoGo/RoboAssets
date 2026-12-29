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

export const propsLedger = "../src/roboassets/data/props.json";
export const propsPacks = Array.from(
  { length: 45 },
  (_, i) => "props" + String(i + 1).padStart(2, "0"),
);

export function addSupplements(index, folder, version, write) {
  add(
    index,
    folder,
    version,
    write,
    ledger,
    constructionPacks,
    "construction",
    200,
  );
  add(index, folder, version, write, propsLedger, propsPacks, "props", 45);
  addImports(index, folder, version, write);
}

export function addImports(index, folder, version, write) {
  const archive = readFileSync(`../docs/imported-${version}.zip`);
  const members = unzipSync(archive);
  const rows = JSON.parse(
    readFileSync("../src/roboassets/data/imported.json", "utf8"),
  );
  assert.deepEqual(rows, JSON.parse(Buffer.from(members["index.json"])));
  const names = new Set(index.map((item) => item.name));
  for (const item of rows) {
    const { name, digests } = item;
    assert(
      !item.local && item.quality.origin.kind === "adapted" && !names.has(name),
      name,
    );
    names.add(name);
    const readMember = (ext) => {
      const data = Buffer.from(members[name + "." + ext]);
      assert.equal(
        createHash("sha256").update(data).digest("hex"),
        digests[ext],
        name,
      );
      return data;
    };
    const preview = readMember("webp");
    checkPreview(preview, "model", name);
    write(folder + "/" + name + ".webp", preview);
    write(
      folder + "/" + name + ".json",
      JSON.stringify({
        name,
        file: deflateSync(readMember("glb")).toString("base64"),
        native: readMember("ggg").toString("base64"),
      }),
    );
    index.push(item);
  }
}

function add(index, folder, version, write, source, packs, supplement, size) {
  const props = supplement === "props";
  const rows = JSON.parse(readFileSync(source, "utf8"));
  const names = new Set(index.map((r) => r.name));
  const entries = [];
  for (const pack of packs) {
    const file = pack + "-" + version + ".zip";
    const bytes = readFileSync("../docs/" + file);
    const members = unzipSync(bytes);
    const batch = rows.filter((row) => row.pack === pack);
    assert.equal(batch.length, size);
    assert.deepEqual(
      JSON.parse(Buffer.from(members["index.json"]).toString()),
      batch,
    );
    write(folder + "/" + file, bytes);
    for (const r of batch) {
      const { name, family, title, creator, path } = r;
      assert(
        (props ? /^prop_[a-z0-9_]+_[a-f0-9]{8}$/ : /^ldraw_[0-9]+[a-z]?$/).test(
          name,
        ) && !names.has(name),
        name,
      );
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
        supplement,
        pack: file,
        size: r.size.map((x) => +(x * 1000).toFixed(4)),
        motion: "free",
        environment: props ? "home" : "workshop",
        interactions: ["grasp", "place"],
        materials: [props ? r.material : "plastic"],
        mechanisms: [],
        behavior: null,
        components: [],
        codes: [],
        quality: {
          grade: "Q0",
          kind: "model",
          group: family + "/" + name,
          definition: "data/" + supplement + ".json",
          collection: "simulation",
          product_variants: [],
          references: [],
          added_batch: props ? 73 : pack === "construction12" ? 72 : 71,
          status: supplement,
          mass: r.mass * 1000,
          colliders: 1,
          sites: 2,
          annotation: null,
          origin: props
            ? {
                kind: "adapted",
                creator,
                source: r.source,
                license: r.license,
                note: r.original + " · " + r.changes,
              }
            : {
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
