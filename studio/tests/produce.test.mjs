import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as T from "three";
import { observe } from "../src/observation.ts";
import { compareLink, kitchenLink, originRoom } from "../src/produceLinks.ts";
import { replaceItems } from "../src/kitchenView.ts";
import { stockRoom } from "../src/kitchenItems.ts";
import { arrangePlan, decodeKitchen, readKitchen } from "../src/kitchen.ts";
import {
  changeFruit,
  pins,
  produce,
  produceSlots,
  produceUrl,
  slotParams,
} from "../src/produce.ts";

const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
const recipe =
  "seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=tidy&household=87&placement=19";
function stock(extra = "") {
  return stockFromParams(new URLSearchParams(recipe + "&" + extra));
}
function stockFromParams(params) {
  const selection = readKitchen(lib, params);
  const plan = lib.plans.find(
    (p) => p.template === selection.template && p.size === selection.size,
  );
  const layout = stockRoom(lib, arrangePlan(plan, selection), selection.swaps);
  return produceSlots(lib, layout.plan, selection);
}

test("match Python by placement, keeping each shelf and board choice independent", () => {
  const slots = stock();
  const expected = {
    tomato: "vine",
    shallot: "long_shallot",
    lemon: "meyer",
    apple: "long_pear",
    tomato_2: "cocoa",
    lemon_2: "lisbon",
    shallot_2: "globe_radish",
    apple_2: "winter_satsuma",
  };
  assert.deepEqual(pins(slots), expected);
  assert.equal(slots.find((s) => s.name === "apple").choice.food, "pear");
  const selected = pins(stock("pick.tomato=roma"));
  assert.deepEqual(selected, { ...expected, tomato: "roma" });
  const encoded = new URLSearchParams(slotParams(selected));
  assert.deepEqual(pins(stock(encoded.toString())), selected);
  const swapped = pins(
    stock("swap.apple=kiwi&pick.apple=gold_kiwi&pick.apple_2=ueno"),
  );
  assert.deepEqual(swapped, {
    ...expected,
    apple: "gold_kiwi",
    apple_2: "ueno",
  });
  const shuffled = changeFruit(slots);
  for (const { name, options } of slots) {
    assert.ok(options.includes(shuffled[name]));
    if (options.length > 1) assert.notEqual(shuffled[name], expected[name]);
  }
});

test("an incompatible URL pin cannot replace an ingredient or escape its slot", () => {
  for (const pin of [
    "eureka",
    "beefsteak",
    "constructor",
    "__proto__",
    "../unknown",
  ]) {
    assert.deepEqual(
      pins(stock("pick.tomato=" + pin + "&pick.ghost=grape")),
      pins(stock()),
    );
  }
  assert.throws(() => produceUrl("constructor", "glb"), RangeError);
});

test("each download matches its advertised digest and variant", () => {
  assert.equal(
    Object.values(produce).filter((s) => s.food === "tomato").length,
    12,
  );
  for (const sample of Object.values(produce)) {
    for (const type of ["glb", "ggg"]) {
      const [path, query] = produceUrl(sample.key, type).split("?");
      const content = readFileSync("public" + path);
      const hash = createHash("sha256").update(content).digest("hex");
      assert.equal(hash, sample.sha256[type]);
      assert.equal(query, "v=" + hash.slice(0, 12));
    }
  }
});

function specimenGroup(key, name = "") {
  const g = new T.Group();
  g.name = name;
  g.userData.specimen = key;
  const mesh = new T.Mesh(
    new T.BoxGeometry(0.04, 0.05, 0.04),
    new T.MeshBasicMaterial(),
  );
  mesh.name = name ? name + ".skin" : "skin";
  g.add(mesh);
  return g;
}

test("swapping one of two identical tomatoes preserves the open drawer, camera and instance masks", async () => {
  const drawer = new T.Group();
  const first = specimenGroup("vine", "tomato");
  const second = specimenGroup("vine", "tomato_2");
  drawer.add(first, second);
  first.position.set(0.3, 0.2, 0.01);
  const old = first.children[0],
    retained = second.children[0];
  let released = 0;
  old.geometry.addEventListener("dispose", () => released++);
  retained.material.addEventListener("dispose", () =>
    assert.fail("disposed shared material"),
  );
  const camera = observe(drawer);
  const before = camera.snapshot("tomato");
  drawer.position.z = 0.2;
  const loads = [];
  const plan = {
    rows: [
      { name: "tomato", specimen: "roma" },
      { name: "tomato_2", specimen: "vine" },
    ],
  };
  assert.equal(
    await replaceItems(
      drawer,
      plan,
      () => true,
      async (key) => {
        loads.push(key);
        return specimenGroup(key);
      },
    ),
    true,
  );
  camera.reindex();
  const after = camera.snapshot("tomato");
  assert.deepEqual(loads, ["roma"]);
  assert.equal(released, 1);
  assert.equal(first.userData.specimen, "roma");
  assert.equal(second.children[0], retained);
  assert.equal(first.parent, drawer);
  assert.deepEqual(first.position.toArray(), [0.3, 0.2, 0.01]);
  assert.equal(drawer.position.z, 0.2);
  assert.deepEqual(after.lenses, before.lenses);
  assert.deepEqual(after.names, ["background", "tomato", "tomato_2"]);
  assert.equal(after.samples.length, 2);
  assert.notEqual(after.samples[0].mesh, old);
  assert.equal(after.samples[0].mesh.name, "tomato.skin");
  assert.equal(after.samples[0].id, before.samples[0].id);
});

test("a stale or failed batch cannot partially update the kitchen", async () => {
  const root = new T.Group();
  const first = specimenGroup("vine", "tomato");
  const second = specimenGroup("vine", "tomato_2");
  root.add(first, second);
  const plan = {
    rows: [
      { name: "tomato", specimen: "roma" },
      { name: "tomato_2", specimen: "cherry" },
    ],
  };
  let discarded = 0;
  async function load(key) {
    const next = specimenGroup(key);
    next.children[0].material.addEventListener("dispose", () => discarded++);
    return next;
  }
  const originals = root.children.map((g) => g.children[0]);
  assert.equal(await replaceItems(root, plan, () => false, load), false);
  assert.equal(discarded, 2);
  await assert.rejects(
    replaceItems(
      root,
      plan,
      () => true,
      async (key) => {
        if (key === "cherry") throw Error("missing file");
        return load(key);
      },
    ),
    /missing file/,
  );
  assert.equal(discarded, 3);
  for (const [i, g] of root.children.entries()) {
    assert.equal(g.children[0], originals[i]);
    assert.equal(g.userData.specimen, "vine");
  }
});

test("every sample link resolves to the actual full-size specimen in the room", () => {
  const homes = new Set();
  const unavailable = [];
  for (const item of Object.values(produce)) {
    const link = kitchenLink(item, null);
    if (!link) {
      unavailable.push(item.key);
      continue;
    }
    assert.equal(link.current, false);
    const params = new URL(link.href, "http://localhost").searchParams;
    const selection = readKitchen(lib, params);
    homes.add(selection.template);
    const slot = params.get("focus");
    assert.equal(params.get("pick." + slot), item.key);
    const options = stockFromParams(params);
    assert.equal(options.find((s) => s.name === slot)?.choice.key, item.key);
  }
  assert.deepEqual(unavailable, ["beefsteak"]);
  assert.equal(homes.size, 27);
});

test("return from comparison with the chosen stock and all other pins intact", () => {
  const prior =
    recipe +
    "&swap.apple=plum&pick.apple=black_plum&pick.tomato=roma&fronts=white_oak&robot=mobile_panda";
  const slot = stock("swap.apple=plum&pick.apple=black_plum").find(
    (s) => s.name === "apple",
  );
  const link = compareLink(prior, slot, [
    "plum",
    "kiwi",
    "apple",
    "granny_smith",
  ]);
  const params = new URL(link, "http://localhost").searchParams;
  assert.equal(params.get("specimen"), "black_plum");
  const from = originRoom(params);
  for (const [key, source] of [
    ["ruby_plum", "plum"],
    ["gold_kiwi", "kiwi"],
    ["green_apple", "apple"],
  ]) {
    const chosen = kitchenLink(produce[key], from);
    assert.equal(chosen.current, true);
    const target = new URL(chosen.href, "http://localhost").searchParams;
    const expected = new URLSearchParams(prior);
    expected.set("swap.apple", source);
    expected.set("pick.apple", key);
    expected.set("focus", "apple");
    assert.deepEqual([...target], [...expected]);
    assert.equal(pins(stockFromParams(target)).apple, key);
    assert.equal(pins(stockFromParams(target)).tomato, "roma");
  }
  assert(!kitchenLink(produce.vine, from).current);
  assert.equal(kitchenLink(produce.beefsteak, from), null);
  params.set("models", "__proto__");
  assert.equal(originRoom(params), null);
  params.set("models", "kiwi");
  params.set("slot", "../apple");
  assert.equal(originRoom(params), null);
});
