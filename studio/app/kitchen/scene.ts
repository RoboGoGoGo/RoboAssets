import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { unzipSync, strFromU8 } from "fflate";
import { stageObject, studioLight, releaseObject } from "../../src/lighting";
import { motionMatrix, vector } from "../../src/geometry";
import type { Joint } from "../../src/assets";
import type { Vec3 } from "../../src/catalog";
import type { Pattern } from "../../src/finishes";

type Axis = Joint & {
  origin: Vec3;
  kind: string;
  upper: number;
  lower: number;
};
export type Fixture = Joint & { instance: string };
type Pose = { title: string; center: Vec3; joints: Record<string, number> };
type Assembly = {
  fixtures: Fixture[];
  poses: Pose[];
  patterns: Record<string, Pattern>;
};
export const views = ["Kitchen", "Robot", "Mug", "Plan"] as const;
export type View = (typeof views)[number];

export async function loadKitchen(signal: AbortSignal) {
  const response = await fetch("/home_kitchen.zip", { signal });
  if (!response.ok) throw Error("Kitchen package unavailable");
  const files = unzipSync(new Uint8Array(await response.arrayBuffer()));
  const assembly: Assembly = JSON.parse(strFromU8(files["preview.json"]));
  const arm: { joints: Axis[]; name: string } = JSON.parse(
    strFromU8(files["robot/mobile_panda.json"]),
  );
  const glb = files["sets/home_kitchen.glb"];
  const result = await new GLTFLoader().parseAsync(
    new Uint8Array(glb).buffer,
    "",
  );
  return { assembly, arm, scene: result.scene };
}
export function display(
  canvas: HTMLCanvasElement,
  model: Awaited<ReturnType<typeof loadKitchen>>,
) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
  const scene = new T.Scene();
  scene.background = new T.Color(0xeff1f4);
  const camera = new T.PerspectiveCamera(34, 1, 0.01, 60);
  const controls = new OrbitControls(camera, canvas);
  controls.maxPolarAngle = Math.PI / 2 - 0.015;
  controls.minDistance = 0.08;
  controls.maxDistance = 10;
  const { group, scale, center } = stageObject(
    model.scene,
    model.assembly.patterns,
  );
  scene.add(group);
  const light = studioLight(scene, renderer, 2048);
  const byName = new Map<string, T.Object3D>();
  const rest = new Map<T.Object3D, T.Matrix4>();
  model.scene.traverse((node) => {
    byName.set(node.userData.name ?? node.name, node);
    rest.set(node, node.matrix.clone());
  });
  function nodeFor(key: string) {
    const node = byName.get(key);
    if (!node) throw Error("Missing member " + key);
    return node;
  }
  const unit = nodeFor(model.arm.name);
  const { poses, fixtures } = model.assembly;
  function apply(instance: string, joint: Joint, matrix: T.Matrix4) {
    for (const key of joint.members) {
      const node = nodeFor(instance + "." + key);
      node.matrixAutoUpdate = false;
      node.matrix.multiplyMatrices(matrix, rest.get(node)!);
      node.matrixWorldNeedsUpdate = true;
    }
  }
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);
  function move(value: number) {
    const i = Math.min(Math.floor(value), poses.length - 2);
    const a = poses[i],
      b = poses[i + 1],
      u = value - i;
    unit.position.lerpVectors(vector(a.center), vector(b.center), u);
    const links = new Map<string, T.Matrix4>();
    for (const axis of model.arm.joints) {
      const q = T.MathUtils.lerp(
        a.joints[axis.name] ?? 0,
        b.joints[axis.name] ?? 0,
        u,
      );
      const travel = axis.upper - axis.lower;
      const matrix = motionMatrix(
        {
          ...axis,
          travel,
          pivot: axis.kind === "prismatic" ? null : axis.origin,
        },
        (q - axis.lower) / travel,
      );
      const parent = axis.parent && links.get(axis.parent);
      if (parent) matrix.premultiply(parent);
      links.set(axis.name, matrix);
      apply(model.arm.name, axis, matrix);
    }
    draw();
    return {
      drive: Math.round(
        1000 *
          (a.center[1] + (b.center[1] - a.center[1]) * u - poses[0].center[1]),
      ),
      lift: Math.round(
        1000 * T.MathUtils.lerp(a.joints.torso ?? 0, b.joints.torso ?? 0, u),
      ),
    };
  }
  let open: Fixture | undefined;
  function fixture(index: number, value: number) {
    if (open) apply(open.instance, open, new T.Matrix4());
    open = fixtures[index];
    if (open) apply(open.instance, open, motionMatrix(open, value));
    draw();
  }
  let view: View = "Kitchen";
  function look(target: T.Vector3, dir: T.Vector3, dist: number) {
    controls.target.copy(target);
    camera.position.copy(target).addScaledVector(dir.normalize(), dist);
    controls.update();
    draw();
  }
  function focus(id: string) {
    const node = nodeFor(id);
    const box = new T.Box3().setFromObject(node, true);
    const target = box.getCenter(new T.Vector3());
    const dir = new T.Vector3(0.43, 0.4, 1).applyQuaternion(node.quaternion);
    look(
      target,
      dir,
      Math.max(0.82, box.getSize(new T.Vector3()).length() * 2.1) /
        Math.min(1, camera.aspect),
    );
  }
  function frame(next: View) {
    view = next;
    const dims = Math.min(camera.aspect, 1.24);
    const point = (p: Vec3) => vector(p).sub(center).multiplyScalar(scale);
    if (view === "Robot")
      look(
        point([1.1, 0.91, 0.85]),
        new T.Vector3(1, 0.38, 0.42),
        1.15 / Math.min(1, dims),
      );
    if (view === "Mug")
      look(
        point([1.21, 1.53, 1.03]),
        new T.Vector3(1, 0.43, 0.2),
        0.44 / Math.min(1, dims),
      );
    if (view === "Plan")
      look(point([0, 0, 0]), new T.Vector3(0, 1, 0.0001), 3.99 / dims);
    if (view === "Kitchen")
      look(point([0, 0, 0.69]), new T.Vector3(1.22, 1.36, 1.14), 5.65 / dims);
  }
  const resize = new ResizeObserver(() => {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    frame(view);
  });
  resize.observe(canvas);
  return {
    move,
    frame,
    fixture,
    focus,
    poses,
    fixtures,
    dispose() {
      resize.disconnect();
      controls.dispose();
      releaseObject(group);
      light.dispose();
      renderer.dispose();
    },
  };
}
