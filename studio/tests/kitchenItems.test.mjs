import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as T from "three";
import {
  arrangePlan,
  decodeKitchen,
  readKitchen,
  recipeFor,
} from "../src/kitchen.ts";
import {
  kitchenItems,
  stockTitle,
  locationName,
  behindDoors,
  stockRoom,
  sampleScans,
  sameTypeOptions,
  swapParams,
} from "../src/kitchenItems.ts";
import { pansOnHob } from "../src/kitchenDevices.ts";
import { freshSlots, produce, produceSlots } from "../src/produce.ts";
import { modelKitchen, modelLink } from "../src/modelLinks.ts";
import { frameKitchenItem } from "../src/itemCamera.ts";
import { catalogLoader, replaceItems } from "../src/kitchenView.ts";
import { localModel } from "../scripts/local-models.mjs";
import { stockShadow } from "../src/kitchenContact.ts";
const lib = decodeKitchen(readFileSync("public/kitchens.zip"));

test("every independent option resolves to one existing full-size mesh", () => {
  const models = new Set();
  const saved = new Set();
  let positions = 0,
    rotations = 0;
  for (const p of lib.plans) {
    const recipe = { ...recipeFor(lib, p.seed), density: "cluttered" };
    const layout = arrangePlan(p, recipe);
    const { items } = stockRoom(lib, layout);
    const requested = Object.fromEntries(
      items.map(({ name, options }) => [name, options.at(-1)]),
    );
    const final = stockRoom(lib, layout, requested);
    assert.deepEqual(final.swaps, requested);
    positions += items.length;
    const rows = new Map(final.plan.rows.map((row) => [row.name, row]));
    for (const { name, options } of items) {
      assert(!name.startsWith("station_tool_"));
      const slot = p.inventory.find((s) => s.base.name === name);
      assert(slot.support?.length === 2);
      const unit = items.find((s) => s.name === name);
      assert(!/NaN|undefined/.test(locationName(unit)));
      assert(rows.has(slot.support[0]));
      if (slot.carrier) {
        assert.equal(slot.carrier[0], slot.support[0]);
        assert(!behindDoors(unit));
      }
      if (new Set(slot.options.map((s) => s.yaw)).size > 1) rotations++;
      assert.equal(options.length, new Set(options).size);
      for (const row of slot.savedOnly ?? []) {
        const key = lib.models[row.model].name;
        assert(!options.includes(key));
        saved.add(key);
      }
      for (const key of options) {
        assert(kitchenItems[key].size_mm.every((v) => v > 0));
        assert(kitchenItems[key].mass_g > 0);
        assert.equal(
          kitchenItems[key].mass_source,
          key === "pbr_cast_iron_skillet" ? "product_spec" : "estimated",
        );
        assert.equal(kitchenItems[key].size_source, "model_bounds");
        assert(kitchenItems[key].movable);
        models.add(key);
      }
      assert.deepEqual(rows.get(name), {
        ...slot.options.at(-1),
        swappable: true,
      });
    }
  }
  assert.equal(positions, 16870);
  assert.equal(rotations, 2540);
  assert.deepEqual(
    new Set([...models, ...saved]),
    new Set(Object.keys(kitchenItems)),
  );
  assert.equal(models.size, 380);
  const labels = new Set();
  for (const [id, info] of Object.entries(kitchenItems)) {
    assert(info.object_type, id);
    const key = info.object_type + "/" + stockTitle(id).toLowerCase();
    assert(!labels.has(key), key);
    labels.add(key);
  }
  assert.equal(stockTitle("butter_stick"), "Bare butter stick");
  assert.equal(stockTitle("pbr_butter_stick"), "Butter stick on paper");
  assert.equal(saved.size, 9);
  for (const id of Object.keys(kitchenItems))
    assert.equal(
      !!modelKitchen(id),
      models.has(id) && !Object.hasOwn(freshSlots, id),
      id,
    );
});

test("model examples pin an exact object and return to its model page", () => {
  assert.equal(modelKitchen("__proto__"), null);
  let count = 0;
  for (const id of Object.keys(kitchenItems)) {
    const href = modelKitchen(id);
    if (!href) continue;
    const params = new URL(href, "http://localhost").searchParams;
    const recipe = readKitchen(lib, params);
    const slot = params.get("focus");
    assert.deepEqual(recipe.swaps, { [slot]: id });
    const plan = lib.plans.find(
      (p) => p.template === recipe.template && p.size === recipe.size,
    );
    const room = stockRoom(lib, arrangePlan(plan, recipe), recipe.swaps);
    const item = room.items.find((s) => s.name === slot);
    assert.equal(item?.installed, id);
    assert.equal(modelLink(item.installed), "/?id=" + id);
    assert(!produceSlots(lib, room.plan, recipe).some((s) => s.name === slot));
    count++;
  }
  assert.equal(
    count + Object.keys(freshSlots).filter((id) => id in kitchenItems).length,
    380,
  );
  for (const item of Object.values(produce)) {
    assert.equal(
      modelLink("salad_tomato", item),
      "/?id=" + item.aliases[0] + "&variant=" + item.key,
    );
  }
});

test("saved placements stay available for old URLs without suggesting them in new rooms", () => {
  for (const p of lib.plans) {
    const layout = arrangePlan(p, {
      ...recipeFor(lib, p.seed),
      density: "cluttered",
    });
    const old = p.inventory.filter((s) => s.savedOnly);
    const pins = Object.fromEntries(
      old.map((s) => [s.base.name, lib.models[s.savedOnly.at(-1).model].name]),
    );
    const restored = stockRoom(lib, layout, pins);
    assert.deepEqual(restored.swaps, pins);
    const rows = new Map(restored.plan.rows.map((r) => [r.name, r]));
    for (const slot of old) {
      assert.deepEqual(rows.get(slot.base.name), {
        ...slot.savedOnly.at(-1),
        swappable: true,
      });
    }
  }
});

test("a replacement bowl stays over the front left burner in every layout", () => {
  for (const p of lib.plans) {
    const layout = arrangePlan(p, recipeFor(lib, p.seed));
    const slot = stockRoom(lib, layout).items.find(
      (item) => locationName(item) === "Front left burner",
    );
    assert.equal(slot.options.length, 3);
    for (const key of slot.options) {
      const { plan } = stockRoom(lib, layout, { [slot.name]: key });
      const model =
        lib.models[plan.rows.find((r) => r.name === slot.name).model];
      assert.equal(model.name, key);
      const pan = kitchenItems[key].cookware;
      assert.equal(model.burner_x_m, pan.burner_x_m);
      assert(
        pan.depth_mm < pan.rim_height_mm &&
          pan.flat_diameter_mm < pan.opening_mm,
      );
      const pans = pansOnHob(lib, plan);
      assert.equal(pans.front_left, slot.name);
      assert(pans.rear_right && pans.rear_right !== slot.name);
    }
  }
});

test("resolve stock before produce and ignore stale links", () => {
  const params = new URLSearchParams(
    "seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19&swap.apple=plum&pick.apple=ruby_plum&swap.station_tool_0=apple&swap.gone=apple&swap.oven=pear&swap.__proto__=apple&swap.garlic=plate",
  );
  const recipe = readKitchen(lib, params);
  const plan = lib.plans.find(
    (p) => p.template === recipe.template && p.size === recipe.size,
  );
  const layout = arrangePlan(plan, recipe);
  const plain = stockRoom(lib, layout);
  const changed = stockRoom(lib, layout, recipe.swaps);
  assert.deepEqual(changed.swaps, { apple: "plum" });
  assert.deepEqual(swapParams(changed.swaps), { "swap.apple": "plum" });
  assert.equal(plain.items.length, 76);
  assert.equal(
    plain.items.find((s) => s.name === "cortado_mug").options.length,
    15,
  );
  const at = (name) => plain.items.find((s) => s.name === name);
  assert.equal(locationName(at("apple")), "Fridge · bottom");
  assert.equal(locationName(at("soup_tin")), "Upper cabinet 3 · shelf 2");
  assert.equal(locationName(at("dish_soap")), "Counter");
  assert.equal(
    locationName(at("drawers__drawer_2_bottom__m124_m80")),
    "Top drawer",
  );
  assert(behindDoors(at("pbr_carrot")));
  assert(!behindDoors(at("dish_soap")));
  assert.equal(
    plain.items.find((i) => i.name === "apple").installed,
    "conference_pear",
  );
  assert.equal(changed.items.find((i) => i.name === "apple").installed, "plum");
  const apple = produceSlots(lib, changed.plan, recipe).find(
    (s) => s.name === "apple",
  );
  assert.equal(apple.choice.key, "ruby_plum");
  assert.deepEqual(
    plain.plan.rows.filter((r) => r.name !== "apple"),
    changed.plan.rows.filter((r) => r.name !== "apple"),
  );
  assert.deepEqual(stockRoom(lib, layout).plan, plain.plan);
});

test("replacement preserves moving carrier and applies each authored transform only once", async () => {
  const root = new T.Group(),
    drawer = new T.Group(),
    slot = new T.Group();
  const origin = {
    name: "utensil",
    model: "1",
    center: [1.5, 0.8, 0.25],
    yaw: Math.PI / 2,
    swappable: true,
  };
  const other = {
    ...origin,
    model: "2",
    center: [1.497, 0.8, 0.25],
    yaw: Math.PI * 1.5,
  };
  const mesh = () =>
    new T.Mesh(
      new T.BoxGeometry(0.043, 0.02, 0.19),
      new T.MeshStandardMaterial(),
    );
  const load = async (key, fresh) => {
    assert.equal(fresh, false);
    const group = new T.Group(),
      child = mesh();
    child.name = "handle";
    group.add(child);
    return group;
  };
  const point = (p) => new T.Vector3(p.center[0], p.center[2], -p.center[1]);
  slot.name = "utensil";
  slot.userData = { origin, model: "1" };
  slot.position.copy(point(origin));
  slot.rotation.y = origin.yaw;
  root.add(drawer);
  drawer.add(slot);
  slot.add(mesh());
  drawer.position.z = 0.33;
  drawer.rotation.y = -0.47;
  drawer.updateMatrixWorld(true);
  for (const row of [other, origin, other]) {
    assert(await replaceItems(root, { rows: [row] }, () => true, load));
    const handle = slot.getObjectByName("utensil.handle");
    assert(handle);
    assert.equal(slot.parent, drawer);
    assert(
      handle
        .getWorldPosition(new T.Vector3())
        .distanceTo(drawer.localToWorld(point(row))) < 1e-9,
    );
    assert(
      handle
        .getWorldDirection(new T.Vector3())
        .distanceTo(
          new T.Vector3(0, 0, 1).applyAxisAngle(
            new T.Vector3(0, 1, 0),
            row.yaw + drawer.rotation.y,
          ),
        ) < 1e-9,
    );
    assert.equal(drawer.position.z, 0.33);
  }
});

test("a torn two-object change cannot discard the current stock", async () => {
  const root = new T.Group();
  const rows = ["first", "second"].map((name) => {
    const group = new T.Group();
    group.name = name;
    const origin = {
      name,
      swappable: true,
      center: [0, 0, 0],
      yaw: 0,
      model: "old",
    };
    group.userData = { origin, model: "old" };
    group.add(new T.Group());
    root.add(group);
    return { ...origin, model: name === "first" ? "new" : "bad" };
  });
  const old = root.children.map((g) => g.children[0]);
  await assert.rejects(
    replaceItems(
      root,
      { rows },
      () => true,
      async (key) => {
        if (key === "bad") throw Error("unavailable");
        return new T.Group();
      },
    ),
    /unavailable/,
  );
  assert(
    root.children.every(
      (g, i) => g.userData.model === "old" && g.children[0] === old[i],
    ),
  );
});

test("shelf contact follows the underside without darkening air under a raised handle", () => {
  const shelf = new T.Group(),
    item = new T.Group();
  shelf.position.set(0.4, 1.1, 0.2);
  shelf.rotation.y = 1.57;
  shelf.scale.setScalar(0.36);
  shelf.add(item);
  const body = new T.Mesh(new T.BoxGeometry(0.04, 0.09, 0.04));
  const grip = new T.Mesh(new T.BoxGeometry(0.04, 0.017, 0.03));
  body.position.set(-0.02, 0.045, 0);
  grip.position.set(0.02, 0.075, 0);
  item.add(body, grip);
  const shadow = stockShadow(item);
  assert(shadow?.userData.ground && shadow.userData.guide);
  const { data, width, height } = shadow.material.map.image;
  const at = (x, y) => data[(Math.floor(y) * width + Math.floor(x)) * 4 + 3];
  assert(at(width * 0.3, height / 2) > 100);
  assert.equal(at(width * 0.7, height / 2), 0);
  assert.equal(at(0, 0), 0);
  assert.equal(shadow.castShadow, false);
  assert.equal(shadow.material.depthWrite, false);
  assert(shadow.position.y < 0.0002);
  item.remove(body);
  assert.equal(stockShadow(item), undefined);
});

test("Find item looks through the cabinet opening even with sideways cookware", () => {
  const root = new T.Group();
  const cabinet = new T.Group();
  root.add(cabinet);
  root.scale.setScalar(0.31);
  const item = new T.Group();
  item.name = "pbr_cast_iron_skillet";
  item.rotation.y = Math.PI / 2;
  item.position.y = 0.18;
  const pot = new T.Mesh(new T.BoxGeometry(0.25, 0.16, 0.34));
  pot.name = item.name + ".pot";
  item.add(pot);
  cabinet.add(item);
  for (const x of [-0.29, 0.29]) {
    const wall = new T.Mesh(new T.BoxGeometry(0.02, 0.9, 0.61));
    wall.position.set(x, 0.45, 0);
    cabinet.add(wall);
  }
  const shelf = new T.Mesh(new T.BoxGeometry(0.58, 0.02, 0.61));
  shelf.position.y = 0.37;
  cabinet.add(shelf);
  const camera = new T.PerspectiveCamera(36, 1.3, 0.02, 40);
  const target = new T.Vector3();
  for (const yaw of [0, Math.PI / 2, Math.PI, -Math.PI / 2]) {
    cabinet.rotation.y = yaw;
    frameKitchenItem(root, item, camera, target, cabinet);
    const local = cabinet.worldToLocal(camera.position.clone());
    assert(local.z > 0.305);
    const ray = new T.Raycaster(
      camera.position,
      target.clone().sub(camera.position).normalize(),
    );
    assert.equal(ray.intersectObject(root)[0].object, pot);
  }
});

test("optional scan stock respects pins and uses the Python placement order", () => {
  const recipe = readKitchen(
    lib,
    new URLSearchParams(
      "seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19",
    ),
  );
  const plan = lib.plans.find(
    (p) => p.template === recipe.template && p.size === recipe.size,
  );
  const { items } = stockRoom(lib, arrangePlan(plan, recipe));
  const swaps = sampleScans(items, recipe);
  assert.deepEqual(swaps, {
    tea_cup_5: "scan_cole_hardware_mug_classic_blue",
    plate_3: "scan_threshold_salad_plate_square_rim_porcelain",
    plate_4: "scan_room_essentials_salad_plate_turquoise",
    tea_cup_4: "scan_ace_coffee_mug_kristen_16_oz_cup",
  });
  assert(
    !Object.keys(sampleScans(items, { ...recipe, swaps })).some(
      (key) => key in swaps,
    ),
  );
  assert.equal(
    Object.values(lib.models).filter((m) => m.catalog && !m.sha256).length,
    33,
  );
  for (const [id, model] of Object.entries(lib.models)) {
    if (!model.catalog || model.sha256) continue;
    assert(!lib.files[id + ".glb"]);
    assert.equal(kitchenItems[model.name].scan.contact, "solid_box");
  }
});

test("shared kitchen meshes resolve to exact catalog bytes without embedded copies", async () => {
  const present = new Set();
  for (const [id, model] of Object.entries(lib.models)) {
    if (!model.catalog) {
      assert(lib.files[id + ".glb"], model.name);
      continue;
    }
    assert(!lib.files[id + ".glb"]);
    if (!model.sha256) continue;
    const glb = await localModel(model);
    assert.equal(
      new DataView(glb).getUint32(8, true),
      glb.byteLength,
      model.name,
    );
    present.add(model.name);
  }
  for (const name of [
    "oxo_y_peeler",
    "ikea_46956800",
    "granny_smith",
    "dinner_fork",
  ])
    assert(present.has(name));
  assert(!present.has("cutting_board"));
});

test("concurrent copies share a packet and failed requests can be retried", async () => {
  const m = Object.values(lib.models).find((m) => m.name === "dinner_fork");
  const path = "/catalog/" + m.catalog + "/" + m.name + ".json";
  const packet = JSON.parse(readFileSync("public" + path));
  let calls = 0;
  const load = catalogLoader(async (url) => {
    assert.equal(url, path + "?v=" + m.sha256);
    calls++;
    if (calls === 1) return new Response(null, { status: 404 });
    if (calls === 2) return Response.json({ ...packet, name: "another_fork" });
    return Response.json(packet);
  });
  await assert.rejects(load({ ...m, name: "../fork" }), /Unknown/);
  await assert.rejects(load(m), /Missing/);
  await assert.rejects(load(m), /Wrong/);
  const [a, b] = await Promise.all([load(m), load(m)]);
  assert.equal(a, b);
  assert.equal(calls, 3);
  await assert.rejects(
    localModel({ ...m, sha256: "0".repeat(64) }),
    /has changed/,
  );
});
test("each alternative follows the installed object type, including pinned scans", () => {
  const recipe = readKitchen(
    lib,
    new URLSearchParams(
      "seed=706812&template=townhouse_bar&size=standard&density=everyday&household=87",
    ),
  );
  const plan = lib.plans.find(
    (p) => p.template === recipe.template && p.size === recipe.size,
  );
  const { items } = stockRoom(lib, arrangePlan(plan, recipe), {
    tea_cup_4: "scan_ace_coffee_mug_kristen_16_oz_cup",
  });
  const sponge = items.find((row) => row.name === "sponge");
  assert.deepEqual(sameTypeOptions(sponge), [
    "sponge",
    "pbr_svampig_sponge",
    "scan_big_o_sponges_assorted_cellulose_12_pack",
  ]);
  const cup = items.find((row) => row.name === "tea_cup_4");
  assert.equal(sameTypeOptions(cup).length, 15);
  assert(
    sameTypeOptions(cup).every((id) => kitchenItems[id].object_type === "mug"),
  );
});

test("counter mugs retain the chosen placement without shifting other items", () => {
  const name = "cortado_mug";
  for (const p of lib.plans) {
    const base = recipeFor(lib, p.seed);
    const menu = p.inventory.find((s) => s.base.name === name);
    assert.equal(menu.householdCount, 1);
    assert.equal(menu.options.length, 15);
    for (let placement = 0; placement < 5; placement++) {
      const kitchen = arrangePlan(p, { ...base, placement, household: 249 });
      const index = kitchen.rows.findIndex((row) => row.name === name);
      const original = kitchen.rows[index];
      assert.equal(lib.models[original.model].name, name);
      const option = menu.options[(p.seed + placement) % menu.options.length];
      const id = lib.models[option.model].name;
      const plain = stockRoom(lib, kitchen);
      const swapped = stockRoom(lib, kitchen, { [name]: id });
      const replacement = swapped.plan.rows[index];
      assert.equal(replacement.model, option.model);
      assert.equal(replacement.yaw, option.yaw);
      assert.deepEqual(replacement.center, [
        original.center[0],
        option.center[1],
        original.center[2],
      ]);
      assert.equal(
        option.center[1],
        original.center[1] + (id === name ? 0 : 0.025),
      );
      swapped.plan.rows[index] = plain.plan.rows[index];
      assert.deepEqual(swapped.plan.rows, plain.plan.rows);
    }
  }
});
