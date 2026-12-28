import { reach, observe } from "./observation.ts";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { studioLight, stageObject, releaseObject } from "./lighting.ts";
import type { Pattern } from "./finishes.ts";
import type { Library, Plan, Recipe, Joint } from "./kitchen.ts";

const yup = ([x, y, z]: number[]) => new T.Vector3(x, z, -y);
export async function buildRoom(
  lib: Library,
  plan: Plan,
  choices: Recipe["finishes"],
) {
  const loader = new GLTFLoader();
  const root = new T.Group();
  const patterns: Record<string, Pattern> = {};
  const models = new Map<string, T.Group>();
  await Promise.all(
    Array.from(new Set(plan.rows.map((r) => r.model)), async (key) => {
      models.set(
        key,
        (await loader.parseAsync(lib.files[key + ".glb"].slice().buffer, ""))
          .scene,
      );
    }),
  );
  const actions = new Map<
    string,
    {
      joint: Joint;
      moving: { node: T.Object3D; rest: T.Matrix4; parent?: T.Matrix4 }[];
    }
  >();
  const storageDoors: T.Object3D[] = [];
  for (const row of plan.rows) {
    const model = models.get(row.model)!.clone();
    const { slots, controls, name } = lib.models[row.model];
    const parts = new Map<string, T.Object3D>();
    model.name = row.name;
    model.position.copy(yup(row.center));
    model.rotation.y = row.yaw;
    model.traverse((node) => {
      if (!(node instanceof T.Mesh)) return;
      const part = node.name;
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
    for (const joint of controls) {
      const moving = joint.nodes.map((key) => {
        const node = parts.get(key);
        if (!node) throw Error("Missing part " + key);
        node.updateMatrix();
        return { node, rest: node.matrix.clone() };
      });
      if (
        joint.name.startsWith("door") &&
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
      actions.set(unit + " / " + joint.name, { joint, moving });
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
    if (key.startsWith("door")) storageDoors.push(node);
  }
  function pose(selected: string, amount: number) {
    for (const [key, { joint, moving }] of actions) {
      const travel = key === selected ? amount * joint.travel : 0;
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
  const ceiling = root.getObjectByName("ceiling")!;
  ceiling.visible = false;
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
    reach: reach(root, plan.route),
    root,
    patterns,
    actions: [...actions.keys()],
    pose,
    ceiling,
    route,
    revealStorage,
  };
}

export function kitchenView(canvas: HTMLCanvasElement) {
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
  const draw = () => {
    if (!disposed) renderer.render(scene, camera);
  };
  let current: Awaited<ReturnType<typeof buildRoom>> | undefined;
  let observer: ReturnType<typeof observe> | undefined;
  let group: T.Group | undefined;
  let lastPlan: Plan | undefined;
  let version = 0;
  let showCeiling = false,
    showRoute = false,
    reveal = false;
  function fit() {
    controls.target.set(0, 0, 0);
    camera.position
      .set(showCeiling ? 0.12 : 0.45, showCeiling ? 0.01 : 1.01, 1.35)
      .normalize()
      .multiplyScalar(Math.max(3.5, 3.35 / camera.aspect));
    controls.update();
    draw();
  }
  controls.addEventListener("change", draw);
  const resize = new ResizeObserver(() => {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    const old = camera.aspect;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    if (Math.abs(old - camera.aspect) > 0.18) fit();
    else draw();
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
    async show(lib: Library, plan: Plan, choices: Recipe["finishes"]) {
      const ticket = ++version;
      const room = await buildRoom(lib, plan, choices);
      if (ticket !== version) {
        releaseObject(room.root);
        return;
      }
      if (group) {
        scene.remove(group);
        releaseObject(group);
      }
      current = room;
      // Calibrate before applying any cutaway left on from a previous recipe.
      observer = observe(room.root, "", false, draw);
      room.ceiling.visible = showCeiling;
      room.route.visible = showRoute;
      room.revealStorage(reveal);
      group = stageObject(room.root, room.patterns).group;
      scene.add(group);
      if (plan.template !== lastPlan?.template || plan.size !== lastPlan?.size)
        fit();
      lastPlan = plan;
      draw();
      return room.actions;
    },
    pose(key: string, t: number) {
      current?.pose(key, t);
      draw();
    },
    dispose() {
      disposed = true;
      ++version;
      resize.disconnect();
      controls.dispose();
      if (group) releaseObject(group);
      light.dispose();
      renderer.dispose();
    },
  };
}
