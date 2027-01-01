import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, appendFileSync, writeFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import { editedGGG } from "../src/edits.ts";

const manifest = JSON.parse(
  gunzipSync(readFileSync("public/catalog/index.gz")),
);
const items = manifest.items.filter(
  (i) => i.quality?.status === "active" && i.kind === "model",
);
test("Studio edits preserve the native geometry and links of every active preset at the requested scale", () => {
  const output = process.env.ROBOASSETS_EDIT_RECORDS;
  if (output) writeFileSync(output, "");
  let count = 0,
    parts = 0,
    textured = 0;
  for (const item of items) {
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".json",
      ),
    );
    const data = Buffer.from(packet.native, "base64");
    const source = JSON.parse(inflateSync(data.subarray(6))).asset;
    const glb = inflateSync(Buffer.from(packet.file, "base64"));
    const doc = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)));
    const nodes = new Map(doc.nodes.map((n) => [n.name, n]));
    // Scan parts can be parent nodes with textured child meshes.
    function materials(node) {
      const own =
        node.mesh === undefined
          ? []
          : doc.meshes[node.mesh].primitives.map(
              (p) => doc.materials[p.material],
            );
      return own.concat(
        (node.children ?? []).flatMap((index) => materials(doc.nodes[index])),
      );
    }
    let texture = false;
    for (const part of source.parts.filter((p) => p.visible)) {
      const target = materials(nodes.get(part.name));
      assert(target.length, item.name + " " + part.name);
      for (const m of target) {
        assert(
          m.pbrMetallicRoughness && !m.extensions?.KHR_materials_unlit,
          item.name,
        );
        if (m.pbrMetallicRoughness.baseColorTexture) texture = true;
      }
      parts++;
    }
    if (item.name === "cutting_board" || item.name === "microwave")
      assert(texture, item.name);
    if (texture) textured++;
    const original = source.parts.find((p) => p.collision);
    const edits = {
      scale: 1.25,
      surfaces: { "": { color: "#4a859a", finish: "metal" } },
      friction: { [original.name]: 0.37 },
    };
    const bytes = editedGGG(data, edits);
    const model = JSON.parse(Buffer.from(bytes)).inline.asset;
    assert.equal(model.name, item.name);
    assert.equal(model.parts.length, source.parts.length);
    assert.equal(
      model.parts.find((p) => p.name === original.name).friction,
      0.37,
    );
    for (const [i, p] of model.parts.entries()) {
      const old = source.parts[i];
      assert.equal(p.mass, old.mass * 1.25 ** 3);
      assert.deepEqual(
        p.size,
        old.size.map((x) => x * 1.25),
      );
      assert.equal(p.link, old.link);
      if (p.visible) {
        assert.deepEqual(p.finish.rgb, [74, 133, 154]);
        assert.equal(p.finish.metal, 0.93);
      }
    }
    for (const [i, j] of model.joints.entries()) {
      const old = source.joints[i];
      assert.equal(j.travel, old.travel * (old.pivot ? 1 : 1.25));
      assert.deepEqual(
        j.handle,
        old.handle.map((x) => x * 1.25),
      );
    }
    if (output)
      appendFileSync(output, Buffer.concat([bytes, Buffer.from("\n")]));
    count++;
  }
  assert.equal(count, 13660);
  assert.equal(parts, 310675);
  assert.equal(textured, 6572);
});
