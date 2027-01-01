import { unzlibSync } from "fflate";
import { decode } from "./base64.ts";
import { digest } from "./checksum.ts";
import { frameKitchenItem, storageDoor } from "./itemCamera.ts";
import { kitchenItems } from "./kitchenItems.ts";
import { dishwasherDetails } from "./dishwasherDetails.ts";
import type { Rack, WashView } from "../../browser/wash.ts";
import type { Water } from "../../browser/water.ts";
import { applianceDetails } from "./applianceDetails.ts";
import { sinkWater } from "./sinkWater.ts";
import { sceneDrag } from "./sceneDrag.ts";
import { reach, observe } from "./observation.ts";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { studioLight, stageObject, releaseObject } from "./lighting.ts";
import { applyFinishes, type Pattern } from "./finishes.ts";
import { specimenFile } from "./produce.ts";
import { stockShadow } from "./kitchenContact.ts";
import type { Library, Plan, Recipe, Joint } from "./kitchen.ts";

const yup = ([x, y, z]: number[]) => new T.Vector3(x, z, -y);

function flameRing({ center, radius }: NonNullable<Joint["burner"]>) {
  const ring = new T.Group();
  ring.position.copy(yup(center));
  ring.position.y -= 0.003;
  ring.visible = false;
  const blue = new T.MeshBasicMaterial({
    color: 0x207bff,
    transparent: true,
    opacity: 0.84,
    depthWrite: false,
  });
  const core = new T.MeshBasicMaterial({ color: 0x86eeff });
  const jet = new T.ConeGeometry(0.004, 0.014, 7).translate(0, 0.007, 0);
  const count = radius > 0.04 ? 32 : 24;
  for (let i = 0; i < count; i++) {
    const angle = ((i + 0.5) * 2 * Math.PI) / count;
    const flame = new T.Mesh(jet, blue);
    const inner = new T.Mesh(jet, core);
    inner.scale.set(0.5, 0.65, 0.5);
    flame.add(inner);
    flame.position.setFromCylindricalCoords(radius + 0.002, angle, 0);
    flame.rotateY(angle);
    flame.rotateX(0.48);
    ring.add(flame);
  }
  return ring;
}

// Each swappable instance owns its mesh and textures. A drawer can contain two
// copies of an item, and replacing one must leave the other one's maps intact.
type Row = Plan["rows"][number];
const sourceKey = (row: Row) =>
  row.specimen || row.swappable ? "item." + row.name : row.model;

// Coalesce simultaneous requests for one packet. Parse a separate scene per
// slot, and release the shared bytes even when the request failed.
export function catalogLoader(request: (url: string) => Promise<Response>) {
  const pending = new Map<string, Promise<ArrayBuffer>>();
  async function download(url: string, name: string, expected: string) {
    const response = await request(url);
    if (!response.ok) throw Error("Missing catalog model " + name);
    const packet = await response.json();
    if (packet.name !== name) throw Error("Wrong catalog model " + name);
    const data = unzlibSync(decode(packet.file));
    if (globalThis.crypto?.subtle && (await digest(data)) !== expected)
      throw Error("Catalog mesh has changed " + name);
    return data.slice().buffer;
  }
  return async ({ name, catalog, sha256 }: Library["models"][string]) => {
    const expected = kitchenItems[name]?.scan?.sha256 ?? sha256;
    if (
      !expected ||
      !/^[a-f0-9]{64}$/.test(expected) ||
      !catalog ||
      !/^\d+\.\d+\.\d+$/.test(catalog) ||
      !/^[a-z0-9_]+$/.test(name)
    )
      throw Error("Unknown kitchen model");
    const url = `/catalog/${catalog}/${name}.json?v=${expected}`;
    if (!pending.has(url)) {
      pending.set(
        url,
        download(url, name, expected).finally(() => pending.delete(url)),
      );
    }
    return pending.get(url)!;
  };
}
const catalogMesh = catalogLoader((url) => fetch(url));

async function loadItem(
  lib: Library,
  loader: GLTFLoader,
  key: string,
  fresh: boolean,
  readModel = catalogMesh,
) {
  const data = fresh
    ? await specimenFile(key, "glb")
    : lib.models[key].catalog
      ? await readModel(lib.models[key])
      : lib.files[key + ".glb"].slice().buffer;
  return (await loader.parseAsync(data, "")).scene;
}

// Prepare all changes before touching the live scene. The group belongs to its
// carrier, so apply the new article's offset in the original closed-door frame.
export async function replaceItems(
  root: T.Group,
  plan: Plan,
  active: () => boolean,
  load: (key: string, fresh: boolean) => Promise<T.Group>,
) {
  const requests = plan.rows.flatMap((row) => {
    if (!row.specimen && !row.swappable) return [];
    const slot = root.getObjectByName(row.name);
    if (!slot || (!slot.userData.origin && !slot.userData.specimen))
      throw Error("Missing kitchen item " + row.name);
    if (
      slot.userData.specimen === row.specimen &&
      slot.userData.model === row.model
    )
      return [];
    return [{ slot, row }];
  });
  const results = await Promise.allSettled(
    requests.map(async ({ row }) =>
      load(row.specimen ?? row.model, !!row.specimen),
    ),
  );
  const failure = results.find((r) => r.status === "rejected");
  if (failure || !active()) {
    for (const result of results)
      if (result.status === "fulfilled") releaseObject(result.value);
    if (failure) throw failure.reason;
    return false;
  }
  for (const [i, result] of results.entries()) {
    if (result.status !== "fulfilled") continue;
    const { slot, row } = requests[i];
    const next = result.value;
    next.traverse((node) => {
      if (!(node instanceof T.Mesh)) return;
      node.castShadow = node.receiveShadow = true;
      node.name = slot.name + "." + (node.userData.name ?? node.name);
      node.userData.name = node.name;
    });
    if (!row.specimen) applyFinishes(next, {});
    const origin = slot.userData.origin as Row | undefined;
    if (origin) {
      next.position
        .copy(yup(row.center))
        .sub(yup(origin.center))
        .applyAxisAngle(new T.Vector3(0, 1, 0), -origin.yaw);
      next.rotation.y = row.yaw - origin.yaw;
    }
    if (slot.userData.rack) {
      const size = new T.Box3()
        .setFromObject(next, true)
        .getSize(new T.Vector3());
      slot.userData.rack.radius = Math.min(size.x, size.z) / 2;
    }
    for (const old of [...slot.children]) releaseObject(old);
    slot.add(next);
    if (!slot.userData.rack) {
      const shadow = stockShadow(slot);
      if (shadow) slot.add(shadow);
    }
    slot.userData.specimen = row.specimen;
    slot.userData.model = row.model;
  }
  return true;
}

export async function buildRoom(
  lib: Library,
  plan: Plan,
  choices: Recipe["finishes"],
  readModel = catalogMesh,
) {
  const loader = new GLTFLoader();
  const root = new T.Group();
  const patterns: Record<string, Pattern> = {};
  const models = new Map<string, T.Group>();
  const sources = new Map(plan.rows.map((row) => [sourceKey(row), row]));
  const loaded = await Promise.allSettled(
    Array.from(sources, async ([key, row]) => {
      models.set(
        key,
        await loadItem(
          lib,
          loader,
          row.specimen ?? row.model,
          !!row.specimen,
          readModel,
        ),
      );
    }),
  );
  const failed = loaded.find((result) => result.status === "rejected");
  if (failed) {
    for (const source of models.values()) releaseObject(source);
    throw failed.reason;
  }
  const actions = new Map<
    string,
    {
      joint: Joint;
      flame?: T.Group;
      moving: { node: T.Object3D; rest: T.Matrix4; parent?: T.Matrix4 }[];
    }
  >();
  const cooking: string[] = [];
  let espresso: ReturnType<typeof applianceDetails>;
  let machine: T.Group | undefined;
  let water: ReturnType<typeof sinkWater> | undefined;
  const fixtures = new Map<T.Object3D, string>();
  const storageDoors: T.Object3D[] = [];
  for (const row of plan.rows) {
    const model = models.get(sourceKey(row))!.clone();
    const { slots, controls, name } = lib.models[row.model];
    const parts = new Map<string, T.Object3D>();
    model.name = row.name;
    if (row.swappable || row.specimen) {
      model.userData.origin = row;
      model.userData.model = row.model;
      model.userData.specimen = row.specimen;
    }
    model.position.copy(yup(row.center));
    model.rotation.y = row.yaw;
    model.traverse((node) => {
      if (!(node instanceof T.Mesh)) return;
      const part = node.userData.name ?? node.name;
      parts.set(part, node);
      const name = row.name + "." + part;
      node.name = name;
      node.userData.name = name;
      const slot = slots[part];
      if (slot) {
        const finish = lib.finishes[slot][choices[slot]];
        const material = (node.material = new T.MeshStandardMaterial());
        const [r, g, b] = finish.rgb;
        material.color.setRGB(r / 255, g / 255, b / 255, T.SRGBColorSpace);
        material.metalness = finish.metal;
        material.roughness = finish.roughness;
        if (finish.pattern !== "plain")
          patterns[name] = finish.pattern as Pattern;
      }
    });
    if (name === "espresso_machine") {
      machine = model;
      espresso = applianceDetails(name, model, parts);
    }
    if (name === "sink") water = sinkWater(model);
    for (const joint of controls) {
      const moving = joint.nodes.map((key) => {
        const node = parts.get(key);
        if (!node) throw Error("Missing part " + key);
        node.updateMatrix();
        return { node, rest: node.matrix.clone() };
      });
      if (
        storageDoor(joint.name) &&
        (name === "wall_cabinet" ||
          name === "cabinet" ||
          name.startsWith("refrigerator_"))
      ) {
        for (const { node } of moving) storageDoors.push(node);
      }
      const title = lib.models[row.model].name;
      const unit = plan.inventory.some(
        (s) => s.base.name === row.name && s.options && !s.carrier,
      )
        ? title
        : row.name;
      const key = unit + " / " + joint.name;
      const flame = joint.burner && flameRing(joint.burner);
      if (flame) {
        flame.name = key + " / flame";
        flame.traverse((node) => {
          node.userData.instance = row.name;
        });
        model.add(flame);
      }
      if (joint.name === "lift_lid") {
        for (const { node } of moving)
          node.userData.instance = row.name + "_lid";
      }
      if (flame || joint.name === "lift_lid") cooking.push(key);
      actions.set(key, { joint, moving, flame });
      for (const { node } of moving) fixtures.set(node, key);
    }
    root.add(model);
  }
  // Stored articles are independent room objects. Express their resting
  // transform in the carrier frame so rotations work on every wall.
  const instances = new Map(root.children.map((o) => [o.name, o]));
  for (const { base, carrier } of plan.inventory) {
    const node = instances.get(base.name);
    if (!carrier || !node) continue;
    const [owner, key] = carrier;
    const parent = instances.get(owner)!;
    parent.updateMatrix();
    node.updateMatrix();
    const action = actions.get(owner + " / " + key)!;
    action.moving.push({
      node,
      parent: parent.matrix.clone(),
      rest: parent.matrix.clone().invert().multiply(node.matrix),
    });
    node.userData.carrier = key;
    if (key.startsWith("drawer")) node.userData.drawerOwner = owner;
    if (storageDoor(key)) storageDoors.push(node);
  }
  const dishwasher = instances.get("dishwasher");
  const stock: Record<Rack, T.Object3D[]> = { lower_rack: [], upper_rack: [] };
  for (const { base, carrier } of plan.inventory) {
    const article = instances.get(base.name);
    if (
      article &&
      carrier?.[0] === "dishwasher" &&
      (carrier[1] === "lower_rack" || carrier[1] === "upper_rack")
    )
      stock[carrier[1]].push(article);
  }
  const wash =
    dishwasher &&
    actions.has("dishwasher / door") &&
    dishwasherDetails(dishwasher, stock);
  let levels: Record<string, number> = {};
  function pose(
    action: string,
    value: number,
    cookingLevels: Record<string, number> = {},
    waterState?: Water,
    washState?: WashView,
  ) {
    levels = { [action]: value, ...cookingLevels };
    if (value && / \/ (upper|lower)_rack$/.test(action)) {
      levels[action.split(" / ")[0] + " / door"] = 1;
    }
    water?.(
      levels["sink / spout"] ?? 0,
      levels["sink / flow"] ?? 0,
      levels["sink / litres"] ?? 0,
      waterState,
    );
    if (wash) {
      const interior = wash(
        {
          door: levels["dishwasher / door"],
          lower_rack: levels["dishwasher / lower_rack"],
          upper_rack: levels["dishwasher / upper_rack"],
          spray_arm: levels["dishwasher / spray_arm"],
        },
        washState,
      );
      for (const { node } of actions.get("dishwasher / door")!.moving)
        node.visible = !interior;
    }
    const toast = levels["slot_toaster / control"];
    if (toast) levels["slot_toaster / carriage"] = toast;
    if (espresso) {
      const portafilter = levels["espresso_machine / portafilter"] ?? 0;
      const water_tank = levels["espresso_machine / water_tank"] ?? 0;
      const cupX = levels["espresso_machine / cupX"] ?? 0;
      const reservoir = levels["espresso_machine / reservoir"] ?? 1000;
      if (portafilter > 0.01 || water_tank > 0.01 || cupX !== 0 || !reservoir)
        levels["espresso_machine / control"] = 0;
      espresso.update(
        !!levels["espresso_machine / control"],
        levels["espresso_machine / millilitres"] ?? 0,
        { water_tank, portafilter },
        undefined,
        { cupX: cupX < 0 ? null : cupX, reservoir },
      );
    }
    for (const [key, { joint, moving, flame }] of actions) {
      const fraction = levels[key] ?? 0;
      const travel = fraction * joint.travel;
      if (flame) {
        flame.visible = fraction > 0;
        flame.scale.y = 0.28 + 0.72 * fraction;
      }
      const axis = yup(joint.axis);
      const matrix = new T.Matrix4();
      if (joint.pivot) {
        const pivot = yup(joint.pivot);
        matrix
          .makeTranslation(pivot)
          .multiply(new T.Matrix4().makeRotationAxis(axis, travel))
          .multiply(new T.Matrix4().makeTranslation(pivot.negate()));
      } else matrix.makeTranslation(axis.multiplyScalar(travel));
      for (const { node, rest, parent } of moving) {
        (parent ? parent.clone().multiply(matrix) : matrix.clone())
          .multiply(rest)
          .decompose(node.position, node.quaternion, node.scale);
      }
    }
  }
  function bindFixtures(
    canvas: HTMLCanvasElement,
    camera: T.PerspectiveCamera,
    change: (key: string, value: number) => void,
    selectItem?: ItemTap,
  ) {
    return sceneDrag(
      canvas,
      camera,
      root,
      (node) => fixtures.has(node),
      (hit, rect) => {
        const key = fixtures.get(hit.object)!;
        const { joint } = actions.get(key)!;
        const start = levels[key] ?? 0;
        // Project the grabbed point on its real hinge arc or slide, in the
        // parent frame of the part. This also accounts for rotated cabinets.
        const parent = hit.object.parent!;
        const grabbed = parent.worldToLocal(hit.point.clone());
        const axis = yup(joint.axis);
        const pivot = joint.pivot && yup(joint.pivot);
        const project = (fraction: number) => {
          const travel = (fraction - start) * joint.travel;
          const point = grabbed.clone();
          if (pivot) point.sub(pivot).applyAxisAngle(axis, travel).add(pivot);
          else point.addScaledVector(axis, travel);
          point.applyMatrix4(parent.matrixWorld).project(camera);
          return new T.Vector2(
            (point.x * rect.width) / 2,
            (-point.y * rect.height) / 2,
          );
        };
        const origin = project(start);
        const path = Array.from({ length: 101 }, (_, i) =>
          project(i / 100).sub(origin),
        );
        const short = path.every((p) => p.length() < 14);
        let previous = start;
        return {
          tap: () => change(key, start >= 0.5 ? 0 : 1),
          drag(dx, dy) {
            // A knob or a slide viewed end-on has very little screen travel.
            if (short)
              return change(key, T.MathUtils.clamp(start + dx / 120, 0, 1));
            const pointer = new T.Vector2(dx, dy);
            let best = Infinity,
              value = previous;
            for (const [i, point] of path.entries()) {
              const score =
                point.distanceToSquared(pointer) +
                16 * (i / 100 - previous) ** 2;
              if (score < best) {
                best = score;
                value = i / 100;
              }
            }
            if (value !== previous) change(key, value);
            previous = value;
          },
        };
      },
      (node) => {
        // A replacement can have a different mesh hierarchy. Its placement
        // group keeps the same name, including when it rides a sliding rack.
        for (let item: T.Object3D | null = node; item; item = item.parent)
          if (item.userData.origin) return selectItem?.(item.name);
      },
    );
  }
  const ceiling = root.getObjectByName("ceiling")!;
  ceiling.visible = false;
  const enclosure = root.getObjectByName("kitchen_enclosure");
  if (enclosure) enclosure.visible = false;
  // Task lights move with their cabinet. Work in room metres before staging.
  root.updateMatrixWorld(true);
  const strips: T.Mesh[] = [];
  root.traverse((node) => {
    if (node instanceof T.Mesh && node.name.endsWith(".light_strip"))
      strips.push(node);
  });
  for (const strip of strips) {
    const lamp = new T.PointLight(0xffedce, 0.005, 0, 2);
    new T.Box3().setFromObject(strip).getCenter(lamp.position);
    lamp.position.y -= 0.025;
    strip.worldToLocal(lamp.position);
    strip.add(lamp);
  }
  const route = new T.Group();
  const material = new T.MeshBasicMaterial({ color: 0x148372 });
  const disc = new T.CircleGeometry(0.038, 16);
  const points = plan.route.map(([x, y]) => new T.Vector3(x, 0.009, -y));
  for (let i = 1; i < points.length; i++) {
    const from = points[i - 1],
      to = points[i];
    const count = Math.ceil(from.distanceTo(to) / 0.13);
    for (let j = 1; j <= count; j++) {
      const mark = new T.Mesh(disc, material);
      mark.userData.guide = true;
      mark.position.lerpVectors(from, to, j / count);
      mark.rotation.x = -Math.PI / 2;
      route.add(mark);
    }
  }
  route.visible = false;
  root.add(route);
  // Hide complete door assemblies, including handles and door racks. This
  // cutaway leaves the installed geometry and each fixture's pose intact.
  function revealStorage(reveal: boolean) {
    for (const node of storageDoors) node.visible = !reveal;
  }
  return {
    machine,
    reach: reach(root, plan.route),
    root,
    patterns,
    cooking,
    actions: [...actions.keys()].filter((key) => !cooking.includes(key)),
    bindFixtures,
    pose,
    ceiling,
    route,
    revealStorage,
  };
}

type ItemTap = (name: string) => (() => void) | undefined;

export function kitchenView(
  canvas: HTMLCanvasElement,
  onFixture: (key: string, value: number) => void,
  selectItem?: ItemTap,
) {
  let unbind = () => {};
  const renderer = new T.WebGLRenderer({ canvas, antialias: true });
  const scene = new T.Scene();
  scene.background = new T.Color(0xe9edee);
  const light = studioLight(scene, renderer, 1536);
  const camera = new T.PerspectiveCamera(36, 1, 0.02, 40);
  const controls = new OrbitControls(camera, canvas);
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.minDistance = 0.24;
  controls.maxDistance = 9;
  let disposed = false;
  // A swap, a control update and a resize may all land in the same frame.
  // Only a scene edit needs to rerender the fixed light's shadow map.
  let pending: number | undefined;
  renderer.shadowMap.autoUpdate = false;
  const redrawCamera = () => {
    if (disposed || pending !== undefined) return;
    pending = requestAnimationFrame(() => {
      pending = undefined;
      renderer.render(scene, camera);
    });
  };
  const draw = () => {
    renderer.shadowMap.needsUpdate = true;
    redrawCamera();
  };
  let current: Awaited<ReturnType<typeof buildRoom>> | undefined;
  let observer: ReturnType<typeof observe> | undefined;
  let group: T.Group | undefined;
  let lastPlan: Plan | undefined;
  let version = 0;
  let showCeiling = false,
    showRoute = false,
    reveal = false;
  let vesselsVisible = false;
  let focused: { name: string; fixture?: string } | undefined;
  function resetLens() {
    focused = undefined;
    camera.near = 0.02;
    camera.zoom = 1;
    camera.updateProjectionMatrix();
  }
  function inspectItem(name: string, fixture?: string) {
    const item = current?.root.getObjectByName(name);
    if (!current || !item) return;
    focused = { name, fixture };
    controls.minDistance = 0.042;
    frameKitchenItem(
      current.root,
      item,
      camera,
      controls.target,
      fixture ? current.root.getObjectByName(fixture) : undefined,
    );
    controls.update();
    redrawCamera();
  }
  function fit() {
    resetLens();
    controls.minDistance = 0.24;
    controls.target.set(0, 0, 0);
    camera.position
      .set(showCeiling ? 0.12 : 0.45, showCeiling ? 0.01 : 1.01, 1.35)
      .normalize()
      .multiplyScalar(Math.max(3.5, 3.35 / camera.aspect));
    controls.update();
    draw();
  }
  let navigating = false;
  controls.addEventListener("start", () => {
    navigating = true;
  });
  controls.addEventListener("end", () => {
    navigating = false;
  });
  controls.addEventListener("change", () => {
    if (navigating) focused = undefined;
    redrawCamera();
  });
  const resize = new ResizeObserver(() => {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    const old = camera.aspect;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    if (focused && old !== camera.aspect)
      inspectItem(focused.name, focused.fixture);
    else if (Math.abs(old - camera.aspect) > 0.18) fit();
    else redrawCamera();
  });
  resize.observe(canvas);
  fit();
  return {
    fit,
    observe() {
      return observer;
    },
    reach(label: string) {
      current?.reach?.(label);
      draw();
    },
    layers(roof: boolean, path: boolean, storage: boolean) {
      const refit = showCeiling !== roof;
      showCeiling = roof;
      showRoute = path;
      reveal = storage;
      if (current) {
        current.ceiling.visible = roof;
        current.route.visible = path;
        current.revealStorage(reveal);
        if (refit) fit();
        else draw();
      }
    },
    async changeItems(lib: Library, plan: Plan) {
      if (!current || !observer) return;
      const ticket = ++version;
      const loader = new GLTFLoader();
      if (
        !(await replaceItems(
          current.root,
          plan,
          () => ticket === version,
          (key, fresh) => loadItem(lib, loader, key, fresh),
        ))
      )
        return;
      observer.reindex();
      // Follow a focused placement through a change in size or setback.
      // OrbitControls clears focus once the user moves the camera manually.
      if (focused) inspectItem(focused.name, focused.fixture);
      draw();
      return { ...observer };
    },
    async show(lib: Library, plan: Plan, choices: Recipe["finishes"]) {
      const ticket = ++version;
      const room = await buildRoom(lib, plan, choices);
      if (ticket !== version) {
        releaseObject(room.root);
        return;
      }
      unbind();
      if (group) {
        scene.remove(group);
        releaseObject(group);
      }
      if (vesselsVisible) fit();
      vesselsVisible = false;
      current = room;
      // Calibrate before applying any cutaway left on from a previous recipe.
      observer = observe(room.root, "", false, draw);
      room.ceiling.visible = showCeiling;
      room.route.visible = showRoute;
      room.revealStorage(reveal);
      group = stageObject(room.root, room.patterns).group;
      for (const row of plan.rows) {
        if (!row.specimen && !row.swappable) continue;
        const item = room.root.getObjectByName(row.name);
        if (!item || item.userData.rack) continue;
        const shadow = stockShadow(item);
        if (shadow) item.add(shadow);
      }
      scene.add(group);
      unbind = room.bindFixtures(canvas, camera, onFixture, selectItem);
      if (
        plan.template !== lastPlan?.template ||
        plan.size !== lastPlan?.size ||
        (focused && !room.root.getObjectByName(focused.name))
      )
        fit();
      lastPlan = plan;
      draw();
      return { actions: room.actions, cooking: room.cooking };
    },
    inspectItem,
    inspectDishwasher() {
      const washer = current?.root.getObjectByName("dishwasher");
      if (!washer) return;
      resetLens();
      washer.localToWorld(controls.target.set(0, 0.45, 0.12));
      washer.localToWorld(camera.position.set(0.35, 0.96, 1.85));
      controls.update();
      redrawCamera();
    },
    inspectMachine() {
      const machine = current?.machine;
      if (!machine) return;
      resetLens();
      machine.localToWorld(controls.target.set(-0.04, 0.18, 0));
      machine.localToWorld(camera.position.set(-0.47, 0.48, 0.76));
      controls.update();
      redrawCamera();
    },
    isCooking(key: string) {
      return current?.cooking.includes(key);
    },
    pose(
      key: string,
      t: number,
      levels: Record<string, number>,
      waterState?: Water,
      washState?: WashView,
    ) {
      current?.pose(key, t, levels, waterState, washState);
      if (current && vesselsVisible !== !!waterState?.placed) {
        vesselsVisible = !!waterState?.placed;
        const sink = current.root.getObjectByName("sink");
        if (vesselsVisible && sink) {
          resetLens();
          sink.localToWorld(controls.target.set(0, 0.87, 0.035));
          sink.localToWorld(camera.position.set(0.15, 1.94, 0.76));
          controls.update();
        } else fit();
      }
      draw();
    },
    dispose() {
      disposed = true;
      if (pending !== undefined) cancelAnimationFrame(pending);
      ++version;
      unbind();
      resize.disconnect();
      controls.dispose();
      if (group) releaseObject(group);
      light.dispose();
      renderer.dispose();
    },
  };
}
