import { roomParts } from "../src/roomSetup.ts";
import { comparisonGroup, drawing, selectedModels } from "../src/scale.ts";
import { catalogOnly, objectModels, objectType } from "../src/objectTypes.ts";
import { matchTypes, typeChoices, typeModels } from "../src/typeChoices.ts";
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { gunzipSync, inflateSync } from "node:zlib";
import { unzipSync } from "fflate";
import {
  createCatalog,
  category,
  featured,
  href,
  itemTitle,
  modelVariety,
  readRoute,
  supportsPreset,
  variants,
} from "../src/catalog.ts";
import {
  decodeAsset,
  interactionPoints,
  pythonCode,
  roomTarget,
} from "../src/assets.ts";
import { collect } from "../src/pack.ts";
import {
  checkPreview,
  capturePacks,
  dailyPacks,
  originalPacks,
  livingPacks,
  habitatPacks,
  craftPacks,
  operatePacks,
} from "../scripts/release.mjs";

const catalog = createCatalog(
  JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
);
const imports = new Map(
  JSON.parse(readFileSync("../src/roboassets/data/imported.json")).map(
    (row) => [row.name, row],
  ),
);
const props = new Map(
  JSON.parse(readFileSync("../src/roboassets/data/props.json")).map((r) => [
    r.name,
    r,
  ]),
);
const construction = new Map(
  JSON.parse(readFileSync("../src/roboassets/data/construction.json")).map(
    (row) => [row.name, row],
  ),
);
const { items, models, byName, base } = catalog;
const read = (file) => readFileSync("public" + base + file);
const packet = (id) => JSON.parse(read(id + ".json"));
const detailed = new Map(
  JSON.parse(
    gunzipSync(
      readFileSync(`../docs/studio-meshes-${catalog.version}.json.gz`),
    ),
  )
    .items.filter((row) => row.native)
    .map((row) => [row.name, row.native]),
);

// The stock archives carry ra.load(name), while Studio uses L1 for open
// glassware and formed tools. Only the extra contact description may differ.
function checkNative(name, archived) {
  const { native } = packet(name);
  if (!detailed.has(name)) {
    assert(Buffer.from(native, "base64").equals(archived), name);
    return;
  }
  assert.equal(native, detailed.get(name), name);
  const decode = (bytes) => JSON.parse(inflateSync(bytes.subarray(6)));
  const current = decode(Buffer.from(native, "base64"));
  if (name.startsWith("picardie_")) {
    assert(current.asset.radial.sections.length > 1, name);
    delete current.asset.radial;
  } else {
    assert.equal(current.asset.compound, true, name);
    delete current.asset.compound;
  }
  assert.deepEqual(current, decode(archived), name);
}
// The original release tests exercise every archived ID and download.
const search = (route, saved = []) =>
  catalog.search({ reuse: "all", ...route }, new Set(saved)).result;
const ids = (route) => search(route).map((m) => m.name);
// These offsets describe the original release before the supplementary packs.
const releaseOrder = () =>
  ids({ sort: "latest" }).filter(
    (id) =>
      !["workbench", "construction", "props", "imported"].includes(
        byName.get(id).supplement,
      ),
  );
const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");

test("every model, layout and downloadable file resolves in the static export input", () => {
  assert.equal(byName.size, items.length + catalog.configurations.length);
  assert.equal(models.length, 29871);
  assert.equal(catalog.filterOptions("all").family.length, 698);
  assert.equal(catalog.designs.length, 25231);
  assert.equal(catalog.widths.size, 5800);
  assert.equal(search({ feature: "sized" }).length, 1160);
  assert.equal(search({ section: "environments" }).length, 44);
  assert.equal(search({ section: "sets" }).length, 87);
  assert.equal(new Set(featured).size, featured.length);
  for (const name of featured) assert(byName.has(name), name);
  const groups = catalog.search({ reuse: "all" }, new Set()).counts;
  assert.equal(
    Object.values(groups).reduce((sum, n) => sum + n, 0),
    catalog.designs.length,
  );
  for (const m of models) assert(groups[category(m)]);
  assert.equal(
    catalog.downloads.filter((p) => !/^workbench[0-9]+$/.test(p.id)).length,
    145,
  );
  for (const pack of catalog.downloads) {
    const bytes = read(pack.file);
    assert.equal(bytes.length, pack.bytes);
    assert.equal(hash(bytes), pack.sha256);
    assert.equal(hash(readFileSync("../docs/" + pack.file)), pack.sha256);
  }
});

test("find drivable models and get a vehicle-specific Python example", () => {
  const road = ids({ q: "drivable" });
  assert.equal(road.length, 70);
  for (const id of road) {
    const code = pythonCode(byName.get(id));
    assert(code.includes('ra.load("' + id + '")'));
    assert(code.includes("vehicle.drive("));
  }
});

test("product lines have category, mechanism, width and material filters", () => {
  const vises = search({
    category: "machinery",
    family: "bench_vises",
    mechanism: "slide",
    action: "clamp",
    material: "steel",
  });
  assert.equal(vises.length, 6);
  assert.equal(search({ family: "bench_vises", mechanism: "hinge" }).length, 0);
  assert.equal(category(byName.get("tomato_punnet_148mm")), "groceries");
  assert.equal(category(byName.get("heritage_tram_55mm")), "vehicles");
  const [width] = variants(byName.get("assembly_vise_212mm"), models);
  assert.equal(width.name, "Nominal width");
  assert.deepEqual(
    width.choices.map((option) => option.name),
    [156, 184, 212, 240, 268].map((w) => `assembly_vise_${w}mm`),
  );
});

test("stock limits keep only measured models through search, grouping and links", () => {
  const table = JSON.parse(
    readFileSync("../src/roboassets/data/model_fit.json"),
  );
  const native = models.filter((m) => m.quality?.fit);
  assert.equal(native.length, Object.keys(table).length);
  for (const item of native) {
    const [x, y, z, mass, grip] = table[item.name];
    assert.deepEqual(
      item.quality.fit,
      { side: Math.max(x, y, z), mass, grip },
      item.name,
    );
  }
  const constraints = { grip: "85", mass: "500", side: "300" };
  assert.deepEqual(readRoute(href(constraints).slice(1)), constraints);
  assert.deepEqual(readRoute("?side=Infinity&mass=oops&grip=-1"), {});
  const { typeItems, result } = catalog.search(constraints, new Set());
  const eligible = native.filter((m) => {
    const { side, mass, grip } = m.quality.fit;
    return (
      m.quality.status === "active" &&
      side <= 300 &&
      mass != null &&
      mass <= 500 &&
      grip != null &&
      grip <= 85
    );
  });
  const keys = new Set(eligible.map((m) => m.name));
  assert(result.length > 1000);
  for (const item of result) assert(keys.has(item.name), item.name);
  assert.deepEqual(
    new Set(typeChoices(typeItems).map((t) => t.key)),
    new Set(eligible.map((m) => objectType(m.name))),
  );
  assert.deepEqual(ids({ object: "pizza_wheel", grip: "28", mass: "100" }), [
    "ikea_20578260",
  ]);
  assert.deepEqual(
    ids({
      object: "garlic_press",
      mass: "389",
      grip: "45.084",
      side: "178.03",
      action: "clean",
    }),
    ["pbr_garlic_press"],
  );
  for (const cutoff of [
    { mass: "388.99" },
    { grip: "45.083" },
    { side: "178.02" },
  ])
    assert.deepEqual(
      ids({ object: "garlic_press", action: "clean", ...cutoff }),
      [],
    );
  assert.deepEqual(
    typeModels(catalog, "pizza_wheel", byName.get("ikea_20578260"), {
      grip: "28",
      mass: "100",
    }).map((m) => m.name),
    ["ikea_20578260"],
  );
  assert.deepEqual(ids({ grip: "0" }), []);
  assert.deepEqual(ids({ mass: "0" }), []);
  assert.deepEqual(ids({ motion: "fixed", mass: "500000" }), []);
  assert.deepEqual(ids({ source: "lightwheel", grip: "1000" }), []);
  const pad = { feature: "pad_path" };
  assert.equal(modelVariety("tomato", pad), undefined);
  assert.deepEqual(readRoute(href(pad).slice(1)), pad);
  assert.deepEqual(ids({ ...pad, object: "pizza_wheel" }).sort(), [
    "ikea_20578260",
    "pizza_wheel",
  ]);
  const screened = catalog.search({ ...constraints, ...pad }, new Set());
  assert.equal(typeChoices(screened.typeItems).length, 384);
  assert(screened.result.every((m) => keys.has(m.name)));
  assert.equal(modelVariety("tomato", { mass: "170" }), undefined);
  assert(!ids({ grip: "85", object: "tomato" }).includes("tomato"));
  assert(!ids({ side: "2000", q: "Sandstone citadel 191 mm" }).length);
  assert.deepEqual(ids({ side: "2000", q: "Sandstone citadel 203 mm" }), [
    "sandstone_citadel_203mm",
  ]);
});

test("one card per design, with all sizes available by ID, width and bookmark", () => {
  const castle = "sandstone_citadel";
  const names = [134, 157, 180, 203, 226].map((mm) => `${castle}_${mm}mm`);
  const defaults = new Set(ids({}));
  assert.equal(defaults.size, catalog.designs.length);
  for (const model of models) {
    const sizes = catalog.widths.get(model.name);
    if (!sizes) {
      assert(defaults.has(model.name), model.name);
      continue;
    }
    assert(sizes.includes(model));
    assert.deepEqual(
      sizes.filter((m) => defaults.has(m.name)),
      [sizes[2]],
    );
  }
  assert.deepEqual(ids({ q: "Sandstone citadel" }), [names[2]]);
  assert.deepEqual(ids({ q: "Sandstone citadel 203 mm" }), [names[3]]);
  assert.deepEqual(ids({ q: "Sandstone citadel 191 mm" }), [names[2]]);
  assert.deepEqual(ids({ q: "sandstone_citadel_199mm" }), [names[3]]);
  assert.deepEqual(ids({ q: "sandstone_citadel_227mm" }), []);
  assert.deepEqual(ids({ q: "sandstone_citadel_133mm" }), []);
  assert.deepEqual(ids({ q: "Sandstone citadel 191 mm", motion: "fixed" }), []);
  for (const name of names) assert.deepEqual(ids({ q: name }), [name]);
  const selected = byName.get(names[3]);
  const code = pythonCode(selected);
  assert(code.includes('"toy_castles/sandstone_citadel"'));
  assert(code.includes("width_mm=203"));
  assert(code.includes('fidelity="L1"'));
  assert(!pythonCode(byName.get("assembly_vise_212mm")).includes("fidelity"));
  assert(code.includes('ra.Place("sandstone_citadel", model)'));
  assert(pythonCode(selected, undefined, 191).includes("width_mm=191"));
  assert(
    pythonCode(byName.get("corn_flakes")).includes('ra.load("corn_flakes")'),
  );
  const family = { family: "toy_castles" };
  assert.equal(ids(family).length, 6);
  for (const [sort, mm] of [
    ["small", 134],
    ["large", 226],
  ]) {
    const matches = search({ ...family, sort });
    assert.equal(matches.length, 6);
    assert(matches.every((m) => m.size[0] === mm));
  }
  const range = { ...family, min: "200", max: "210" };
  const { result, total, counts } = catalog.search(range, new Set());
  assert.equal(total, 6);
  assert.equal(counts.leisure, 6);
  assert.equal(result.length, 6);
  assert(result.every((m) => m.size[0] === 203));
  assert.equal(search({ ...range, min: "205" }).length, 0);
  const saved = [names[0], names[4]];
  assert.deepEqual(
    search({ section: "saved" }, saved).map((m) => m.name),
    saved,
  );
  // A packaged product and an adjustable prop may share a base name.
  assert(defaults.has("corn_flakes"));
  assert(defaults.has("corn_flakes_125mm"));
  assert(!catalog.widths.has("corn_flakes"));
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
  const tagged = search({ feature: "barcode" });
  assert.equal(tagged.filter((item) => item.family !== "shipping").length, 34);
  assert.equal(tagged.filter((item) => item.family === "shipping").length, 15);
  // Every printed waybill still resolves to its specific width.
  const parcels = models.filter(
    (m) => m.family === "shipping" && m.codes.length,
  );
  assert.equal(parcels.length, 47);
  for (const { name, codes } of parcels)
    assert.deepEqual(ids({ q: codes[0] }), [name]);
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
    robot: "inventory_scan_robot",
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
  for (const model of models.filter((m) => supportsPreset(m) && !m.mount)) {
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
          if (model.family === "mallets" && index === 0) {
            assert.equal(other.size[0], model.size[0]);
            continue;
          }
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
    for (const [key, pattern] of Object.entries(data.patterns ?? {})) {
      assert(nodes.has(key), name + " " + key);
      assert(["oak", "oak_cross", "stone", "brushed"].includes(pattern));
    }
    const preview = read(name + ".webp");
    checkPreview(preview, item.kind, name);
    if (data.model) {
      const { model } = data;
      for (const part of model.parts) {
        const pattern = part.finish.pattern;
        const textured =
          part.visible &&
          ["oak", "oak_cross", "stone", "brushed"].includes(pattern);
        assert.equal(
          data.patterns?.[part.name],
          textured ? pattern : undefined,
          name + " " + part.name,
        );
      }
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
      const parts = roomParts(item);
      assert.equal(data.instances.length, parts.length);
      data.instances.forEach((i, k) => {
        assert(nodes.has(i.name), name);
        assert.equal(i.asset ?? i.name, parts[k]);
        assert.equal(byName.get(parts[k]).kind, "model");
      });
    }
  }
});

test("model origin filters by geometry authorship independently of product evidence", () => {
  const created = ids({ origin: "created" });
  const adapted = ids({ origin: "adapted" });
  assert.equal(adapted.length, 5438);
  assert.equal(created.length + adapted.length, catalog.designs.length);
  assert.equal(new Set([...created, ...adapted]).size, catalog.designs.length);
  assert(adapted.includes("rg_mobile_duo"));
  assert(created.includes("panda_arm"));
  assert(created.includes("ikea_30540728"));
  assert.equal(ids({ origin: "adapted", collection: "products" }).length, 850);
  for (const model of models) assert(model.quality.origin?.creator, model.name);
  assert.deepEqual(readRoute("?origin=adapted"), { origin: "adapted" });
  assert.deepEqual(readRoute("?origin=bogus"), {});
});

test("object library custom downloads preserve credit and distinguish scans from props", async (t) => {
  t.mock.method(
    globalThis,
    "fetch",
    async (path) => new Response(readFileSync("public" + path)),
  );
  const selected = ["scan_razer_naga_mmo_gaming_mouse", "prop_drill_01"].map(
    (id) => byName.get(id),
  );
  const files = unzipSync(
    await collect(catalog, selected, new AbortController().signal, () => {}),
  );
  const credits = JSON.parse(
    new TextDecoder().decode(files["object-sources.json"]),
  );
  assert.deepEqual(
    credits.map((c) => c.source),
    selected.map((item) => item.quality.references[0].source),
  );
  const index = JSON.parse(new TextDecoder().decode(files["index.json"]));
  for (const item of selected) {
    assert.deepEqual(index.origins[item.name], item.quality.origin);
    assert.equal(index.catalogStatus[item.name], item.quality.status);
  }
  assert.match(credits[0].credit, /Google LLC/);
  assert.match(credits[1].credit, /Poly Haven/);
  assert.equal(ids({ q: "google scanned objects" }).length, 850);
  assert.equal(ids({ q: "poly haven" }).length, 150);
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
  assert.equal(index.objects.length, 47);
  assert.equal(
    files["LICENSE-CONTENT.txt"].length,
    readFileSync("../LICENSE-CONTENT").length,
  );
  assert.equal(Object.keys(files).length, 98);
  const layout = JSON.parse(
    new TextDecoder().decode(files["layouts/neighborhood_market.json"]),
  );
  assert.equal(layout.instances.length, 167);
  assert.deepEqual(
    index.environments.neighborhood_market.access,
    layout.access,
  );
  assert.equal(layout.access.target, "drink_chiller");
  assert.deepEqual(progress.at(-1), [48, 48]);
  assert.deepEqual(index.sets.neighborhood_market, layout.instances);
  assert.deepEqual(index.environments.neighborhood_market.robots, []);
  assert.deepEqual(index.environments.neighborhood_market.availableRobots, [
    "inventory_scan_robot",
  ]);
  assert.equal(index.units, "metres, radians");
  assert(index.coordinates.startsWith("Z up"));
  const original = decodeAsset(packet("corn_flakes"), selected[1]);
  assert.deepEqual(files["objects/corn_flakes.glb"], original.glb);
  assert.deepEqual(files["objects/corn_flakes.ggg"], original.placed);
  const source = unzipSync(read("environments.zip"), {
    filter: ({ name }) => name.endsWith(".ggg"),
  });
  for (const key of index.objects) {
    const path = "objects/" + key + ".ggg";
    assert.deepEqual(files[path], source[path], key);
  }
  controller.abort();
  await assert.rejects(
    collect(catalog, selected, controller.signal, () => {}),
    { name: "AbortError" },
  );
});

test("comparison offers another model of the selected type within the current catalog scope", () => {
  const current = selectedModels(catalog, "cortado_mug");
  assert.equal(comparisonGroup(catalog, current, "mug"), "mug");
  assert.equal(comparisonGroup(catalog, current, "unknown"), undefined);
  assert.equal(comparisonGroup(catalog, current), undefined);
  const type = "breakfast_cereal";
  const all = objectModels(type).map((id) => catalog.byName.get(id));
  const active = all.filter((item) => item.quality.status === "active");
  assert(active.length > 4 && active.length < all.length);
  assert.equal(comparisonGroup(catalog, active, type), undefined);
  assert.equal(comparisonGroup(catalog, active, type, "all"), type);
  assert.equal(comparisonGroup(catalog, all, type, "all"), undefined);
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

test("the room camera follows an individual load, never an arbitrary robot or a second copy", () => {
  for (const [name, target] of Object.entries({
    turning_cell: "flanged_bronze_bushing",
    music_studio: "stage_piano",
    espresso_bar: "cortado_mug",
    tomato_greenhouse: "vine_tomato",
    gripper_lab: "grip_coupon",
    tote_transfer: "line_tote",
    delivery_warehouse: undefined,
    studio_lounge: undefined,
  })) {
    const item = byName.get(name);
    assert.equal(
      roomTarget(item, decodeAsset(packet(name), { ...item, robot: "preset" }))
        ?.name,
      target,
    );
  }
});

test("turned parts preserve the through hole in Python and standalone downloads", () => {
  const stock = search({ category: "hardware", family: "turned_parts" });
  assert.equal(stock.length, 4);
  for (const item of stock) {
    assert(pythonCode(item).includes('fidelity="L1"'));
    const asset = decodeAsset(packet(item.name), item);
    assert(asset.native.length > 0);
  }
});

test("hands have their own shelf, pose data and wrist placement examples", () => {
  const hands = ids({ category: "hands" });
  assert(hands.includes("internal_bore_gripper"));
  assert.deepEqual(hands, ids({ family: "robot_hands" }));
  assert(
    hands.includes("dexterous_left_hand") &&
      hands.includes("dexterous_right_hand"),
  );
  for (const query of ["robot hands", "robohand", "end effector"])
    assert.deepEqual(new Set(ids({ q: query })), new Set(hands));
  for (const name of hands) {
    const item = byName.get(name);
    const asset = decodeAsset(packet(name), item);
    const rig = asset.rig;
    assert.equal(item.motion, "articulated");
    assert.equal(rig.sites.mount.link, "base");
    assert(Object.values(rig.sites).some((site) => site.link !== "base"));
    assert(pythonCode(item, rig).includes('hand.site_frames()["mount"]'));
  }
});

test("arm and wrist selections preserve hand poses without duplicating the inventory", () => {
  const hands = ids({ category: "hands" });
  const options = (model) => variants(model, models, catalog.mounts);
  const arms = Object.keys(catalog.mounts);
  const alt = new Set(catalog.configurations.map((m) => m.name));
  assert.equal(alt.size, arms.length * (hands.length - 1));
  assert.equal(arms.length, 2);
  assert.deepEqual(
    new Set(search({ section: "saved" }, alt).map((m) => m.name)),
    alt,
  );
  assert(!ids({ family: "robot_arms" }).some((id) => alt.has(id)));
  const configurable = new Set(ids({ feature: "configurable" }));
  for (const hand of hands) {
    const standalone = byName.get(hand);
    const source = packet(hand).rig;
    assert(configurable.has(hand));
    const targets = options(standalone)[0].choices.map((c) => c.name);
    assert(targets.includes(hand));
    for (const arm of arms) {
      assert(configurable.has(arm));
      const key = catalog.mounts[arm][hand];
      const item = byName.get(key);
      assert(targets.includes(key));
      assert.deepEqual(item.mount, { arm, hand });
      const [wrist, tools] = options(item);
      assert.deepEqual(wrist.choices, options(standalone)[0].choices);
      assert.deepEqual(
        new Set(tools.choices.map((c) => c.name)),
        new Set(Object.values(catalog.mounts[arm])),
      );
      const asset = decodeAsset(packet(key), item);
      assert.equal(asset.rig.name, key);
      assert(asset.urdf.length > 0);
      assert(pythonCode(item, asset.rig).includes('hand="' + hand + '"'));
      assert.deepEqual(
        Object.keys(asset.rig.samples),
        Object.keys(source.samples),
      );
      for (const [key, pose] of Object.entries(source.poses))
        assert.deepEqual(asset.rig.poses[key], pose);
      checkPreview(read(key + ".webp"), "model", key);
    }
  }
});

test("robot discovery includes families, arm aliases and the deployed units in each room", () => {
  const rooms = search({ section: "environments" });
  const robots = search({ category: "robots" });
  assert.equal(robots.length, 35);
  assert.deepEqual(
    robots.slice(0, 2).map((item) => item.name),
    ["rg_mobile_duo", "mobile_panda"],
  );
  assert.deepEqual(ids({ q: "robodog" }), ["robot_dog"]);
  assert.deepEqual(ids({ q: "six legged" }), ["survey_hexapod"]);
  assert.deepEqual(ids({ q: "submersible" }), ["inspection_rov"]);
  const onWheels = ids({ q: "robot on wheels" });
  assert.equal(onWheels.length, 18);
  assert.deepEqual(onWheels.slice(0, 3), [
    "rg_mobile_duo",
    "mobile_panda",
    "shelf_picker_robot",
  ]);
  assert(onWheels.includes("clinic_courier_robot"));
  assert.deepEqual(ids({ section: "environments", q: "mobile panda" }).sort(), [
    "corner_kitchen",
    "galley_kitchen",
    "home_kitchen",
  ]);
  assert.deepEqual(ids({ q: "humanoid on wheels" }), ["wheeled_humanoid"]);
  assert.deepEqual(ids({ q: "biped" }), ["humanoid_robot"]);
  assert.deepEqual(ids({ section: "environments", q: "pianist" }), [
    "music_studio",
  ]);
  assert(ids({ category: "leisure" }).includes("stage_piano"));
  assert(ids({ category: "electronics" }).includes("audio_patchbay"));
  assert.deepEqual(
    new Set(robots.map((r) => r.name)),
    new Set(rooms.flatMap((r) => r.robots)),
  );
  assert(
    !robots.some((r) =>
      ["robot_accessories", "robot_docks"].includes(r.family),
    ),
  );
  const arms = search({ family: "robot_arms" }).map((i) => i.name);
  assert(arms.length >= 11);
  assert.deepEqual(ids({ q: "rrp" }), ["polar_loading_robot"]);
  assert.deepEqual(
    new Set(ids({ q: "purrpingla" })),
    new Set(["ikea_40609406", "ikea_20614239"]),
  );
  assert(ids({ category: "machinery" }).includes("independent_lathe_chuck"));
  assert(ids({ category: "tools" }).includes("toolholder_rack"));
  for (const q of ["roboarm", "roboarms", "robot arm", "arm"]) {
    assert.deepEqual(new Set(ids({ q }).slice(0, arms.length)), new Set(arms));
  }
  for (const id of [
    "robot_dog",
    "rg_mobile_duo",
    "shelf_picker_robot",
    "inspection_drone",
    "survey_hexapod",
    "inspection_crawler",
    "inspection_rov",
    "humanoid_robot",
    ...arms,
  ])
    assert(
      robots.some((m) => m.name === id),
      id,
    );
  assert(
    ids({ section: "environments", q: "robodog" }).includes("studio_lounge"),
  );
  for (const room of rooms) {
    assert(room.description?.length);
    assert(room.access.task.length);
    assert(room.access.width >= 1.1);
    assert(room.access.path.length >= 2);
    assert(room.footprints[room.access.target]);
    assert.equal(Object.keys(room.footprints)[0], room.parts[0]);
    assert.equal(
      room.robots.length,
      room.name === "delivery_warehouse" ? 2 : 1,
    );
    assert.deepEqual(
      room.robots,
      room.parts.filter((id) => {
        const item = byName.get(id);
        return (
          category(item) === "robots" &&
          !["robot_accessories", "robot_docks"].includes(item.family)
        );
      }),
    );
  }
});

test("robot packs keep the source URDF, calibrated poses and moving member names", async (t) => {
  t.mock.method(
    globalThis,
    "fetch",
    async (path) => new Response(readFileSync("public" + path)),
  );
  const files = unzipSync(
    await collect(
      catalog,
      [
        { ...byName.get("studio_apartment"), robot: "preset" },
        byName.get("delta_picker_robot"),
        { ...byName.get("espresso_bar"), robot: "preset" },
        byName.get("polar_loading_robot_with_precision_tweezers"),
      ],
      new AbortController().signal,
      () => {},
    ),
  );
  const source = unzipSync(read("robots-" + catalog.version + ".zip"));
  for (const id of [
    "rg_mobile_duo",
    "delta_picker_robot",
    "panda_arm",
    "polar_loading_robot_with_precision_tweezers",
  ]) {
    const model = byName.get(id);
    const asset = decodeAsset(packet(id), model);
    assert.equal(model.motion, "articulated");
    assert.equal(asset.rig.name, id);
    assert(asset.rig.joints.length > 0);
    assert(Object.keys(asset.rig.poses).length);
    const urdf = "robots/" + id + ".urdf",
      rig = "robots/" + id + ".rig.json";
    assert.deepEqual(files[urdf], source[urdf]);
    assert.deepEqual(
      JSON.parse(Buffer.from(files[rig])),
      JSON.parse(Buffer.from(source[rig])),
    );
  }
  assert.deepEqual(
    files["robots/source/mobile_dual_arm.urdf"],
    source["source/mobile_dual_arm.urdf"],
  );
  assert.deepEqual(
    files["robots/source/NOTICE.txt"],
    source["source/mobile_dual_arm.NOTICE.txt"],
  );
  for (const name of ["panda.NOTICE.txt", "panda.json"]) {
    assert(files["robots/source/" + name]?.length);
    assert.deepEqual(files["robots/source/" + name], source["source/" + name]);
  }
  assert(files["LICENSE.txt"].length > 0);
});

test("Studio refuses thumbnail-size or damaged previews", () => {
  const model = read("rg_mobile_duo.webp");
  const room = read("studio_apartment.webp");
  assert.throws(() => checkPreview(undefined, "model", "missing"), /Missing/);
  assert.throws(
    () => checkPreview(room.subarray(0, -1), "environment", "truncated"),
    /corrupt/,
  );
  assert.throws(
    () => checkPreview(model, "environment", "wrong layout"),
    /resolution/,
  );
  // Simulate the tiny WebP used by the offline HTML catalog.
  const thumb = Buffer.from(model);
  thumb.write("VP8X", 12, "ascii");
  thumb.writeUIntLE(144 - 1, 24, 3);
  thumb.writeUIntLE(112 - 1, 27, 3);
  assert.throws(() => checkPreview(thumb, "model", "thumbnail"), /resolution/);
});

test("retail search and downloads include the new packaging", () => {
  const pack = catalog.downloads.find(({ id }) => id === "retail");
  const files = unzipSync(read(pack.file));
  const { models } = JSON.parse(Buffer.from(files["index.json"]));
  assert.equal(models.length, 356);
  assert.deepEqual(
    ids({ q: "retail expansion" }).sort(),
    models.map((m) => m.name).sort(),
  );
  const mustard = ids({ q: "mustard squeeze bottle" });
  assert(mustard.includes("mustard_squeeze_bottle"));
  assert(mustard.includes("oval_mustard_squeeze_bottle"));
  assert.equal(mustard.length, 4);
  assert(
    mustard.every((name) =>
      ["bottles", "packaged_groceries"].includes(byName.get(name).family),
    ),
  );
  const french = ids({ q: "frenchs mustard" });
  assert.equal(french.length, 6);
  assert(french.includes("mustard_squeeze_bottle"));
  assert(
    french.every((name) => /mustard/i.test(byName.get(name).product.name)),
  );
  assert.deepEqual(ids({ q: "Cafe Bustelo" }), ["coffee_can"]);
  for (const { name, family, product } of models) {
    assert.deepEqual(byName.get(name).product, product);
    assert(ids({ q: product.name }).includes(name), name);
    assert.equal(new URL(product.source).protocol, "https:");
    assert.deepEqual(
      read(name + ".webp"),
      Buffer.from(files["previews/" + name + ".webp"]),
    );
    checkNative(name, files[family + "/" + name + ".ggg"]);
  }
});

test("Every preset reports the scope of its evidence and model estimates", () => {
  const pack = catalog.downloads.find(({ id }) => id === "quality");
  const audit = JSON.parse(
    new TextDecoder().decode(unzipSync(read(pack.file))["quality.json"]),
  );
  assert.equal(
    Object.keys(audit.items).length +
      construction.size +
      props.size +
      imports.size,
    models.length,
  );
  // Check the published evidence independently of reviews and measured fit.
  const statuses = JSON.parse(
    readFileSync("../src/roboassets/data/catalog_status.json", "utf8"),
  );
  const reviews = JSON.parse(
    readFileSync("../src/roboassets/data/active_reviews.json", "utf8"),
  );
  for (const model of models) {
    const { status, review, fit, ...evidence } = model.quality;
    assert.equal(Boolean(fit), Object.hasOwn(audit.items, model.name));
    if (imports.has(model.name)) {
      assert.deepEqual(model, imports.get(model.name));
      continue;
    }
    const part = construction.get(model.name) ?? props.get(model.name);
    if (part) {
      assert.equal(status, props.has(model.name) ? "props" : "construction");
      assert.equal(evidence.origin.creator, part.creator);
      assert.equal(evidence.grade, "Q0");
      assert.equal(model.title, part.title);
      assert.equal(evidence.mass, part.mass * 1000);
      continue;
    }
    assert.deepEqual(evidence, audit.items[model.name], model.name);
    assert.equal(status, statuses[model.name], model.name);
    assert.equal(review, reviews[model.name], model.name);
    assert.equal(model.quality.grade, model.product ? "Q1" : "Q0");
  }
  assert(ids({ q: "Q1 Maille" }).includes("mustard_jar_90mm"));
  assert(ids({ q: "Q0" }).includes("cabover_drop_side"));
  assert(ids({ q: "related Isuzu" }).includes("cabover_drop_side"));
  assert(!ids({ q: "Isuzu" }).includes("cabover_drop_side"));
  const missing = ids({ q: "unsourced" });
  assert(missing.includes("anvil_to_tower"));
  assert(missing.every((n) => !byName.get(n).quality.references.length));
  assert.equal(
    byName.get("mustard_jar_62mm").quality.references[0].scope,
    "default size",
  );
});

test("collections partition presets while preserving exact ID access and package choices", () => {
  const products = search({ collection: "products" });
  assert.equal(products.length, 6172);
  assert.equal(
    new Set(products.map((m) => m.quality.product_variants[0])).size,
    products.length,
  );
  assert(products.every((m) => m.product && m.quality.grade === "Q1"));
  assert.equal(ids({ collection: "simulation" }).length, 15607);
  assert.equal(ids({ collection: "parametric" }).length, 3448);
  for (const [id, collection] of [
    ["mustard_jar_90mm", "parametric"],
    ["microwave", "simulation"],
    ["bench_blender", "simulation"],
  ]) {
    const item = byName.get(id);
    assert(item.product);
    assert.equal(item.quality.collection, collection);
    assert(ids({ collection, q: id }).includes(id));
  }
  for (const collection of ["products", "parametric", "simulation"]) {
    const route = { collection, q: "search", page: 2 };
    assert.deepEqual(readRoute(href(route).slice(1)), route);
    const result = search({ collection });
    assert(result.every((m) => m.quality.collection === collection));
    const members = new Set(
      result.flatMap((m) =>
        collection === "products"
          ? m.quality.product_variants
          : (catalog.widths.get(m.name) ?? [m])
              .filter((i) => i.quality.collection === collection)
              .map((i) => i.name),
      ),
    );
    assert.deepEqual(
      members,
      new Set(
        models
          .filter((m) => m.quality.collection === collection)
          .map((m) => m.name),
      ),
    );
  }
  assert.equal(readRoute("?collection=unknown").collection, undefined);
  assert.equal(
    readRoute("?section=saved&collection=products").collection,
    undefined,
  );
  assert.deepEqual(
    ids({ collection: "products", family: "beverage_packs", q: "Canada Dry" }),
    ["ginger_ale"],
  );
  assert.deepEqual(ids({ collection: "products", q: "ketchup" }), [
    "ketchup",
    "oval_ketchup_squeeze_bottle",
    "pbr_french_s_tomato_ketchup_squeeze_bottle_20_0_oz",
  ]);
  assert(
    ids({ collection: "parametric", q: "cabover" }).includes(
      "cabover_drop_side",
    ),
  );
  assert(
    ids({ collection: "simulation", q: "anvil_to_tower" }).includes(
      "anvil_to_tower",
    ),
  );
  assert.deepEqual(ids({ collection: "products", q: "mustard_jar_62mm" }), []);
  assert.deepEqual(ids({ collection: "products", q: "mustard_jar_77mm" }), []);
  assert.deepEqual(ids({ collection: "parametric", q: "mustard_jar_62mm" }), [
    "mustard_jar_62mm",
  ]);
  for (const q of ["Nalgene 500 mL", "Nalgene 500ml"]) {
    const bottles = search({ collection: "products", q });
    assert.equal(bottles.length, 3);
    assert(
      bottles.every(
        (m) =>
          m.quality.specification.capacity_ml === 500 && category(m) === "care",
      ),
    );
  }
});

test("consumer products appear by name and category", () => {
  const matches = ids({ collection: "products", q: "everyday products" });
  assert(
    matches.includes("pbr_alaffia_everyday_coconut_body_wash_purely_coconut"),
  );
  const added = search({ collection: "products", q: "consumer218" });
  assert(added.every((item) => matches.includes(item.name)));
  assert.equal(added.length, 218);
  const consumer = JSON.parse(
    readFileSync("../src/roboassets/data/consumer.json"),
  );
  assert.deepEqual(
    new Set(added.map((item) => item.name)),
    new Set(consumer.flatMap((group) => group.rows.map(([name]) => name))),
  );
  assert.equal(new Set(added.map((item) => item.family)).size, 28);
  for (const [q, section, name] of [
    ["Exodia", "electronics", "exodia_usb_drive"],
    ["Duncan Imperial", "leisure", "imperial_yo_yo"],
    ["140DLH", "hardware", "master_lock_140dlh"],
    ["Cheerios", "groceries", "cheerios_box"],
    ["OXO pizza", "kitchen", "pizza_wheel"],
  ]) {
    assert(
      ids({ q, collection: "products", category: section }).includes(name),
    );
  }
});

test("produce for sorting has two opposing grasps in the Studio download", () => {
  const produce = search({
    collection: "products",
    family: "produce",
    action: "sort",
  });
  assert.equal(produce.length, 16);
  for (const item of produce) {
    assert.equal(category(item), "groceries");
    const { model } = decodeAsset(packet(item.name), item);
    const [left, right] = interactionPoints(model);
    assert.deepEqual(left.actions, ["grasp"]);
    assert.deepEqual(right.actions, ["grasp"]);
    const span = right.position[0] - left.position[0];
    assert(Math.abs(1000 * span - item.size[0]) < 1e-6, item.name);
  }
});

test("Latest orders every matching design by publication batch", () => {
  for (const filters of [
    {},
    { collection: "products" },
    { motion: "free", q: "bottle" },
    { family: "produce", max: "60" },
  ]) {
    const route = { ...filters, sort: "latest" };
    assert.deepEqual(readRoute(href(route).slice(1)), route);
    const featured = catalog.search(filters, new Set());
    const latest = catalog.search(route, new Set());
    assert.equal(latest.total, featured.total);
    assert.deepEqual(latest.counts, featured.counts);
    assert.deepEqual(new Set(latest.result), new Set(featured.result));
    const batches = latest.result.map((item) => item.quality.added_batch);
    assert(batches.every(Number.isInteger));
    assert.deepEqual(
      batches,
      [...batches].sort((a, b) => b - a),
    );
  }
  const ordered = ids({ sort: "latest" });
  for (const [recent, earlier] of [
    ["classic_chef_knife", "granny_smith"],
    ["radish", "egg"],
    ["egg", "mobile_panda"],
    ["mobile_panda", "cheerios_box"],
    ["cheerios_box", "cup"],
  ]) {
    assert(ordered.includes(recent) && ordered.includes(earlier));
    assert(ordered.indexOf(recent) < ordered.indexOf(earlier));
  }
  assert.deepEqual(readRoute("?added=latest"), { sort: "latest" });
  assert.deepEqual(readRoute("?section=sets&sort=latest"), { section: "sets" });
});

for (const [batch, offset, count, includes] of [
  ["operate 2000", 0, 2000, (id) => operatePacks.includes(id)],
  ["craft 2000", 2000, 2000, (id) => craftPacks.includes(id)],
  ["habitat 2000", 4000, 2000, (id) => habitatPacks.includes(id)],
  ["living 2000", 6000, 2000, (id) => livingPacks.includes(id)],
  ["originals 1000", 8000, 1000, (id) => originalPacks.includes(id)],
  ["object library", 9000, 1000, (id) => capturePacks.includes(id)],
  ["daily 1000", 10000, 1000, (id) => dailyPacks.includes(id)],
  ["ikea assortment", 11000, 2390, (id) => id.startsWith("ikea")],
])
  test(`${batch} resolves every model and archive in Latest order`, () => {
    const latest = releaseOrder().slice(offset, offset + count);
    assert.deepEqual(new Set(latest), new Set(ids({ q: batch })));
    const names = new Set();
    for (const pack of catalog.downloads.filter((p) => includes(p.id))) {
      const files = unzipSync(read(pack.file));
      const { models } = JSON.parse(Buffer.from(files["index.json"]));
      assert.equal(
        models.length,
        originalPacks.includes(pack.id) ||
          livingPacks.includes(pack.id) ||
          habitatPacks.includes(pack.id) ||
          craftPacks.includes(pack.id) ||
          operatePacks.includes(pack.id)
          ? 100
          : capturePacks.includes(pack.id)
            ? 50
            : pack.id === "ikea12"
              ? 190
              : pack.id.endsWith("160")
                ? 160
                : 200,
      );
      for (const { name, family } of models) {
        const item = byName.get(name);
        assert.equal(item.supplement, pack.id);
        assert(!names.has(name));
        names.add(name);
        assert(
          Buffer.from(decodeAsset(packet(name), item).glb).equals(
            files[family + "/" + name + ".glb"],
          ),
        );
        checkNative(name, files[family + "/" + name + ".ggg"]);
        assert(
          read(name + ".webp").equals(files["previews/" + name + ".webp"]),
        );
      }
    }
    assert.deepEqual(names, new Set(latest));
  });

test("textured models carry their material maps in the Studio GLB", () => {
  const goods = search({ q: "textured pbr", collection: "products" });
  assert.equal(goods.length, 4613);
  for (const name of [
    "cheese_plane",
    "oxo_y_peeler",
    "pizza_wheel",
    "ikea_20578260",
    "pbr_havstulpan_pizza_cutter",
  ])
    assert(goods.some((item) => item.name === name));
  assert.equal(new Set(goods.map(category)).size, 9);
  for (const item of goods) {
    const { glb } = decodeAsset(packet(item.name), item);
    const bytes = Buffer.from(glb);
    const end = 20 + bytes.readUInt32LE(12);
    const data = JSON.parse(bytes.subarray(20, end));
    assert(data.images.every((im) => Number.isInteger(im.bufferView)));
    assert(
      data.materials.some(
        (m) =>
          m.normalTexture &&
          m.pbrMetallicRoughness.baseColorTexture &&
          m.pbrMetallicRoughness.metallicRoughnessTexture,
      ),
      item.name,
    );
  }
});

for (const id of [
  "access200",
  "motion200",
  "objects200",
  "spaces200",
  "home200",
  "studio200",
])
  test(`${id} contains eight groups of 25 distinct download pairs`, () => {
    const pack = catalog.downloads.find((pack) => pack.id === id);
    const files = unzipSync(read(pack.file));
    const { models } = JSON.parse(Buffer.from(files["index.json"]));
    assert.equal(models.length, 200);
    const found = search({ q: id, collection: "products" });
    assert.deepEqual(
      found.map((item) => item.name).sort(),
      models.map((item) => item.name).sort(),
    );
    if (id !== "studio200") {
      const start =
        13390 +
        200 *
          [
            "access200",
            "motion200",
            "objects200",
            "spaces200",
            "home200",
          ].indexOf(id);
      assert.deepEqual(
        new Set(releaseOrder().slice(start, start + 200)),
        new Set(found.map((item) => item.name)),
      );
    }
    const groupBy = id !== "studio200" ? (item) => item.family : category;
    const groups = new Set(found.map(groupBy));
    assert.equal(groups.size, 8);
    for (const group of groups)
      assert.equal(
        found.filter((item) => groupBy(item) === group).length,
        25,
        group,
      );
    for (const { name, family } of models) {
      const { glb } = decodeAsset(packet(name), byName.get(name));
      assert(
        Buffer.from(glb).equals(files[family + "/" + name + ".glb"]),
        name,
      );
      checkNative(name, files[family + "/" + name + ".ggg"]);
      assert(
        read(name + ".webp").equals(files["previews/" + name + ".webp"]),
        name,
      );
    }
  });

test("all ten refrigerators have animated kitchen models and searchable controls", () => {
  const cold = ids({
    category: "kitchen",
    family: "refrigerators",
    q: "fridge",
  });
  assert.equal(cold.length, 10);
  assert.equal(ids({ family: "refrigerators", q: "left handle" }).length, 4);
  assert.equal(ids({ family: "refrigerators", q: "right handle" }).length, 2);
  assert.equal(ids({ family: "refrigerators", q: "paired handles" }).length, 4);
  assert(cold.includes("refrigerator_column"));
  for (const id of cold) assert(packet(id).joints.length);
  assert.deepEqual(
    packet("refrigerator_multi_zone").joints.map((j) => j.name),
    ["door", "door_right", "drawer_0", "drawer_1"],
  );
});

test("the active catalog excludes held IDs in search, Latest, width lookup and categories", () => {
  const active = new Set(
    readFileSync("../docs/reviews/active-ids.txt", "utf8").trim().split("\n"),
  );
  const browse = (route = {}) => catalog.search(route, new Set());
  const initial = browse();
  assert.equal(initial.total, 9463);
  assert.equal(catalog.filters.family.length, 465);
  assert.deepEqual(new Set(initial.result.map((m) => m.name)), active);
  assert.equal(
    Object.values(initial.counts).reduce((a, b) => a + b, 0),
    active.size,
  );
  assert.deepEqual(
    browse({ q: "sewing desk" }).result.map((m) => m.name),
    ["sewing_desk"],
  );
  assert.equal(browse({ family: "sewing_desks" }).total, 0);
  assert.equal(browse({ q: "zoom_lens_52mm" }).total, 0);
  for (const sort of ["latest", "small", "large", "name"]) {
    const { result } = browse({ sort });
    assert.equal(result.length, active.size);
    assert(result.every((m) => m.quality.status === "active"));
  }
  assert.equal(browse({ reuse: "archive" }).total, 15759);
  assert.equal(browse({ reuse: "exclude" }).total, 13291);
  assert.equal(browse(readRoute("?reuse=strict")).total, active.size);
  assert.equal(browse(readRoute("?reuse=unknown")).total, active.size);
  const desk = "spool_tree_supply_sewing_desk";
  assert.equal(byName.get(desk).quality.status, "furnished");
  assert.deepEqual(ids({ reuse: "furnished", q: desk }), [desk]);
  assert.deepEqual(
    catalog
      .search({ section: "saved" }, new Set([desk]))
      .result.map((m) => m.name),
    [desk],
  );
});

test("every published preset has one status and widths inherit their design status", () => {
  const groups = {
    imported: 12,
    construction: 2400,
    props: 2025,
    grid: 7700,
    furnished: 401,
    modular: 2940,
    review: 123,
    photo: 0,
    preview: 43,
    grasp: 115,
  };
  const statuses = JSON.parse(
    readFileSync("../src/roboassets/data/catalog_status.json", "utf8"),
  );
  const seen = new Set(catalog.search({}, new Set()).result.map((m) => m.name));
  // The Active card includes all ten historical head lines.
  for (const model of catalog.designs.filter((m) => m.family === "mallets")) {
    assert.equal(model.quality.status, "active");
    seen.add(model.name);
  }
  for (const [reuse, count] of Object.entries(groups)) {
    const route = readRoute(href({ reuse, sort: "latest" }).slice(1));
    assert.equal(route.reuse, reuse);
    const results = search(route);
    assert.equal(results.length, count);
    for (const m of results) {
      assert(!seen.has(m.name), m.name);
      seen.add(m.name);
      if (reuse === "grid")
        assert(m.quality.added_batch >= 36 && m.quality.added_batch <= 40);
      if (reuse === "modular") assert(m.components.length);
    }
  }
  assert.deepEqual(seen, new Set(ids({ reuse: "all" })));
  for (const m of models) {
    assert.equal(
      m.quality.status,
      imports.has(m.name)
        ? "imported"
        : props.has(m.name)
          ? "props"
          : construction.has(m.name)
            ? "construction"
            : statuses[m.name],
      m.name,
    );
    const line = catalog.widths.get(m.name);
    if (line) assert.equal(line[0].quality.status, m.quality.status, m.name);
  }
});

test("all IKEA products appear in the active catalog with review metadata", () => {
  const browse = (route) => catalog.search(route, new Set()).result;
  const rows = browse({ q: "ikea", sort: "latest" });
  assert.equal(rows.length, 3500);
  assert.equal(browse({ q: "ikea assortment" }).length, 2390);
  assert.equal(browse({ q: "ikea", reuse: "archive" }).length, 0);
  assert.equal(browse({ q: "ikea", category: "furniture" }).length, 1068);
  const reviews = JSON.parse(
    readFileSync("../src/roboassets/data/active_reviews.json", "utf8"),
  );
  assert.deepEqual(
    Object.fromEntries(
      models
        .filter((model) => model.quality?.review)
        .map((model) => [model.name, model.quality.review]),
    ),
    reviews,
  );
  for (const item of rows) {
    assert.equal(item.quality.status, "active");
    assert.equal(item.quality.review, reviews[item.name]);
  }
});

test("Workbench originals lead Latest and each has its own model and native download", () => {
  const names = [];
  for (const pack of catalog.downloads.filter((p) =>
    p.id.startsWith("workbench"),
  )) {
    const files = unzipSync(read(pack.file));
    const { models, volume = "workbench" } = JSON.parse(
      Buffer.from(files["index.json"]),
    );
    assert.equal(pack.id, volume);
    assert.equal(pack.count, models.length);
    assert.equal(pack.cover, models[0].name);
    names.push(...models.map((m) => m.name));
    for (const { name, family } of models) {
      const item = byName.get(name);
      assert.equal(item.quality.origin.kind, "created");
      assert.equal(item.quality.definition, "workbench.py");
      const asset = decodeAsset(packet(name), item);
      const stem = family + "/" + name;
      assert.deepEqual(
        Buffer.from(files[stem + ".glb"]),
        Buffer.from(asset.glb),
      );
      assert.deepEqual(
        Buffer.from(files[stem + ".ggg"]),
        Buffer.from(packet(name).native, "base64"),
      );
      assert.deepEqual(
        Buffer.from(files["previews/" + name + ".webp"]),
        read(name + ".webp"),
      );
    }
  }
  const active = catalog.search({ sort: "latest" }, new Set()).result;
  assert(names.length);
  assert.equal(new Set(names).size, names.length);
  assert.deepEqual(
    new Set(active.slice(0, names.length).map((i) => i.name)),
    new Set(names),
  );
  assert.deepEqual(
    new Set(
      catalog.models
        .filter((i) => i.supplement === "workbench")
        .map((i) => i.name),
    ),
    new Set(names),
  );
});

test("kitchen downloads retain cookware, installed cabinet hardware and fridge controls", async (t) => {
  t.mock.method(
    globalThis,
    "fetch",
    async (path) => new Response(readFileSync("public" + path)),
  );
  const original = unzipSync(read("environments.zip"), {
    filter: ({ name }) =>
      name.startsWith("objects/cabinet_") || name.startsWith("objects/pbr_"),
  });
  const rooms = ["home_kitchen", "galley_kitchen", "corner_kitchen"].map(
    (name) => byName.get(name),
  );
  const files = unzipSync(
    await collect(catalog, rooms, new AbortController().signal, () => {}),
  );
  const index = JSON.parse(new TextDecoder().decode(files["index.json"]));
  const fridges = new Set();
  for (const room of rooms) {
    const data = decodeAsset(packet(room.name), room);
    const controls = data.roomViews.map((v) => v.title);
    for (const title of ["Open refrigerator", "Open freezer", "Open cabinets"])
      assert(controls.includes(title));
    const rows = index.sets[room.name];
    for (const id of [
      "pbr_frying_pan",
      "pbr_hemlagad_saucepan",
      "pbr_cast_iron_skillet",
      "pbr_enameled_dutch_oven",
      "pbr_steel_wok",
    ]) {
      assert(
        rows.some((p) => p.asset === id),
        room.name + " " + id,
      );
      assert(files[`objects/${id}.glb`]?.length);
      const path = `objects/${id}.ggg`;
      assert(original[path]?.length);
      assert.deepEqual(files[path], original[path]);
    }
    const cabinets = rows.filter((p) => p.asset === "cabinet");
    assert.deepEqual(
      new Set(cabinets.map((p) => p.options.hinge)),
      new Set(["left", "right"]),
    );
    for (const p of cabinets) {
      assert.equal(p.options.pull_height, 0.694);
      for (const ext of ["glb", "ggg"]) {
        const path = "objects/" + p.object + "." + ext;
        assert(files[path]?.length);
        assert.deepEqual(files[path], original[path]);
      }
    }
    const fridge = rows.find((p) => p.name === "refrigerator");
    fridges.add(fridge.asset);
    assert(files["objects/" + fridge.asset + ".ggg"]?.length);
  }
  assert.deepEqual(
    fridges,
    new Set([
      "refrigerator_top_freezer",
      "refrigerator_french_door",
      "refrigerator_panel_ready",
    ]),
  );
});

test("object types span families without merging designs or admitting lookalikes", () => {
  const route = readRoute("?object=dish_sponge");
  assert.equal(href(route), "/?object=dish_sponge");
  assert(catalog.filters.object.includes("computer_mouse"));
  const scan = "scan_big_o_sponges_assorted_cellulose_12_pack";
  assert.deepEqual(ids(route).sort(), ["pbr_svampig_sponge", scan, "sponge"]);
  assert.deepEqual(ids({ ...route, material: "cellulose" }), [scan]);
  assert.deepEqual(ids({ object: "tomato", reuse: "active" }).sort(), [
    "salad_tomato",
    "tomato",
  ]);
  assert(
    !ids({ object: "computer_mouse" }).includes(
      "scan_razer_goliathus_control_edition_small_soft_gaming_mouse_mat",
    ),
  );
  assert.deepEqual(ids({ object: "stapler", reuse: "active" }).sort(), [
    "desktop_stapler",
    "tot_mini_stapler",
  ]);
  assert(
    ids({ object: "stapler", reuse: "all" }).includes("prop_vintage_stapler"),
  );
  const cans = ids({ object: "soda_can" });
  assert.equal(cans.filter((id) => !props.has(id)).length, 18);
  assert(cans.includes("prop_pop_c5f1f578"));
  const sodas = ids({ object: "soda_bottle" });
  assert(sodas.includes("cola_bottle") && sodas.includes("ginger_ale_bottle"));
  assert.equal(sodas.length, 12);
  assert.equal(
    ids({ q: "crown-cap bottle", object: "soda_bottle" }).length,
    10,
  );
  assert(!ids({ object: "soda_can" }).some((id) => id.includes("graza")));
  assert(
    ids({ q: "capsule box", object: "coffee_pods" }).includes(
      "pbr_peets_french_roast_coffee_capsules",
    ),
  );
});

test("every bundled model has one type and supplemental matches remain catalog only", () => {
  const types = new Set(models.map((m) => objectType(m.name)));
  assert(!types.has(undefined));
  const named = [...types].flatMap((key) => objectModels(key));
  assert.equal(named.length, new Set(named).size);
  assert.deepEqual(new Set(named), new Set(models.map((m) => m.name)));
  for (const id of [...props.keys(), ...imports.keys(), ...construction.keys()])
    assert(catalogOnly(id), id);
  const ladle = "robocasa_lightwheel_wooden_spoon_woodenspoon008";
  assert.deepEqual(ids({ source: "lightwheel", object: "soup_ladle" }), [
    ladle,
  ]);
  assert(!ids({ object: "spoon" }).includes(ladle));
  const tomatoes = ids({ object: "tomato", source: "objaverse" });
  assert.equal(tomatoes.length, 2);
  assert(tomatoes.every((id) => id.startsWith("prop_tomato_")));
  assert.deepEqual(
    ids({ object: "tomato", reuse: "extended" }).sort(),
    tomatoes.sort(),
  );
  assert(ids({ object: "construction_wheel", source: "ldraw" }).length > 10);
  assert(!ids({ object: "wheel" }).some((id) => id.startsWith("ldraw_")));
  assert(objectModels("miniature_utensil").every((id) => construction.has(id)));
});

test("corrected prop labels preserve source credit and exact ID links", () => {
  const apple = "prop_tomato_c8e19be6";
  assert.equal(itemTitle(byName.get(apple)), "Bitten apple · Jake Carvey");
  assert.equal(byName.get(apple).title, props.get(apple).title);
  assert.deepEqual(ids({ q: apple }), [apple]);
  assert(!ids({ q: "tomato" }).includes(apple));
  assert(ids({ object: "apple", q: "bitten Jake" }).includes(apple));
  assert.equal(objectType("prop_salad_plate_4990f03c"), "countertop_sink");
  assert.equal(objectType("prop_scoop_411d1075"), "litter_scoop");
  assert.equal(ids({ source: "objaverse", object: "soup_ladle" }).length, 1);
  assert.equal(ids({ source: "objaverse", object: "rice_ladle" }).length, 2);
});

test("optional imports extend only their own catalog and lids stay separate", () => {
  const blender = "robocasa_blenders_blender001";
  const lid = "robocasa_blenders_blender001_blender001_lid";
  const manifest = JSON.parse(
    gunzipSync(readFileSync("public/catalog/index.gz")),
  );
  const item = imports.values().next().value;
  for (const name of [blender, lid]) {
    manifest.items.push({
      ...item,
      name,
      local: true,
      family: "blenders",
      quality: { ...item.quality, group: name },
    });
  }
  const installed = createCatalog(manifest);
  const route = { source: "robocasa", object: "blender_lid" };
  const { result, typeItems } = installed.search(route, new Set());
  assert.deepEqual(
    result.map((m) => m.name),
    [lid],
  );
  assert.equal(typeChoices(typeItems)[0].key, "blender_lid");
  assert(!installed.objectModels("blender").includes(lid));
  assert(installed.objectModels("blender").includes(blender));
  assert(!catalog.objectModels("blender").includes(blender));
  assert(!catalog.objectModels("blender_lid").includes(lid));
  assert.deepEqual(ids(route), []);
  assert.equal(
    installed.search({ ...route, reuse: "active" }, new Set()).result.length,
    0,
  );
  const selected = installed.byName.get(blender);
  assert(typeModels(installed, "blender", selected).includes(selected));
});

test("type picker scopes results and narrows from words to designs and widths", () => {
  const choices = (route) =>
    typeChoices(catalog.search(route, new Set()).typeItems);
  const active = choices({});
  assert(active.length > 2000);
  assert.deepEqual(
    new Set(active.map((t) => t.key)),
    new Set(catalog.filters.object),
  );
  assert.equal(matchTypes(active, "lamp table")[0].key, "table_lamp");
  assert(
    !matchTypes(active, "lamp table").some((t) => t.key === "portable_lamp"),
  );
  assert(!matchTypes(active, "lamp").some((t) => t.key === "bar_clamp"));
  assert.equal(matchTypes(active, "sPiCe-miLl")[0].key, "spice_mill");
  const kitchen = choices({ category: "kitchen" });
  assert(kitchen.length && kitchen.length < active.length);
  assert(!kitchen.some((t) => t.key === "table_lamp"));
  assert.equal(kitchen.find((t) => t.key === "garlic_press").count, 2);
  assert.equal(
    choices({ category: "kitchen", action: "clean" }).find(
      (t) => t.key === "garlic_press",
    ).count,
    1,
  );
  for (const route of [
    { family: "mallets" },
    { category: "kitchen", max: "110" },
    { reuse: "extended", category: "kitchen" },
  ]) {
    for (const row of choices(route)) {
      const result = catalog.search(
        { ...route, object: row.key },
        new Set(),
      ).result;
      assert.equal(result.length, row.count, row.key);
      assert(result.includes(row.example));
    }
  }
  assert.deepEqual(
    choices({ family: "mallets" }).map((t) => t.key),
    ["hammer", "mallet"],
  );
  assert(catalogOnly("ikea_20512938"));
  assert(!catalogOnly("ikea_20578260"));
  assert(!catalogOnly("pizza_wheel"));
  for (const [id, line] of catalog.widths) {
    assert(objectType(id), id);
    assert.equal(objectType(id), objectType(line[0].name), id);
  }
  const smallest = byName.get("walnut_pepper_mill_46mm");
  const strip = typeModels(catalog, "spice_mill", smallest);
  assert(strip.includes(smallest));
  assert(!strip.includes(byName.get("walnut_pepper_mill_58mm")));
  assert.equal(strip.length, ids({ object: "spice_mill" }).length);
  assert.equal(
    ids({ object: "spice_mill", max: "46" }).includes(smallest.name),
    true,
  );
});

test("varieties resolve by key or search without changing the catalog ID", () => {
  const pinned = readRoute("?id=tomato&variant=roma");
  assert.equal(href(pinned), "/?id=tomato&variant=roma");
  assert.equal(modelVariety("tomato", pinned).key, "roma");
  assert.equal(modelVariety("tomato", {}).key, "vine");
  assert.equal(
    modelVariety("tomato", { q: "pink beefsteak tomato" }).key,
    "beefsteak",
  );
  assert.equal(modelVariety("tomato", { q: "Roma tomato" }).key, "roma");
  assert.equal(modelVariety("tomato", { variant: "base" }), undefined);
  assert.equal(modelVariety("apple", pinned), undefined);
  for (const route of [
    { from: "farm" },
    { section: "saved" },
    { max: "82" },
    { sort: "small" },
  ])
    assert.equal(modelVariety("tomato", route), undefined);
  assert.equal(readRoute("?variant=vine").variant, undefined);
  assert.equal(readRoute("?id=sponge&variant=vine").variant, undefined);
  assert(ids({ q: "roma tomato" }).includes("tomato"));
  assert(ids({ q: "fluted heirloom tomato" }).includes("tomato"));
  assert(!ids({ q: "brown heirloom tomato" }).includes("tomato"));
  assert(!ids({ q: "fluted tomato" }).includes("salad_tomato"));
});
