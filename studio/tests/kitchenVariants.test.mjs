import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { arrangePlan, decodeKitchen, readKitchen } from "../src/kitchen.ts";
import { stockRoom, stockTitle, swapParams } from "../src/kitchenItems.ts";
import { pins, produceSlots, slotParams } from "../src/produce.ts";
import {
  availableActions,
  editParams,
  eligibleSlots,
  fittingKeys,
  keepItem,
  maxVariantSeed,
  readEdit,
  readSettings,
  replaceStock,
  resolvedEdit,
  restock,
  sampleVariants,
  savedRecipe,
  settingsParams,
  validLimits,
  validSeed,
  variantSlots,
} from "../src/kitchenVariants.ts";

const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
const room =
  "seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19";
function kitchen(extra = "", base = room) {
  const params = new URLSearchParams(base + "&" + extra);
  const edit = readEdit(readKitchen(lib, params), params);
  const plan = lib.plans.find(
    (p) => p.template === edit.template && p.size === edit.size,
  );
  const stock = stockRoom(lib, arrangePlan(plan, edit), edit.swaps);
  const fruit = produceSlots(lib, stock.plan, edit);
  const recipe = resolvedEdit(edit, stock.swaps, pins(fruit));
  const rows = variantSlots(stock.items, fruit);
  const list = (scope = "all", name = "", limits = {}) =>
    eligibleSlots(rows, recipe.editor.kept, scope, name, limits);
  return { recipe, list, rows };
}

test("match the kitchen sampler in Python using the installed type and the available space", () => {
  const { recipe, rows, list } = kitchen();
  const slot = (name) => rows.find((s) => s.name === name);
  assert.equal(rows.length, 92);
  assert.deepEqual(slot("drawers_3__drawer_2_bottom__35_m80").options, [
    "oxo_y_peeler",
    "pbr_swivel_peeler",
    "ikea_00578322",
    "ikea_90578191",
    "ikea_40578259",
  ]);
  assert.deepEqual(slot("butter_stick").options, [
    "butter_stick",
    "pbr_butter_stick",
  ]);
  assert.equal(slot("kefir").type, "dairy_cream");
  assert.deepEqual(slot("kefir").options, ["cream_carton", "heavy_cream"]);
  assert.equal(slot("apple").type, "pear");
  assert.deepEqual(slot("apple").options, ["long_pear"]);
  assert.equal(slot("tomato").options.length, 11);
  assert(!slot("tomato").options.includes("beefsteak"));
  assert.equal(slot("cortado_mug").options.length, 15);
  const clear = { clearPadPath: true };
  assert.deepEqual(fittingKeys(slot("cortado_mug"), clear), [
    "cortado_mug",
    "pbr_camping_mug",
    "pbr_batikbotia_mug",
  ]);
  assert.deepEqual(fittingKeys(slot("tomato"), clear), slot("tomato").options);
  assert.deepEqual(
    fittingKeys(slot("cortado_mug"), { ...clear, maxMass: 100 }),
    ["pbr_camping_mug"],
  );
  const fits = list("all", "", { minGrip: 0, maxGrip: 85, maxMass: 500 });
  assert.equal(fits.length, 52);
  assert.equal(fits.find((s) => s.name === "cortado_mug").options.length, 8);
  assert(!fits.some((s) => s.name === "sponge"));
  const chosen = sampleVariants(recipe, fits, 17);
  assert.equal(chosen.produce.tomato, "roma");
  assert.equal(chosen.swaps.cortado_mug, "pbr_skuggstubb_mug");
  assert.equal(chosen.seed, 706812);
  assert.equal(chosen.editor.seed, 17);
  assert.equal(chosen.swaps.sponge, undefined);
  assert.deepEqual(sampleVariants(recipe, fits.toReversed(), 17), chosen);
  assert.deepEqual(fittingKeys(slot("sponge"), { size: [106, 70, 36] }), [
    "sponge",
  ]);
  assert.deepEqual(
    fittingKeys(slot("cortado_mug"), { maxGrip: 85, maxMass: 100 }),
    ["pbr_camping_mug"],
  );
  assert.deepEqual(
    fittingKeys(slot("tomato"), { minGrip: 39, maxGrip: 65, maxMass: 80 }),
    ["honey", "campari", "cocoa", "baby_roma", "roma", "vine"],
  );
  assert.equal(list("all", "", { maxMass: 0 }).length, 0);
  assert.equal(recipe.swaps, undefined);
});

test("share the selected object, limits and scope independently from exact saved IDs", () => {
  const prefs = readSettings(
    new URLSearchParams(
      "focus=cortado_mug&vary=selected&maxGrip=85&maxMass=500&maxZ=320&padPath=1",
    ),
  );
  assert.deepEqual(prefs, {
    slot: "cortado_mug",
    scope: "selected",
    values: { maxGrip: "85", maxMass: "500", maxZ: "320", padPath: "1" },
  });
  assert.deepEqual(
    readSettings(new URLSearchParams(settingsParams(prefs))),
    prefs,
  );
  assert.deepEqual(
    readSettings(
      new URLSearchParams("slot=../foo&vary=constructor&maxGrip=NaN"),
    ),
    {
      slot: "tomato",
      scope: "all",
      values: {},
    },
  );
  const { recipe, list } = kitchen("pick.tomato=beefsteak&swap.sponge=missing");
  assert.deepEqual(recipe.editor.kept, []);
  assert.equal(list().length, 92);
});

test("choose a subset, retain pins and reload the exact choices without freezing the next shuffle", () => {
  const { recipe, list } = kitchen(
    "pick.tomato=roma&swap.cortado_mug=pbr_camping_mug",
  );
  assert(!list().some((s) => ["cortado_mug", "tomato"].includes(s.name)));
  assert.equal(list("selected", "tomato").length, 0);
  assert.equal(list("selected", "sponge").length, 1);
  const all = sampleVariants(recipe, list(), 17);
  assert.equal(all.produce.tomato, "roma");
  assert.equal(all.swaps.cortado_mug, "pbr_camping_mug");
  assert.deepEqual(
    sampleVariants(recipe, list("other"), 17).produce,
    recipe.produce,
  );
  assert.deepEqual(
    sampleVariants(recipe, list("produce"), 17).swaps,
    recipe.swaps,
  );
  const next = kitchen(
    new URLSearchParams({
      ...editParams(all),
      ...slotParams(all.produce),
      ...swapParams(all.swaps),
    }).toString(),
  );
  assert.deepEqual(savedRecipe(next.recipe), savedRecipe(all));
  assert(!("editor" in savedRecipe(all)));
  assert.equal(next.recipe.editor.seed, 17);
  assert.equal(next.list().length, list().length);
  assert.deepEqual(restock(all).swaps, recipe.swaps);
  assert.deepEqual(restock(all).produce, { tomato: "roma" });
  const released = keepItem(all, "tomato", false);
  assert.deepEqual(restock(released).produce, {});
  const pinned = replaceStock(released, { sponge: "sponge" });
  assert.equal(restock(pinned).swaps.sponge, "sponge");
  const restored = replaceStock(pinned, { sponge: undefined });
  assert.deepEqual(restock(restored), restock(released));
  assert(all.swaps.sponge);
  const noPins = kitchen("keep=&swap.sponge=sponge&pick.tomato=roma");
  assert.equal(noPins.list().length, 92);
});

test("require a supported action alongside the size and grip limits", () => {
  assert.equal(stockTitle("ikea_80584512"), "IKEA IDEALISK Ice-cream scoop");
  assert.equal(stockTitle("ikea_40578259"), "IKEA UPPFYLLD Peeler");
  assert.equal(stockTitle("oxo_y_peeler"), "OXO Good Grips Y Peeler");
  const { rows, list } = kitchen();
  const press = rows.find((s) => s.type === "garlic_press");
  assert.deepEqual(press.options, ["pbr_garlic_press", "ikea_30578194"]);
  assert.deepEqual(fittingKeys(press, { interaction: "press" }), press.options);
  assert.deepEqual(fittingKeys(press, { interaction: "clean" }), [
    "pbr_garlic_press",
  ]);
  assert.deepEqual(fittingKeys(press, { interaction: "remove" }), [
    "ikea_30578194",
  ]);
  const peeler = rows.find((s) => s.type === "peeler");
  assert.deepEqual(availableActions([peeler]), [
    "core",
    "grasp",
    "peel",
    "place",
  ]);
  assert.deepEqual(
    fittingKeys(peeler, { interaction: "peel" }),
    peeler.options,
  );
  assert.deepEqual(
    fittingKeys(peeler, { interaction: "core" }),
    peeler.options.slice(0, 4),
  );
  assert.deepEqual(
    fittingKeys(peeler, { interaction: "core", minGrip: 30, maxGrip: 33 }),
    ["pbr_swivel_peeler"],
  );
  const tomato = rows.find((s) => s.name === "tomato");
  assert.deepEqual(
    fittingKeys(tomato, { interaction: "grasp" }),
    tomato.options,
  );
  assert.deepEqual(fittingKeys(tomato, { interaction: "pour" }), []);
  assert.deepEqual(list("all", "", { interaction: "unknown" }), []);
  assert.deepEqual(list("produce", "", { interaction: "core" }), []);
  const params = new URLSearchParams(
    "slot=tomato&interaction=grasp&maxMass=86",
  );
  assert.deepEqual(
    settingsParams(readSettings(params)),
    Object.fromEntries(params),
  );
  const drawer = "drawers_2__drawer_1_bottom__82_m73";
  const swapped = kitchen(
    "swap." + drawer + "=ikea_80620341",
    "seed=320043&density=everyday",
  );
  const scoop = swapped.rows.find((s) => s.name === drawer);
  assert.deepEqual(fittingKeys(scoop, { interaction: "eject" }), [
    "ikea_80584512",
  ]);
  assert.deepEqual(
    fittingKeys(scoop, { interaction: "eject", maxMass: 50 }),
    [],
  );
  assert.deepEqual(
    swapped.list("selected", drawer, { interaction: "eject" }),
    [],
  );
});

test("reject unusable limits and seeds", () => {
  const { recipe, list } = kitchen();
  for (const limits of [
    { interaction: "" },
    { interaction: "  " },
    { interaction: 4 },
    { minGrip: 50, maxGrip: 0 },
    { maxMass: NaN },
    { size: [0, -1, 0] },
    { maxGrip: Infinity },
  ]) {
    assert(!validLimits(limits));
    assert.equal(list("all", "", limits).length, 0);
  }
  for (const value of [-1, 0.25, NaN, Infinity, maxVariantSeed + 1]) {
    assert(!validSeed(value));
    assert.throws(() => sampleVariants(recipe, list(), value), RangeError);
  }
  assert(validSeed(0));
  assert(validSeed(maxVariantSeed));
  assert.equal(kitchen("variants=-1&keep=bogus").recipe.editor.seed, undefined);
});
