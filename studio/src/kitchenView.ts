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
    { joint: Joint; moving: { node: T.Object3D; rest: T.Matrix4 }[] }
  >();
  for (const row of plan.rows) {
    const model = models.get(row.model)!.clone();
    const { slots, controls } = lib.models[row.model];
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
      actions.set(row.name + " / " + joint.name, { joint, moving });
    }
    root.add(model);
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
      for (const { node, rest } of moving) {
        matrix
          .clone()
          .multiply(rest)
          .decompose(node.position, node.quaternion, node.scale);
      }
    }
  }
  return { root, patterns, actions: [...actions.keys()], pose };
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
  const draw = () => renderer.render(scene, camera);
  let current: Awaited<ReturnType<typeof buildRoom>> | undefined;
  let group: T.Group | undefined;
  let lastPlan: Plan | undefined;
  let version = 0;
  function fit() {
    controls.target.set(0, 0, 0);
    camera.position
      .set(0.45, 1.01, 1.35)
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
      group = stageObject(room.root, room.patterns).group;
      scene.add(group);
      if (plan !== lastPlan) fit();
      lastPlan = plan;
      draw();
      return room.actions;
    },
    pose(key: string, t: number) {
      current?.pose(key, t);
      draw();
    },
    dispose() {
      ++version;
      resize.disconnect();
      controls.dispose();
      if (group) releaseObject(group);
      light.dispose();
      renderer.dispose();
    },
  };
}
