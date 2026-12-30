// Capture in the visual root's metre frame. Studio's layout scale and orbit
// camera must never change the sensor intrinsics or depth.
import * as T from "three";
import panda from "../data/panda-cameras.json" with { type: "json" };

const V = T.Vector3;
export type Lens = {
  eye: T.Vector3;
  aim: T.Vector3;
  up: T.Vector3;
  fov: number;
};
export type Adjustment = {
  x: number;
  y: number;
  z: number;
  yaw: number;
  pitch: number;
  fov: number;
};
export const neutral: Adjustment = {
  x: 0,
  y: 0,
  z: 0,
  yaw: 0,
  pitch: 0,
  fov: 0,
};
export type Settings = {
  camera: string;
  target: string;
  width: number;
  seed: number;
  adjust: Record<string, Adjustment>;
};
export const resolutions = { Demo: 960, VLA: 320 } as const;
export const defaults: Settings = {
  camera: "Station",
  target: "",
  width: resolutions.Demo,
  seed: 0,
  adjust: {},
};
export type Sample = {
  mesh: T.Mesh;
  matrix: T.Matrix4;
  bounds: T.Box3;
  id: number;
  gripper: boolean;
};
export type Snapshot = {
  samples: Sample[];
  names: string[];
  lenses: Record<string, Lens>;
  target: string;
};
export const reachFrames = Object.keys(panda.frames);
const up = new V(0, 1, 0);
const center = (box: T.Box3) => box.getCenter(new V());
const frame = (a: number[]) => new T.Matrix4().fromArray(a).transpose();
export function reach(root: T.Group, route: number[][]) {
  const robot = root.getObjectByName("mobile_panda");
  if (!robot || route.length !== 4) return;
  const park = robot.position.clone();
  const moving: { node: T.Mesh; link: string; rest: T.Matrix4 }[] = [];
  robot.traverse((node) => {
    if (!(node instanceof T.Mesh)) return;
    const part = node.name.slice("mobile_panda.".length);
    const link = (panda.parts as Record<string, string>)[part];
    if (!link) return;
    node.updateMatrix();
    moving.push({ node, link, rest: node.matrix.clone() });
  });
  return (name: string) => {
    const pose: Record<string, number[]> =
      panda.frames[name as keyof typeof panda.frames] ?? {};
    const [x, y] = route.at(-1)!;
    robot.position.copy(name === "Parked" ? park : new V(x, park.y, -y));
    for (const { node, link, rest } of moving) {
      const matrix = pose[link] ? frame(pose[link]).multiply(rest) : rest;
      matrix.decompose(node.position, node.quaternion, node.scale);
    }
  };
}

export function random(seed: number) {
  let n = seed >>> 0;
  return () => {
    n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
    return n / 4294967296;
  };
}
export function cameraFor(lens: Lens, settings: Settings) {
  const { width, seed } = settings,
    height = Math.round((width * 5) / 8);
  const delta = settings.adjust[settings.camera] ?? neutral;
  const next = random(seed);
  const jitter = (max: number) => (seed ? (next() * 2 - 1) * max : 0);
  const fov = delta.fov || lens.fov;
  const focal =
    (height / (2 * Math.tan(T.MathUtils.degToRad(fov / 2)))) *
    (1 + jitter(0.05));
  const camera = new T.PerspectiveCamera(
    T.MathUtils.radToDeg(2 * Math.atan(height / (2 * focal))),
    width / height,
    0.012,
    100,
  );
  camera.position.copy(lens.eye);
  camera.up.copy(lens.up);
  camera.lookAt(lens.aim);
  camera.translateX(delta.x + jitter(0.015));
  camera.translateY(delta.y + jitter(0.015));
  camera.translateZ(-delta.z + jitter(0.015));
  camera.rotateY(-T.MathUtils.degToRad(delta.yaw + jitter(2)));
  camera.rotateX(T.MathUtils.degToRad(delta.pitch + jitter(2)));
  camera.updateMatrixWorld();
  return { camera, width, height, focal, exposure: 1 + jitter(0.22) };
}

export function observe(
  root: T.Object3D,
  preferred = "",
  task = false,
  refresh?: () => void,
) {
  // Save initial external camera positions once per scene. A moving target
  // must not silently steer a fixed observation camera.
  const reference = new Map<string, T.Box3>();
  const names = ["background"];
  const entries: {
    mesh: T.Mesh;
    id: number;
    gripper: boolean;
    part: string;
  }[] = [];
  const ids = new Map<string, number>();
  // A specimen swap preserves instance IDs, camera extrinsics and the
  // original target framing. Refresh only the meshes and their bounds.
  const reindex = () => {
    entries.length = 0;
    root.traverse((node) => {
      if (!(node instanceof T.Mesh) || node.userData.guide) return;
      const full = String(node.userData.name ?? node.name);
      const name = node.userData.instance || full.split(".")[0] || "fixture";
      if (!ids.has(name)) {
        ids.set(name, names.length);
        names.push(name);
      }
      const part = full.split(".").at(-1)!;
      const gripper =
        /^(left_pad|right_pad|finger_joint[12]_|pad_left|pad_right)/.test(part);
      entries.push({ mesh: node, id: ids.get(name)!, gripper, part });
      if (!node.geometry.boundingBox) node.geometry.computeBoundingBox();
    });
  };
  reindex();
  const capture = (interior = false) => {
    root.updateWorldMatrix(true, true);
    const inverse = root.matrixWorld.clone().invert();
    return entries.flatMap(({ mesh, id, gripper, part }) => {
      for (let p: T.Object3D | null = mesh; p && p !== root; p = p.parent)
        if (
          !p.visible &&
          !(interior && ["ceiling", "kitchen_enclosure"].includes(p.name))
        )
          return [];
      const matrix = inverse.clone().multiply(mesh.matrixWorld);
      const bounds = mesh.geometry.boundingBox!.clone().applyMatrix4(matrix);
      return [{ mesh, id, gripper, matrix, bounds, part }];
    });
  };
  const all = new T.Box3();
  const resting = capture();
  for (const entry of resting) {
    const name = names[entry.id];
    if (!reference.has(name)) reference.set(name, new T.Box3());
    reference.get(name)!.union(entry.bounds);
    all.union(entry.bounds);
  }
  const box = all.getSize(new V()),
    middle = center(all);
  const targets = Array.from(reference.keys())
    .filter((n) => n !== "ceiling")
    .sort();
  const first =
    [
      preferred,
      "cortado_mug",
      "television_remote",
      "bedside_radio_120mm",
      "detergent_carton",
      "shampoo",
      "cordless_drill",
      "tea_cup",
      "mobile_panda",
    ].find((k) => reference.has(k)) ??
    targets.find((k) => !/(wall|floor|shell)/.test(k)) ??
    targets[0];
  const pandaNode = root.getObjectByName("mobile_panda");
  // Bind the camera to the visible member. Fixed catalog rooms apply poses
  // directly to member meshes, while designer rooms also move the base.
  const attachments = Object.entries(panda.mounts).map(([key, mount]) => {
    const member = entries.find(
      (e) => e.part === mount.part && names[e.id] === "mobile_panda",
    )?.mesh;
    return { key, mount, member, rest: member?.matrix.clone().invert() };
  });
  function snapshot(request: string): Snapshot {
    const samples = capture(names.includes("kitchen_enclosure"));
    const target = reference.has(request) ? request : first;
    const focus = center(reference.get(target)!);
    const lenses: Record<string, Lens> = {};
    const distance = Math.max(0.55, Math.max(box.x, box.z) * 0.42);
    const eyeY = task ? 1.42 : Math.min(2.28, Math.max(1.45, box.y * 0.8));
    for (const sign of [-1, 1]) {
      const eye = new V(
        middle.x + distance * sign,
        eyeY,
        middle.z + box.z * 0.39,
      );
      lenses[sign < 0 ? "Front left" : "Front right"] = {
        eye,
        aim: focus,
        up,
        fov: 58,
      };
    }
    lenses.Overhead = {
      eye: new V(
        middle.x,
        task ? 2.28 : Math.max(2.25, all.max.y - 0.18),
        middle.z,
      ),
      aim: new V(middle.x, 0, middle.z),
      up: new V(0, 0, -1),
      fov: 92,
    };
    const approach = middle.clone().sub(focus).setY(0);
    if (approach.length() < 0.2 || task) approach.set(0, 0, 1);
    // Aim from outside the target even when inspecting furniture or vehicles.
    const radius = reference.get(target)!.getSize(new V()).length() / 2;
    const eye = focus
      .clone()
      .addScaledVector(approach.normalize(), Math.max(0.94, radius * 1.6));
    eye.y += Math.max(0.42, radius * 0.7);
    const start = eye.clone().sub(focus);
    for (const angle of [0, 0.55, -0.55, 1.1, -1.1, Math.PI]) {
      eye.copy(start).applyAxisAngle(up, angle).add(focus);
      if (!resting.some((p) => p.bounds.distanceToPoint(eye) < 0.035)) break;
    }
    const storage = root.getObjectByName(target.split("__")[0]);
    // Fixed sightline from the aisle, including when a door hides the target.
    if (
      storage &&
      (target.includes("__drawer") ||
        target.includes("__door") ||
        target.startsWith("refrigerator_"))
    ) {
      eye
        .copy(focus)
        .add(
          new V(
            0,
            target.includes("__drawer") ? 0.87 : 0.08,
            0.96,
          ).applyQuaternion(storage.quaternion),
        );
    }
    if (target === "whole_milk") {
      const fridge = root.children.find((c) =>
        c.name.startsWith("refrigerator_"),
      );
      if (fridge)
        eye
          .copy(focus)
          .add(new V(0, 0.06, 0.94).applyQuaternion(fridge.quaternion));
    }
    if (task) {
      // Keep a fixed camera outside the central lift path and the door arc.
      eye.set(-0.34, 1.28, 1.25);
    }
    lenses.Station = { eye, aim: focus, up, fov: 55 };
    if (pandaNode) {
      const base = root.matrixWorld
        .clone()
        .invert()
        .multiply(pandaNode.matrixWorld);
      for (const { key, mount, member, rest } of attachments) {
        const m =
          member && rest
            ? root.matrixWorld
                .clone()
                .invert()
                .multiply(member.matrixWorld)
                .multiply(rest)
            : base;
        lenses[key === "onboard" ? "Onboard" : "Wrist"] = {
          eye: new V(...mount.eye).applyMatrix4(m),
          aim: new V(...mount.aim).applyMatrix4(m),
          up: new V(...mount.up).transformDirection(m),
          fov: mount.fov,
        };
      }
    }
    if (task) {
      const pads = new T.Box3();
      for (const s of samples) if (s.gripper) pads.union(s.bounds);
      const aim = center(pads);
      lenses["Gripper"] = {
        eye: aim
          .clone()
          .add(
            names.includes("drawers")
              ? new V(0, 0.27, 0.065)
              : new V(0, 0.064, 0.158),
          ),
        aim,
        up,
        fov: 78,
      };
    }
    return { samples, names, lenses, target };
  }
  return { root, targets, first, snapshot, refresh, reindex };
}
export type Observer = ReturnType<typeof observe>;

export function frustumGuide(root: T.Object3D, camera: T.PerspectiveCamera) {
  const vertices: T.Vector3[] = [];
  const p = camera.position;
  const corners = [
    [-1, 1],
    [1, 1],
    [1, -1],
    [-1, -1],
  ].map(([x, y]) =>
    new V(x, y, 0)
      .unproject(camera)
      .sub(p)
      .normalize()
      .multiplyScalar(0.48)
      .add(p),
  );
  corners.forEach((v, i) => vertices.push(p, v, v, corners[(i + 1) % 4]));
  const guide = new T.LineSegments(
    new T.BufferGeometry().setFromPoints(vertices),
    new T.LineBasicMaterial({
      color: 0xf36224,
      depthTest: false,
      transparent: true,
    }),
  );
  guide.renderOrder = 100;
  // Keep the overlay out of model exports.
  const parent = root.parent ?? root;
  if (parent !== root) {
    root.updateMatrix();
    guide.applyMatrix4(root.matrix);
  }
  parent.add(guide);
  return () => {
    parent.remove(guide);
    guide.geometry.dispose();
    guide.material.dispose();
  };
}
export function parseSettings(
  value: unknown,
  views: string[],
  targets: string[],
): Settings {
  const s = value as Settings;
  if (
    !s ||
    !views.includes(s.camera) ||
    !targets.includes(s.target) ||
    ![160, 320, 640, 960].includes(s.width) ||
    !Number.isInteger(s.seed) ||
    s.seed < 0 ||
    s.seed > 2147483647 ||
    !s.adjust ||
    typeof s.adjust !== "object" ||
    Array.isArray(s.adjust)
  )
    throw Error("Choose a camera recipe for this scene.");
  for (const [key, d] of Object.entries(s.adjust)) {
    if (
      !views.includes(key) ||
      !d ||
      !Object.keys(neutral).every((k) =>
        Number.isFinite(d[k as keyof Adjustment]),
      ) ||
      Math.max(Math.abs(d.x), Math.abs(d.y), Math.abs(d.z)) > 5 ||
      Math.abs(d.yaw) > 180 ||
      Math.abs(d.pitch) > 90 ||
      (d.fov !== 0 && (d.fov < 15 || d.fov > 130))
    )
      throw Error("Invalid camera adjustment.");
  }
  return s;
}
