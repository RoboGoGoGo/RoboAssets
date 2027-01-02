import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { createCatalog, href, readRoute } from "../src/catalog.ts";
import {
  isExtended,
  extendedCounts,
  groupModels,
  modelVariants,
} from "../src/modelGroups.ts";
import { defaultWidth } from "../../browser/designs.ts";
import { inModelStrip } from "../src/objectTypes.ts";
import { typeChoices } from "../src/typeChoices.ts";
const c = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const notes = JSON.parse(readFileSync("data/archive-evidence.json"));
const browse = (reuse, collection) =>
  c.search({ reuse, collection }, new Set()).result;
test("only hide a review selector fully covered by the model strip", () => {
  const name = "picardie_gray";
  const entries = modelVariants(c.byName.get(name), c.widths);
  assert.equal(entries.length, 4);
  assert(inModelStrip(name, entries));
  assert(!inModelStrip(name, [...entries, "dinner_fork"]));
  assert(!inModelStrip("tomato", ["tomato", "pbr_tomato"]));
  assert(!inModelStrip("unlisted", ["missing"]));
});

test("type counts agree with the grouped cards shown after filtering", () => {
  for (const route of [{}, { reuse: "extended" }, { category: "kitchen" }]) {
    const { typeItems } = c.search(route, new Set());
    for (const { key, count } of typeChoices(typeItems, c.widths)) {
      const { result } = c.search({ ...route, object: key }, new Set());
      assert.equal(groupModels(result, c.widths).cards.length, count, key);
    }
  }
});

test("extended counts track filters and every distinct design", () => {
  assert.deepEqual(extendedCounts(browse("extended")), {
    extended: 15759,
    imported: 12,
    construction: 2400,
    props: 2025,
    review: 123,
    grid: 7700,
    furnished: 401,
    modular: 2940,
    preview: 43,
    grasp: 115,
  });
  for (const collection of [
    undefined,
    "products",
    "parametric",
    "simulation",
  ]) {
    const all = browse("extended", collection);
    for (const [reuse, n] of Object.entries(extendedCounts(all))) {
      assert(isExtended(readRoute(href({ reuse, collection }).slice(1))));
      assert.equal(browse(reuse, collection).length, n);
    }
  }
  for (const reuse of [undefined, "exclude", "all"])
    assert(!isExtended({ reuse }));
});
test("each individual extended finding resolves to a measured width and a real comparison or recorded issue", () => {
  const key = (id) =>
    c.widths.has(id) ? defaultWidth(c.widths.get(id)).name : id;
  const designs = new Set();
  for (const item of c.models) {
    const reason = item.quality.status;
    if (!["review", "preview", "grasp"].includes(reason)) continue;
    const id = key(item.name);
    designs.add(id);
    const n = notes[id];
    assert(n, id);
    if (n.preset) assert.equal(key(n.preset), id);
    if (n.peer) {
      assert(c.byName.has(n.peer));
      assert.notEqual(key(n.peer), id);
      assert(n.delta >= 0 || n.iou > 0);
    }
    if (reason === "grasp") assert(Math.max(...n.gaps) > 1);
    if (reason === "preview") assert(n.peer && n.iou >= 0.985);
    if (reason === "review") assert(n.peer || n.finding || n.recipeCount > 1);
  }
  const products = JSON.parse(readFileSync("data/product-checks.json"));
  assert.equal(Object.keys(products).length, 1829);
  for (const id of Object.keys(products)) {
    const m = c.byName.get(id);
    assert(
      m.product &&
        m.quality.status === "active" &&
        m.quality.review &&
        notes[id],
      id,
    );
    designs.add(id);
  }
  assert.deepEqual(new Set(Object.keys(notes)), designs);
});

test("Furniture keeps every unoccupied design and archives bundled props", () => {
  const list = (reuse) =>
    c.search({ category: "furniture", reuse }, new Set()).result;
  const extended = list("extended");
  assert.equal(list("props").length, 317);
  assert.equal(extended.length, 401 + 317);
  assert.deepEqual(
    extended.filter((i) => i.supplement !== "props"),
    list("furnished"),
  );
  assert.equal(list().length, 2193);
  const props = new Set([
    "floral_counters",
    "screen_consoles",
    "sewing_desks",
    "production_desks",
  ]);
  for (const item of list("all")) {
    const bundled = props.has(item.family) || item.name === "tv_stand";
    assert.equal(
      item.quality.status,
      item.supplement === "props" ? "props" : bundled ? "furnished" : "active",
      item.name,
    );
  }
  assert.equal(
    c.search({ q: "bouquet_supply_floral_counter" }, new Set()).result.length,
    0,
  );
  assert.equal(
    c.search({ q: "tulip_tray_table" }, new Set()).result[0].name,
    "tulip_tray_table",
  );
});

test("geometry checks use exact extended presets and striking tools keep their IDs", () => {
  const checks = JSON.parse(readFileSync("data/geometry-checks.json"));
  const measured = c.models.filter(
    (m) => m.quality.status === "review" && m.motion === "free",
  );
  assert.deepEqual(
    new Set(Object.keys(checks)),
    new Set(measured.map((m) => m.name)),
  );
  const results = Object.values(checks);
  assert.equal(results.filter((x) => x.missing).length, 227);
  assert.equal(
    results.filter((x) => x.gaps && Math.max(...x.gaps) > 1).length,
    0,
  );
  assert.equal(results.filter((x) => x.collapsed).length, 0);
  for (const model of c.models.filter((m) => m.family === "mallets")) {
    assert.equal(model.quality.status, "active");
    assert(!c.byName.has("study_" + model.name));
  }
});

test("one extended card per construction after filtering, with all variants reachable", () => {
  const raw = browse("review");
  const { cards, counts } = groupModels(raw, c.widths);
  assert.equal(raw.length, 123);
  assert.equal(cards.length, 40);
  assert.equal(counts.size, 23);
  const keys = cards.flatMap((m) => modelVariants(m, c.widths) ?? [m.name]);
  assert.equal(keys.length, raw.length);
  assert.deepEqual(new Set(keys), new Set(raw.map((m) => m.name)));
  const search = (options) =>
    groupModels(
      c.search({ reuse: "review", ...options }, new Set()).result,
      c.widths,
    );
  const tools = search({ family: "mallets", sort: "large" });
  assert.equal(tools.cards.length, 0);
  const exact = "aftercare_tube_44mm";
  assert.deepEqual(
    search({ q: exact }).cards.map((m) => m.name),
    [exact],
  );
  const selected = new Set(["panel_hammer_240mm", "brass_hammer_280mm"]);
  assert.deepEqual(
    new Set(c.search({ section: "saved" }, selected).result.map((m) => m.name)),
    selected,
  );
  assert.equal(
    modelVariants(
      c.byName.get("scan_seagate_1tb_wireless_plus_mobile_device_storage"),
      c.widths,
    ),
    undefined,
  );
});

test("all inspected products are active and each shared construction has a variant selector", () => {
  const active = browse(undefined, "products");
  assert.equal(browse("extended", "products").length, 0);
  assert.deepEqual(active, browse("all", "products"));
  // The collection view also merges packaging for the same SKU.
  const products = browse().filter((m) => m.quality.collection === "products");
  assert.equal(products.length, 6176);
  assert(!products.some((m) => m.name === "cutting_board"));
  const { cards, counts } = groupModels(products, c.widths);
  assert.equal(counts.size, 123);
  const keys = cards.flatMap(
    (item) => modelVariants(item, c.widths) ?? [item.name],
  );
  assert.deepEqual(new Set(keys), new Set(products.map((m) => m.name)));
  assert.equal(keys.length, products.length);
  for (const name of [
    "pbr_dash_pizza_griddle",
    "pbr_serving_tongs",
    "picardie_675",
  ]) {
    const exact = c.search({ q: name }, new Set()).result;
    assert.equal(groupModels(exact, c.widths).cards[0].name, name);
  }
});

test("old bookmarks preserve the selected model, filters, page and search in Extended Models", () => {
  const legacy =
    "?reuse=archive&id=cabover_drop_side&collection=parametric&view=list&page=2&q=drop+side";
  const route = readRoute(legacy);
  assert.equal(route.reuse, "extended");
  assert.equal(route.id, "cabover_drop_side");
  assert(isExtended(route));
  assert.deepEqual(readRoute(href(route).slice(1)), route);
  assert.match(href({ ...route, reuse: "archive" }), /reuse=extended/);
  assert.equal(href({ q: "archive" }), "/?q=archive");
  assert.deepEqual(browse("extended"), browse("archive"));
  assert(!isExtended({ section: "saved", reuse: "extended" }));
});
