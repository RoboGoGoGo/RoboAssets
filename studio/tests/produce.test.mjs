import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { test } from "node:test";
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
  const selection = readKitchen(lib, new URLSearchParams(recipe + "&" + extra));
  const plan = lib.plans.find(
    (p) => p.template === selection.template && p.size === selection.size,
  );
  return produceSlots(lib, arrangePlan(plan, selection), selection);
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
  };
  assert.deepEqual(pins(slots), expected);
  assert.equal(slots.find((s) => s.name === "apple").choice.food, "pear");
  const selected = pins(stock("pick.tomato=roma"));
  assert.deepEqual(selected, { ...expected, tomato: "roma" });
  const encoded = new URLSearchParams(slotParams(selected));
  assert.deepEqual(pins(stock(encoded.toString())), selected);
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
