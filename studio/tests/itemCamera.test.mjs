import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import * as T from "three";
import { frameKitchenItem } from "../src/itemCamera.ts";
import { arrangePlan, decodeKitchen, readKitchen } from "../src/kitchen.ts";
import { behindDoors, stockRoom } from "../src/kitchenItems.ts";
import { buildRoom } from "../src/kitchenView.ts";
import { releaseObject, stageObject } from "../src/lighting.ts";
import { modelKitchen } from "../src/modelLinks.ts";

function checkView(root, item, fixture, aspect) {
  const camera = new T.PerspectiveCamera(36, aspect, 0.02, 40);
  const target = new T.Vector3();
  frameKitchenItem(root, item, camera, target, fixture);
  camera.lookAt(target);
  camera.updateMatrixWorld(true);
  const bounds = new T.Box3().setFromObject(item, true);
  assert(bounds.getCenter(new T.Vector3()).distanceTo(target) < 1e-6);
  const extent = bounds.getSize(new T.Vector3());
  for (const x of [-0.5, 0.5]) {
    for (const y of [-0.5, 0.5]) {
      for (const z of [-0.5, 0.5]) {
        const p = new T.Vector3(x, y, z)
          .multiply(extent)
          .add(target)
          .project(camera);
        assert(
          Math.abs(p.x) < 0.9 && Math.abs(p.y) < 0.9 && Math.abs(p.z) < 1,
          "cropped " + item.name,
        );
      }
    }
  }
  if (item.userData.drawerOwner) {
    const owner = root.getObjectByName(item.userData.drawerOwner);
    const axis = camera.position
      .clone()
      .sub(target)
      .transformDirection(owner.matrixWorld.clone().invert());
    assert(
      axis.z > 0,
      "view a drawer from the aisle even if the tool is reversed",
    );
  }
  if (item.userData.carrier === "door") {
    // A bird's-eye view of the sealed edge is technically unobstructed.
    const facing = camera.position
      .clone()
      .sub(target)
      .transformDirection(item.matrixWorld.clone().invert());
    assert(facing.z > 0.7, "show the label on the open door");
  }

  // Measure the actual silhouette using different rays from the view search.
  const subject = [],
    others = [];
  const nearby = camera.position.distanceTo(target) + extent.length();
  root.traverseVisible((o) => {
    if (!o.isMesh || o.userData.ground) return;
    if (o.name.startsWith(item.name + ".")) subject.push(o);
    else if (new T.Box3().setFromObject(o).distanceToPoint(target) <= nearby)
      others.push(o);
  });
  const ray = new T.Raycaster();
  ray.near = camera.near;
  let pixels = 0,
    visible = 0;
  for (let x = -12; x <= 12; x++) {
    for (let y = -12; y <= 12; y++) {
      ray.setFromCamera(
        new T.Vector2(x / (12 * Math.max(1, aspect)), y / 12),
        camera,
      );
      const hit = ray.intersectObjects(subject, false)[0];
      if (!hit) continue;
      pixels++;
      const blocker = ray.intersectObjects(others, false)[0];
      if (!blocker || blocker.distance >= hit.distance) visible++;
    }
  }
  // The door guard stays in the scene in front of the bottom of the wrapper.
  assert(
    pixels > 0 &&
      visible / pixels >= (item.userData.carrier === "door" ? 0.75 : 0.99),
    item.name + " visible " + visible + "/" + pixels,
  );
}

test("A shelf close-up keeps the lens out of one-sided neighboring models", () => {
  const room = new T.Group();
  const fixture = new T.Group();
  const item = new T.Group();
  item.add(new T.Mesh(new T.BoxGeometry(0.112, 0.046, 0.031)));
  fixture.add(item);
  room.add(fixture);
  const camera = new T.PerspectiveCamera(41, 1.52, 0.003, 8);
  const target = new T.Vector3();
  frameKitchenItem(room, item, camera, target, fixture);
  const fruit = new T.Mesh(new T.SphereGeometry(0.039, 32, 24));
  assert(camera.near < 0.01);
  fruit.position.copy(camera.position);
  fixture.add(fruit);
  frameKitchenItem(room, item, camera, target, fixture);
  const sight = new T.Line3(camera.position, target);
  const nearest = sight.closestPointToPoint(
    fruit.position,
    true,
    new T.Vector3(),
  );
  assert(nearest.distanceTo(fruit.position) > 0.039);
  assert.equal(fruit.material.side, T.FrontSide);
});

test("A small foreground object cannot hide the lower edge of long produce", () => {
  const room = new T.Group();
  const fixture = new T.Group();
  const item = new T.Group();
  item.add(new T.Mesh(new T.BoxGeometry(1, 0.15, 0.15)));
  fixture.add(item);
  room.add(fixture);
  const camera = new T.PerspectiveCamera(36, 1.52, 0.02, 40);
  const target = new T.Vector3();
  const fruit = new T.Mesh(new T.SphereGeometry(0.056, 24, 16));
  fruit.position.set(0.17, -0.016, 0.43);
  fixture.add(fruit);
  frameKitchenItem(room, item, camera, target, fixture);
  const ray = new T.Raycaster();
  for (const x of [0.12, 0.16, 0.19, 0.22]) {
    const front = new T.Vector3(x, -0.054, 0.075);
    ray.set(camera.position, front.sub(camera.position).normalize());
    assert.equal(ray.intersectObject(fruit).length, 0);
  }
});

test("Find item keeps the selected model visible inside its real compartment", async () => {
  const lib = decodeKitchen(readFileSync("public/kitchens.zip"));
  const { self, createImageBitmap, fetch } = globalThis;
  globalThis.self = globalThis;
  globalThis.createImageBitmap = async () => ({
    width: 1,
    height: 1,
    close() {},
  });
  globalThis.fetch = (url, ...args) =>
    typeof url === "string" && url.startsWith("/catalog/")
      ? Promise.resolve(new Response(readFileSync("public" + url)))
      : fetch(url, ...args);
  try {
    for (const id of [
      "dinner_fork",
      "pbr_ikea_365_hjalte_soup_ladle",
      "pbr_soup_ladle",
      "ikea_40581474",
      "bowl",
      "ketchup",
      "iced_coffee",
      "corn_flakes_85mm",
      "ice_cube_tray",
      "almond_milk_60mm",
      "pbr_olipop_lemon_lime",
      "pbr_raaka_maple_date_oat",
      "scan_big_o_sponges_assorted_cellulose_12_pack",
      "pbr_gladelig_blue_mug",
    ]) {
      const query = new URL(modelKitchen(id), "http://localhost").searchParams;
      const recipe = readKitchen(lib, query);
      const layout = lib.plans.find(
        (p) => p.template === recipe.template && p.size === recipe.size,
      );
      const { plan, items } = stockRoom(
        lib,
        arrangePlan(layout, recipe),
        recipe.swaps,
      );
      const slot = items.find((s) => s.name === query.get("focus"));
      assert.equal(slot.installed, id);
      const room = await buildRoom(lib, plan, recipe.finishes);
      const { group } = stageObject(room.root, room.patterns);
      room.pose(slot.carrier?.join(" / ") ?? "", slot.carrier ? 1 : 0);
      room.revealStorage(behindDoors(slot));
      const fixture = behindDoors(slot)
        ? room.root.getObjectByName(slot.support[0])
        : undefined;
      const item = room.root.getObjectByName(slot.name);
      for (const aspect of [0.74, 1.52])
        checkView(room.root, item, fixture, aspect);
      releaseObject(group);
    }
  } finally {
    Object.assign(globalThis, { self, createImageBitmap, fetch });
  }
});
