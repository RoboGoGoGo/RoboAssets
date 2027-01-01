import { washView } from "../../browser/wash.ts";
import { advance, initial, press } from "../../browser/devices.ts";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { Box3, Vector3 } from "three";
import {
  arrangePlan,
  decodeKitchen,
  recipeFor,
  readKitchen,
} from "../src/kitchen.ts";
import { strFromU8, unzipSync } from "fflate";
import { gunzipSync } from "node:zlib";
import { createCatalog, pageSize } from "../src/catalog.ts";
import { designerLink, environmentCards } from "../src/kitchenGallery.ts";
import { checkPreview } from "../scripts/release.mjs";
import { kitchenDevices, pansOnHob } from "../src/kitchenDevices.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { localModel } from "../scripts/local-models.mjs";
import { releaseObject, stageObject } from "../src/lighting.ts";

const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
test("kitchen seeds reproduce the Python recipe and surface overrides", () => {
  assert.equal(lib.plans.length, 150);
  assert.equal(lib.count, 1728000);
  const recipe = recipeFor(lib, 18279);
  assert.deepEqual(recipe, {
    seed: 18279,
    stock: "cleanup",
    placement: 1,
    density: "busy",
    household: 249,
    template: "peninsula",
    size: "standard",
    finishes: {
      fronts: "clay",
      uppers: "linen",
      counter: "granite",
      floor: "slate",
      tile: "sea_glass",
      hardware: "nickel",
      appliances: "graphite",
    },
  });
  assert.deepEqual(
    readKitchen(
      lib,
      new URLSearchParams("seed=18279&fronts=navy&hardware=invalid"),
    ),
    { ...recipe, finishes: { ...recipe.finishes, fronts: "navy" } },
  );
  assert.throws(() => recipeFor(lib, lib.count), RangeError);
});

test("all kitchen models load, take finishes, open and reset in Three.js", async () => {
  const self = globalThis.self,
    bitmap = globalThis.createImageBitmap;
  // Node has no image decoder. Only the mesh and transform path runs here.
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  try {
    for (const p of lib.plans) {
      const recipe = recipeFor(lib, p.seed);
      assert.equal(recipe.template, p.template);
      assert.equal(recipe.size, p.size);
      const room = await buildRoom(lib, p, recipe.finishes, localModel);
      assert.equal(room.root.children.length, p.rows.length + 1);
      assert.equal(room.ceiling.visible, false);
      assert.equal(
        room.root.getObjectByName("kitchen_enclosure").visible,
        false,
      );
      assert.equal(room.route.visible, false);
      assert(room.route.children.length > 4);
      const bounds = new Box3().setFromObject(room.root, true);
      assert(bounds.max.y > 2.4);
      for (const row of p.rows) {
        const model = lib.models[row.model];
        for (const [part, role] of Object.entries(model.slots)) {
          const mesh = room.root.getObjectByName(row.name + "." + part);
          assert(mesh?.isMesh, part);
          assert.equal(
            mesh.material.roughness,
            lib.finishes[role][recipe.finishes[role]].roughness,
          );
        }
      }
      const burners = room.cooking.filter(
        (key) => !key.endsWith(" / lift_lid"),
      );
      assert.equal(burners.length, 4);
      const lid = room.cooking.find((key) => key.endsWith(" / lift_lid"));
      assert(lid);
      const knob = room.root.getObjectByName("pbr_hemlagad_saucepan.sculpt_12");
      assert.equal(knob.userData.instance, "pbr_hemlagad_saucepan_lid");
      const restY = knob.position.y;
      const flames = burners.map((key) =>
        room.root.getObjectByName(key + " / flame"),
      );
      assert(flames.every((f) => !f.visible));
      room.pose("oven / door", 1, {
        [burners[0]]: 1,
        [burners[1]]: 0.5,
        [lid]: 1,
      });
      assert.deepEqual(
        flames.map((f) => f.visible),
        [true, true, false, false],
      );
      assert(flames[0].scale.y > flames[1].scale.y);
      assert(Math.abs(knob.position.y - restY - 0.16) < 1e-7);
      room.pose("", 0);
      assert.equal(knob.position.y, restY);
      assert(flames.every((f) => !f.visible));
      const fridge = p.rows.find((r) => r.name.startsWith("refrigerator_"));
      const doors = [fridge.name, "cabinet", "wall_cabinet"].map((name) =>
        room.root.getObjectByName(name + ".door_panel"),
      );
      room.revealStorage(true);
      assert(doors.every((door) => !door.visible));
      assert(room.root.getObjectByName("wall_cabinet.shelf_0").visible);
      assert(room.root.getObjectByName("pbr_cucumber").visible);
      room.revealStorage(false);
      assert(doors.every((door) => door.visible));
      for (const kind of ["drawer_2", "door"]) {
        const slot = p.inventory.find((s) => s.carrier?.[1] === kind);
        const article = room.root.getObjectByName(slot.base.name);
        const rest = article.position.clone();
        const action = slot.carrier.join(" / ");
        room.pose(action, 1);
        assert(article.position.distanceTo(rest) > 0.15, action);
        room.pose(action, 0);
        assert(article.position.distanceTo(rest) < 1e-7);
      }
      const door = room.root.getObjectByName("dishwasher.panel");
      const closed = door.position.clone();
      const upper = room.root.getObjectByName("dishwasher.basket_1");
      const inside = upper.position.clone();
      room.pose("dishwasher / upper_rack", 1);
      assert(door.position.distanceTo(closed) > 0.3);
      assert(Math.abs(upper.position.distanceTo(inside) - 0.32) < 1e-7);
      room.pose("dishwasher / upper_rack", 0);
      assert(door.position.distanceTo(closed) < 1e-7);
      const legend = room.root.getObjectByName("dishwasher.print.key_0");
      const legendRest = legend.position.clone();
      room.pose("dishwasher / press_key_0", 1);
      assert(Math.abs(legend.position.distanceTo(legendRest) - 0.0018) < 1e-7);
      room.pose("", 0);
      const appliances = p.rows.filter((row) =>
        /^(slot_toaster|rice_cooker|electric_kettle|stand_mixer|espresso_machine|sandwich_press|waffle_iron)$/.test(
          row.name,
        ),
      );
      assert.equal(appliances.length, 1);
      const [device] = appliances;
      const controls = lib.models[device.model].controls;
      const { counter, cold, oven, sink, dishwasher, rackStock } =
        kitchenDevices(lib, p);
      const loaded = initial();
      for (const rack of rackStock) loaded.wash[rack].loaded = true;
      const active = advance(
        dishwasher,
        press(dishwasher, loaded, "Run wash", {}),
        2,
        {},
      );
      const spray = room.root.getObjectByName("wash_spray");
      room.pose("", 0, {}, undefined, washView(active));
      assert(!door.visible && spray.visible && spray.count === 256);
      room.pose("dishwasher / upper_rack", 1, {}, undefined, washView(active));
      assert(door.visible && !spray.visible);
      const out = press(dishwasher, loaded, "Unload upper rack", {
        door: 1,
        upper_rack: 1,
      });
      room.pose("dishwasher / upper_rack", 1, {}, undefined, washView(out));
      const articles = p.inventory
        .filter(
          (i) =>
            i.carrier?.[0] === "dishwasher" && i.carrier[1] === "upper_rack",
        )
        .map((i) => room.root.getObjectByName(i.base.name))
        .filter(Boolean);
      assert(articles.every((a) => !a.visible));
      room.pose("", 0);
      assert(articles.every((a) => a.visible));
      assert(!spray.visible && door.visible);
      assert(oven.actions.includes("Preheat"));
      assert(sink.actions.includes("Run water"));
      assert.deepEqual(Object.keys(pansOnHob(lib, p)).sort(), [
        "front_left",
        "rear_right",
      ]);
      const stream = room.root.getObjectByName("faucet_stream");
      room.pose("sink / spout", 1, { "sink / flow": 1, "sink / litres": 4 });
      assert(stream.visible && stream.position.x > 0.18);
      room.pose("", 0);
      assert(!stream.visible);
      let mix = press(sink, initial(), "Set out vessels", {});
      mix = advance(sink, press(sink, mix, "Run water", {}), 1, {
        hot: 1,
        cold: 1,
      });
      room.pose("", 0, { "sink / flow": 2 }, mix.water);
      const filled = room.root.getObjectByName("cup_water");
      assert(filled.visible && filled.parent.parent.visible && stream.visible);
      assert.equal(mix.water.cup.temperature, 35);
      mix = press(sink, mix, "Stop", {});
      mix = advance(sink, press(sink, mix, "Pour into bowl", {}), 1.3, {});
      room.pose("", 0, {}, mix.water);
      assert(room.root.getObjectByName("cup_stream").visible);
      assert(room.root.getObjectByName("bowl_water").visible);
      assert(!stream.visible);
      room.pose("", 0);
      assert(!filled.parent.parent.visible);
      assert.equal(counter.id, device.name);
      const changed = arrangePlan(p, { ...recipe, household: 1 });
      const replacement = changed.rows.find((r) => r.name === device.name);
      assert.equal(
        kitchenDevices(lib, changed).counter.id,
        lib.models[replacement.model].name,
      );
      assert(cold.actions.includes("Cool"));
      assert(controls.length >= 2);
      if (device.name === "espresso_machine") {
        assert(counter.joints.portafilter && counter.joints.steam_wand);
        assert.equal(counter.joints.water_tank, 0.19);
        const tank = room.machine.getObjectByName("espresso_machine.tank");
        const tankStart = tank.position.clone();
        const fill = room.machine.getObjectByName("tank_water");
        const cup = room.machine.getObjectByName("demitasse");
        const jet = room.machine.getObjectByName("pour_0.016");
        const crema = room.machine.getObjectByName("crema");
        room.pose("espresso_machine / water_tank", 1, {
          "espresso_machine / control": 1,
        });
        assert(Math.abs(tank.position.x - tankStart.x + 0.19) < 1e-7);
        assert(Math.abs(fill.position.x + 0.19) < 1e-7);
        assert(!jet.parent.visible);
        room.pose("", 0, {
          "espresso_machine / control": 1,
          "espresso_machine / millilitres": 15,
          "espresso_machine / reservoir": 985,
        });
        assert(jet.parent.visible && cup.visible && crema.visible);
        assert(Math.abs(fill.scale.y * 0.114 * 0.036 - 985e-6) < 1e-9);
        room.pose("", 0, {
          "espresso_machine / cupX": -1,
          "espresso_machine / control": 1,
        });
        assert(!cup.visible && !jet.parent.visible && !crema.visible);
        room.pose("", 0);
        assert(cup.visible && !crema.visible);
        assert(tank.position.distanceTo(tankStart) < 1e-7);
        const key = room.root.getObjectByName("espresso_machine.switch");
        const rest = key.position.clone();
        room.pose("espresso_machine / portafilter", 1, {
          "espresso_machine / control": 1,
        });
        assert(key.position.distanceTo(rest) < 1e-7);
      }
      if (device.name === "slot_toaster") {
        assert(counter.joints.dial);
        const tab = room.root.getObjectByName("slot_toaster.tab");
        const up = tab.position.clone();
        room.pose("slot_toaster / control", 1);
        assert(
          Math.abs(tab.position.distanceTo(up) - counter.joints.carriage) <
            1e-7,
        );
      }
      room.pose("", 0);
      for (const control of controls) {
        const key = device.name + " / " + control.name;
        const node = room.root.getObjectByName(
          device.name + "." + control.nodes[0],
        );
        node.updateMatrix();
        const rest = node.matrix.clone();
        room.pose(key, 0.5);
        node.updateMatrix();
        assert(!node.matrix.equals(rest), key);
        room.pose(key, 0);
        node.updateMatrix();
        node.matrix.elements.forEach((n, i) =>
          assert(Math.abs(n - rest.elements[i]) < 1e-7, key),
        );
      }
      const { group } = stageObject(room.root, room.patterns);
      const pull = room.root.getObjectByName("cabinet.door_pull");
      const rest = pull.getWorldPosition(new Vector3());
      room.pose("cabinet / door", 1);
      assert(pull.getWorldPosition(new Vector3()).distanceTo(rest) > 0.1);
      room.pose("cabinet / door", 0);
      assert(pull.getWorldPosition(new Vector3()).distanceTo(rest) < 1e-7);
      releaseObject(group);
    }
  } finally {
    globalThis.self = self;
    globalThis.createImageBitmap = bitmap;
  }
});

test("Environments features 24 templates on page 2 and links every plan to its preview", () => {
  const catalog = createCatalog(
    JSON.parse(gunzipSync(readFileSync("public/catalog/index.gz"))),
  );
  const route = { section: "environments", page: 2 };
  const { result } = catalog.search(route, new Set());
  const cards = environmentCards(result, route);
  assert.deepEqual(
    cards.filter((c) => c.kind === "environment"),
    result,
  );
  assert.equal(cards.length, result.length + lib.plans.length);
  const second = cards.slice(pageSize, 2 * pageSize);
  const images = new Set();
  assert.equal(new Set(second.map((card) => card.template)).size, pageSize);
  const gallery = cards.filter((card) => card.kind === "kitchen");
  for (const card of gallery) {
    const i = card.preview;
    assert.equal(card.kind, "kitchen");
    assert.equal(card.seed, lib.plans[i].seed);
    const link = new URL(designerLink(route, card.seed), "http://localhost");
    assert.equal(link.pathname, "/kitchens/");
    assert.equal(link.searchParams.get("page"), "2");
    const recipe = readKitchen(lib, link.searchParams);
    assert.equal(recipe.size, card.size);
    assert.equal(recipe.seed, card.seed);
    assert(card.search.includes(recipe.template.replaceAll("_", " ")));
    const image = readFileSync("public/kitchen-previews/" + i + ".webp");
    checkPreview(image, "environment", card.title);
    images.add(image.toString("base64"));
  }
  assert.equal(images.size, lib.plans.length);
  const search = (q) =>
    environmentCards(catalog.search({ ...route, q }, new Set()).result, {
      ...route,
      q,
    });
  assert.deepEqual(search("kitchen plans"), gallery);
  assert.deepEqual(
    search("compact galley").map((c) => c.seed),
    [1],
  );
  assert.equal(new Set(second.map((card) => card.size)).size, 5);
  assert.equal(search("kitchen plans french door").length, 60);
  assert(search("kitchen plans island").length >= 60);
  assert.equal(search("kitchen plans stand mixer").length, 20);
  assert.equal(search("kitchen plans waffle iron").length, 15);
  assert.equal(search("kitchen plans missing-xyz").length, 0);
  for (const sort of ["small", "large"]) {
    const widths = environmentCards(result, { ...route, sort }).map((card) =>
      card.kind === "kitchen" ? card.width : card.size[0],
    );
    assert.deepEqual(
      widths,
      widths.toSorted((a, b) => (sort === "small" ? a - b : b - a)),
    );
  }
});

test("Stock and placement overrides move the route and objects independently", () => {
  const plan = lib.plans[37];
  const recipe = readKitchen(
    lib,
    new URLSearchParams("seed=" + plan.seed + "&stock=produce&placement=14"),
  );
  const updated = arrangePlan(plan, recipe);
  const byName = (p, name) => p.rows.find((row) => row.name === name);
  assert.equal(
    lib.models[byName(updated, "coffee_supply_0").model].name,
    "pear",
  );
  assert.equal(
    lib.models[byName(plan, "coffee_supply_0").model].name,
    "tea_tin",
  );
  assert.equal(
    byName(updated, "tomato").center[2],
    byName(plan, "tomato").center[2] + 0.019,
  );
  assert.deepEqual(updated.route[0], plan.route[0]);
  assert(
    Math.abs(updated.route.at(-1)[0] - plan.route.at(-1)[0] + 0.052) < 1e-9,
  );
  assert.equal(
    recipeFor(lib, lib.count - 1).template,
    lib.plans.at(-1).template,
  );
});

test("the 10,000 published recipes replay independently of palette changes", () => {
  const files = unzipSync(readFileSync("../docs/kitchen-recipes.zip"));
  const examples = strFromU8(files["recipes.jsonl"]).trim().split("\n");
  const layouts = new Set(),
    scenes = new Set();
  for (const line of examples) {
    const row = JSON.parse(line);
    assert.deepEqual(recipeFor(lib, row.seed), row);
    const key = [row.template, row.size].join("/");
    layouts.add(key);
    scenes.add([key, row.stock, row.placement].join("/"));
  }
  assert.equal(examples.length, 10000);
  assert.equal(scenes.size, examples.length);
  assert.equal(layouts.size, 150);
});
