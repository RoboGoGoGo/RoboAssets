import { drawing, selectedModels } from "../src/scale.ts";
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { gunzipSync } from "node:zlib";
import { unzipSync } from "fflate";
import {
  createCatalog,
  category,
  featured,
  href,
  readRoute,
  supportsPreset,
  variants,
} from "../src/catalog.ts";
import { decodeAsset, interactionPoints } from "../src/assets.ts";
import { collect } from "../src/pack.ts";

const catalog = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const { items, models, byName, base } = catalog;
const read = (file) => readFileSync("public" + base + file);
const packet = (id) => JSON.parse(read(id + ".json"));
const search = (route, saved = []) =>
  catalog.search(route, new Set(saved)).result;
const ids = (route) => search(route).map((m) => m.name);
const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");

test("every model, layout and downloadable file resolves in the static export input", () => {
  assert.equal(byName.size, items.length);
  assert.equal(models.length, 6553);
  assert.equal(catalog.filters.family.length, 259);
  assert.equal(search({ section: "environments" }).length, 21);
  assert.equal(search({ section: "sets" }).length, 87);
  assert.equal(new Set(featured).size, featured.length);
  for (const name of featured) assert(byName.has(name), name);
  const groups = catalog.search({}, new Set()).counts;
  assert.equal(
    Object.values(groups).reduce((sum, n) => sum + n, 0),
    models.length,
  );
  for (const m of models) assert(groups[category(m)]);
  assert.equal(catalog.downloads.length, 5);
  for (const pack of catalog.downloads) {
    const bytes = read(pack.file);
    assert.equal(bytes.length, pack.bytes);
    assert.equal(hash(bytes), pack.sha256);
    assert.equal(hash(readFileSync("../docs/" + pack.file)), pack.sha256);
  }
});

test("search ranks exact names, human phrases and codes and combines physical filters", () => {
  assert.deepEqual(ids({ q: "ra101" }), ["corn_flakes"]);
  assert.equal(ids({ q: "corn_flakes" })[0], "corn_flakes");
  assert.equal(ids({ q: "  entry BENCH 740 mm " })[0], "entry_bench_740mm");
  assert.equal(ids({ q: "drill" })[0], "cordless_drill");
  assert(
    ids({
      q: "truck chassis",
      category: "vehicles",
      feature: "modular",
    }).includes("cabover_drop_side"),
  );
  assert(
    ids({
      q: "refrigerator",
      motion: "articulated",
      mechanism: "hinge",
    }).includes("refrigerator"),
  );
  assert(
    ids({
      material: "steel",
      action: "position",
      mechanism: "slide",
      environment: "machine_shop",
      min: "1500",
      max: "1600",
    }).includes("cnc_mill"),
  );
  assert.equal(ids({ feature: "barcode" }).length, 34);
  assert.deepEqual(ids({ category: "vehicles", q: "RA101" }), []);
  assert(
    ids({ section: "environments", q: "corn flakes" }).includes(
      "neighborhood_market",
    ),
  );
  assert(
    ids({ section: "sets", q: "cabover drop side" }).includes("cabover_fleet"),
  );
  const saved = ["neighborhood_market", "espresso_machine", "entryway"];
  assert.deepEqual(
    search({ section: "saved" }, saved)
      .map((r) => r.name)
      .sort(),
    saved.sort(),
  );
  const widths = search({ sort: "large" }).map((m) => m.size[0]);
  assert.deepEqual(
    widths,
    [...widths].sort((a, b) => b - a),
  );
});

test("deep links retain context and ignore unsupported route parameters", () => {
  const route = {
    section: "environments",
    id: "neighborhood_market",
    instance: "corn_flakes_2",
    q: "a & b",
    page: 4,
    view: "list",
    sort: "large",
  };
  assert.deepEqual(readRoute(href(route).slice(1)), route);
  assert.equal(
    href({ section: "models", sort: "featured", q: "", page: 1 }),
    "/",
  );
  assert.deepEqual(
    readRoute(
      "?page=-1&view=bad&sort=constructor&category=toString&section=bad&min=abc",
    ),
    {},
  );
});

test("all compatible swaps change only the selected slot and lead to published models", () => {
  const modular = models.filter((m) => m.components.length);
  assert.equal(modular.length, 2958);
  const tuples = new Set(modular.map((m) => m.components.join("|")));
  assert.equal(tuples.size, modular.length);
  for (const model of models.filter(supportsPreset)) {
    const slots = variants(model, models);
    assert(slots.length, model.name);
    if (model.components.length)
      assert.equal(slots.length, model.components.length, model.name);
    slots.forEach(({ choices }, index) => {
      assert(choices.some((o) => o.name === model.name));
      for (const { name } of choices) {
        const other = byName.get(name);
        assert.equal(other.kind, "model");
        if (!model.components.length) {
          assert.equal(other.family, model.family);
          assert.equal(
            other.name.replace(/_\d+mm$/, ""),
            model.name.replace(/_\d+mm$/, ""),
          );
        } else {
          assert.equal(other.components.length, model.components.length);
          model.components.forEach((part, k) => {
            if (k !== index) assert.equal(other.components[k], part);
          });
        }
      }
    });
  }
  const change = (item, index, title) =>
    byName.get(
      variants(item, models)[index].choices.find((c) => c.title === title).name,
    );
  const truck = change(byName.get("cabover_drop_side"), 0, "Tandem chassis");
  assert.equal(change(truck, 1, "Water body module").name, "tandem_water_body");
});

test("decode every packet and reconcile native parts, markings, hinges and placements with GLB nodes", () => {
  for (const item of items) {
    const { name } = item;
    const entry = packet(name);
    const data = decodeAsset(entry, item);
    const glb = Buffer.from(data.glb);
    assert.equal(glb.toString("ascii", 0, 4), "glTF", name);
    const json = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)));
    const nodes = new Set(json.nodes.map((n) => n.name));
    const preview = read(name + ".webp");
    assert.equal(preview.toString("ascii", 8, 12), "WEBP", name);
    assert.equal(preview.readUInt32LE(4) + 8, preview.length, name);
    if (data.model) {
      const { model } = data;
      for (const part of model.parts)
        if (part.visible) assert(nodes.has(part.name), name + " " + part.name);
      for (const mark of model.markings ?? [])
        assert(nodes.has("print." + mark.name), name);
      for (const site of interactionPoints(model))
        assert(site.position.every(Number.isFinite));
      for (const joint of data.joints) {
        assert.deepEqual(
          joint.members,
          model.parts
            .filter((p) => p.visible && p.link === joint.name)
            .map((p) => p.name),
          name,
        );
        assert(item.mechanisms.includes(joint.pivot ? "hinge" : "slide"), name);
      }
    } else {
      assert.equal(data.instances.length, item.parts.length);
      data.instances.forEach((i, k) => {
        assert(nodes.has(i.name), name);
        assert.equal(i.asset ?? i.name, item.parts[k]);
        assert.equal(byName.get(item.parts[k]).kind, "model");
      });
    }
  }
});

test("custom packages contain original models once, complete layouts and attribution", async (t) => {
  t.mock.method(
    globalThis,
    "fetch",
    async (path) => new Response(readFileSync("public" + path)),
  );
  const selected = [
    byName.get("neighborhood_market"),
    byName.get("corn_flakes"),
  ];
  const controller = new AbortController();
  const progress = [];
  const files = unzipSync(
    await collect(catalog, selected, controller.signal, (n, total) =>
      progress.push([n, total]),
    ),
  );
  const index = JSON.parse(new TextDecoder().decode(files["index.json"]));
  assert.equal(index.objects.length, 44);
  assert.equal(
    files["LICENSE-CONTENT.txt"].length,
    readFileSync("../LICENSE-CONTENT").length,
  );
  assert.equal(Object.keys(files).length, 92);
  const layout = JSON.parse(
    new TextDecoder().decode(files["layouts/neighborhood_market.json"]),
  );
  assert.equal(layout.instances.length, 160);
  assert.deepEqual(progress.at(-1), [45, 45]);
  const original = decodeAsset(packet("corn_flakes"), selected[1]);
  assert.deepEqual(files["objects/corn_flakes.glb"], original.glb);
  assert.deepEqual(files["objects/corn_flakes.ggg"], original.native);
  controller.abort();
  await assert.rejects(
    collect(catalog, selected, controller.signal, () => {}),
    { name: "AbortError" },
  );
});

test("comparison uses equal millimetres and the right axes at every viewport width", () => {
  const selected = selectedModels(
    catalog,
    "golf_ball,golf_ball,unknown,table_tennis_ball,neighborhood_market,entry_bench_740mm,corn_flakes,refrigerator",
  );
  assert.equal(selected.length, 4);
  for (const width of [340, 960, 1440]) {
    for (const view of ["front", "top", "side"]) {
      const { outlines, pixelsPerMM, column, tick } = drawing(
        selected,
        view,
        width,
        300,
      );
      const bench = outlines[2];
      assert.equal(bench.width, view === "side" ? 380 : 740);
      assert.equal(bench.height, view === "top" ? 380 : 441);
      assert(
        outlines.every(
          (o) =>
            o.width * pixelsPerMM <= column && o.height * pixelsPerMM <= 256,
        ),
      );
      assert(tick * pixelsPerMM > 15);
    }
  }
});
