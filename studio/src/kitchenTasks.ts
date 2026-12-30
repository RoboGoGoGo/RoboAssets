import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { unzipSync, strFromU8 } from "fflate";
import { sceneDrag } from "./sceneDrag.ts";
import { releaseObject } from "./lighting.ts";

type Frame = [
  string,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  boolean,
];
export type Trial = {
  title: string;
  item: string;
  fixture: string;
  axis?: number[];
  pivot?: number[];
  nodes: string[];
  height: number;
  frames: Frame[];
  boxes: { name: string; size: number[]; center: number[] }[];
  lift: number;
  error: number;
  held: number;
  door_angle_at_rest?: number | null;
  success: boolean;
};
export function decodeTrials(bytes: Uint8Array) {
  const files = unzipSync(bytes);
  const trials: Record<string, Trial> = JSON.parse(
    strFromU8(files["tasks.json"]),
  );
  return { files, trials };
}
type Bundle = ReturnType<typeof decodeTrials>;
const vec = ([x, y, z]: number[]) => new T.Vector3(x, z, -y);
export async function workcell({ files }: Bundle, t: Trial) {
  const loader = new GLTFLoader();
  const model = async (key: string) =>
    (await loader.parseAsync(files[key + ".glb"].slice().buffer, "")).scene;
  const group = new T.Group(),
    article = new T.Group();
  const item = await model(t.item);
  item.position.y -= t.height / 2;
  item.traverse((node) => (node.userData.instance = t.item));
  article.add(item);
  group.add(article);
  const moving = new T.Group();
  if (t.axis) {
    const fixture = await model(t.fixture);
    fixture.traverse((node) => (node.userData.instance = t.fixture));
    group.add(fixture, moving);
    for (const name of t.nodes) {
      const node = fixture.getObjectByName(name);
      if (!node) throw Error("Missing joint part " + name);
      moving.attach(node);
    }
  }
  const pads = new Map<string, T.Mesh>();
  for (const {
    name,
    center,
    size: [x, y, z],
  } of t.boxes) {
    const pad = name.startsWith("pad");
    const box = new T.Mesh(
      z === undefined
        ? new T.CylinderGeometry(x / 2, x / 2, y, 48)
        : new T.BoxGeometry(x, z, y),
      new T.MeshStandardMaterial({
        color: pad ? 0x1564c0 : name === "plate" ? 0xf7eee3 : 0xb29978,
      }),
    );
    box.name = name;
    box.position.copy(vec(center));
    group.add(box);
    if (pad) pads.set(name, box);
  }
  let current = 0;
  function pose(index: number) {
    current = index;
    const [, , q, x, y, z, w, i, j, k, lx, ly, lz, rx, ry, rz] =
      t.frames[index];
    article.position.copy(vec([x, y, z]));
    article.quaternion.set(i, k, -j, w).normalize();
    pads.get("pad_left")!.position.copy(vec([lx, ly, lz]));
    pads.get("pad_right")!.position.copy(vec([rx, ry, rz]));
    if (t.axis) {
      const axis = vec(t.axis);
      if (t.pivot) {
        const pivot = vec(t.pivot);
        moving.quaternion.setFromAxisAngle(axis, q);
        moving.position
          .copy(pivot)
          .sub(pivot.clone().applyQuaternion(moving.quaternion));
      } else moving.position.copy(axis.multiplyScalar(q));
    }
  }
  pose(0);
  function bindReplay(
    canvas: HTMLCanvasElement,
    camera: T.PerspectiveCamera,
    jump: (frame: number) => void,
  ) {
    const handles = new Set<T.Object3D>(pads.values());
    article.traverse((node) => handles.add(node));
    moving.traverse((node) => handles.add(node));
    return sceneDrag(
      canvas,
      camera,
      group,
      (node) => handles.has(node),
      (_, rect) => {
        const start = current;
        jump(start);
        const last = t.frames.length - 1;
        return {
          tap() {
            const next = t.frames.findIndex(
              ([phase], i) => i > start && phase !== t.frames[start][0],
            );
            jump(next < 0 ? 0 : next);
          },
          drag(dx) {
            const offset = Math.round((dx * last) / (rect.width * 0.7));
            jump(T.MathUtils.clamp(start + offset, 0, last));
          },
        };
      },
    );
  }
  return {
    group,
    pose,
    article,
    moving,
    bindReplay,
    loading: t.door_angle_at_rest != null,
  };
}

export function taskView(
  canvas: HTMLCanvasElement,
  cell: Awaited<ReturnType<typeof workcell>>,
  jump: (frame: number) => void,
) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(38, 1, 0.01, 20);
  scene.background = new T.Color(0xe9edee);
  const light = new T.DirectionalLight(0xfff8ed, 2);
  light.position.set(-2, 4, 3);
  scene.add(cell.group, light, new T.HemisphereLight(0xffffff, 0xe4e9fc, 2.1));
  const orbit = new OrbitControls(camera, canvas);
  if (cell.loading) {
    // A right-hand view separates the landing pad from the door swing.
    const counter = cell.group.getObjectByName("landing")!.position.y < 0.1;
    orbit.target.set(-0.2, counter ? 0.13 : 0.59, 0.42);
    camera.position.set(1.06, counter ? 1.32 : 1.64, counter ? 2.39 : 2.95);
  } else {
    orbit.target.set(-0.17, 0.8, 0.44);
    camera.position.set(-1.32, 1.72, 2.95);
  }
  orbit.update();
  let disposed = false;
  function paint() {
    if (!disposed) renderer.render(scene, camera);
  }
  const resize = new ResizeObserver(() => {
    camera.aspect = canvas.clientWidth / Math.max(1, canvas.clientHeight);
    camera.updateProjectionMatrix();
    renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
    paint();
  });
  resize.observe(canvas);
  orbit.addEventListener("change", paint);
  const unbind = cell.bindReplay(canvas, camera, jump);
  return {
    paint,
    dispose() {
      disposed = true;
      unbind();
      resize.disconnect();
      orbit.dispose();
      renderer.dispose();
    },
  };
}
export function releaseCell(cell: Awaited<ReturnType<typeof workcell>>) {
  releaseObject(cell.group);
}
