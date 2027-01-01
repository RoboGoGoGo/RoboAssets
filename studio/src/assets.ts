import { omitted, roomGeometry } from "./roomSetup.ts";
import { modelInfo } from "./modelInfo.ts";
import stamps from "../data/flatware.json" with { type: "json" };
import type { Stamp } from "./geometry.ts";
import { gunzipSync, unzlibSync } from "fflate";
import { objectType } from "./objectTypes.ts";
import { produceUrl, specimenModel, type Specimen } from "./produce.ts";
import { widthCode } from "../../browser/designs.ts";
import type { Pattern } from "./finishes";
import {
  isRoadVehicle,
  type Catalog,
  type Item,
  type Manifest,
  type Model,
  type Vec3,
} from "./catalog.ts";

export const flatware: Record<string, Stamp> = stamps;

export type Joint = {
  name: string;
  parent?: string;
  lower?: number;
  axis: Vec3;
  pivot: Vec3 | null;
  travel: number;
  members: string[];
};
export type Sample = {
  profile?: [number, number][];
  name: string;
  center: Vec3;
  size: number[];
  rgb: Vec3;
};
export type Rig = {
  samples?: Record<string, Sample>;
  name: string;
  base_mass: number;
  controller?: {
    kind: "delta";
    limits: [number, number][];
    targets: Record<string, Vec3>;
    azimuths: number[];
    upper: number;
    lower: number;
    drop: number;
    offset: number;
    theta: number;
    phi: number;
  };
  joints: {
    name: string;
    parent: string;
    kind: "revolute" | "prismatic";
    origin: Vec3;
    axis: Vec3;
    lower: number;
    upper: number;
    mass: number;
    members: string[];
  }[];
  poses: Record<string, Record<string, number>>;
};
export type Control = Pick<Joint, "name" | "pivot" | "lower" | "travel">;
export function fractionAt(joint: Control, value = 0) {
  return (value - (joint.lower ?? 0)) / joint.travel;
}
export type Part = {
  finish?: { pattern?: Pattern; rgb?: number[] };
  round_axis?: string;
  name: string;
  center: Vec3;
  link: string;
  size: number[];
  mass: number;
  friction: number;
  material?: { name: string };
  collision: boolean;
  visible: boolean;
};
export type Site = {
  name: string;
  part: string;
  offset: Vec3;
  actions: string[];
};
export type Instance = {
  object?: string;
  options?: Record<string, string | number>;
  name: string;
  asset?: string;
  center: Vec3;
  yaw: number;
  actions: string[];
};
export type FixtureJoint = Pick<Joint, "name" | "axis" | "travel" | "pivot"> & {
  handle: Vec3;
  damping: number;
  resistance: number;
  spring?: { stiffness: number; rest: number; damping: number } | null;
};
export type Radial = {
  foot: number;
  sides: number;
  sections: Vec3[];
};
type NativeModel = {
  name: string;
  specimen?: string;
  compound?: boolean;
  radial?: Radial;
  parts: Part[];
  sites?: Site[];
  joints: FixtureJoint[];
  markings?: { part: string; name: string; text?: string }[];
};
export type RoomView = {
  title: string;
  moves: { nodes: string[]; matrix: number[] }[];
};
export interface Asset {
  variants?: Packet["variants"];
  patterns?: Record<string, Pattern>;
  roomViews?: RoomView[];
  name: string;
  placed?: Uint8Array;
  rig?: Rig;
  urdf?: Uint8Array;
  glb: Uint8Array;
  native: Uint8Array;
  joints: Joint[];
  model?: NativeModel;
  instances: Instance[];
}
export interface Packet {
  variants?: Record<string, { native: string; file: string }>;
  patterns?: Record<string, Pattern>;
  roomViews?: RoomView[];
  name: string;
  placed?: string;
  rig?: Rig;
  urdf?: string;
  file: string;
  native: string;
  joints?: Joint[];
}
const decode = (data: string) =>
  Uint8Array.from(atob(data), (c) => c.charCodeAt(0));
const parse = (data: Uint8Array) => JSON.parse(new TextDecoder().decode(data));
export function decodeAsset(packet: Packet, item: Item): Asset {
  if (packet.name !== item.name) throw Error("Mismatched asset");
  let glb: Uint8Array = unzlibSync(decode(packet.file));
  let native = decode(packet.native);
  const model: NativeModel | undefined =
    item.kind === "model"
      ? parse(unzlibSync(native.subarray(6))).asset
      : undefined;
  const layout = item.kind === "model" ? undefined : parse(native);
  let instances: Instance[] = layout?.instances ?? [];
  let roomViews = packet.roomViews;
  let patterns = packet.patterns;
  if (item.kind === "environment") {
    const skip = omitted(item);
    if (skip.size) {
      instances = instances.filter((i) => !skip.has(i.name));
      native = new TextEncoder().encode(
        JSON.stringify({ ...layout, instances }, null, 2),
      );
      glb = roomGeometry(glb, skip);
      if (patterns)
        patterns = Object.fromEntries(
          Object.entries(patterns).filter(
            ([key]) => !skip.has(key.split(".")[0]),
          ),
        );
      roomViews = roomViews?.filter((view) =>
        view.moves.every((move) =>
          move.nodes.every((n) => !skip.has(n.split(".")[0])),
        ),
      );
    }
  }
  if (
    (item.kind === "model" && model?.name !== item.name) ||
    !Array.isArray(instances)
  )
    throw Error("Invalid native asset");
  let joints = packet.joints ?? [];
  if (item.kind === "model" && item.supplement === "imported" && model) {
    joints = model.joints.map(({ name, axis, travel, pivot }) => ({
      name,
      axis,
      travel,
      pivot,
      members: model.parts
        .filter((part) => part.link === name)
        .map((part) => part.name),
    }));
  }
  if (packet.rig && model) {
    const owners = new Map<string, string>();
    joints = packet.rig.joints.map((j) => {
      for (const name of j.members) owners.set(name, j.name);
      return {
        name: j.name,
        parent: j.parent,
        axis: j.axis,
        lower: j.lower,
        travel: j.upper - j.lower,
        members: j.members,
        pivot: j.kind === "revolute" ? j.origin : null,
      };
    });
    for (const part of model.parts)
      part.link = owners.get(part.name) ?? part.link;
  }
  return {
    name: item.name,
    roomViews,
    patterns:
      patterns ??
      (model &&
        Object.fromEntries(
          model.parts
            .filter(
              (p) =>
                p.visible &&
                p.finish?.pattern &&
                ["oak", "oak_cross", "stone", "brushed"].includes(
                  p.finish.pattern,
                ),
            )
            .map((p) => [p.name, p.finish!.pattern!]),
        )),
    glb,
    native,
    joints,
    variants: packet.variants,
    placed: packet.placed ? decode(packet.placed) : undefined,
    rig: packet.rig,
    urdf: packet.urdf ? decode(packet.urdf) : undefined,
    model,
    instances,
  };
}
export async function request(path: string, signal?: AbortSignal) {
  const response = await fetch(path, { signal });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response;
}

export async function loadSpecimen(
  choice: Specimen,
  signal: AbortSignal,
): Promise<Asset> {
  async function bytes(format: "ggg" | "glb") {
    const response = await request(produceUrl(choice.key, format), signal);
    const buffer = await response.arrayBuffer();
    if (globalThis.crypto?.subtle) {
      const digest = new Uint8Array(
        await crypto.subtle.digest("SHA-256", buffer),
      );
      const hex = Array.from(digest, (n) =>
        n.toString(16).padStart(2, "0"),
      ).join("");
      if (hex !== choice.sha256[format]) throw Error("Mismatched produce file");
    }
    return new Uint8Array(buffer);
  }
  const [native, glb] = await Promise.all([bytes("ggg"), bytes("glb")]);
  signal.throwIfAborted();
  const model: NativeModel = parse(unzlibSync(native.subarray(6))).asset;
  if (
    model.name !== specimenModel(choice) ||
    objectType(model.name) !== choice.food ||
    model.specimen !== choice.key ||
    Boolean(model.compound) !== "loft" in choice ||
    model.joints.length
  )
    throw Error("Mismatched produce variety");
  return { name: model.name, glb, native, model, joints: [], instances: [] };
}
export async function loadManifest(signal: AbortSignal): Promise<Manifest> {
  const data = new Uint8Array(
    await (await request("/catalog/index.gz", signal)).arrayBuffer(),
  );
  // Some static hosts add Content-Encoding: gzip for a .gz resource.
  const manifest: Manifest = parse(data[0] === 0x1f ? gunzipSync(data) : data);
  if (
    process.env.NODE_ENV === "development" &&
    ["localhost", "127.0.0.1"].includes(globalThis.location?.hostname)
  ) {
    const installed: Model[] = await (
      await request("/api/imports/index.json", signal)
    ).json();
    const names = new Set(manifest.items.map((item) => item.name));
    for (const item of installed) {
      if (names.has(item.name)) throw Error("Duplicate installed model ID");
      names.add(item.name);
      manifest.items.push(item);
    }
  }
  return manifest;
}
export function assetBase(catalog: Catalog, item: Item) {
  if (item.kind === "model" && item.local) return "/api/imports/";
  return item.kind === "model" && item.equipment
    ? "/prototypes/"
    : catalog.base;
}
export async function loadAsset(
  catalog: Catalog,
  item: Item,
  signal?: AbortSignal,
) {
  const response = await request(
    assetBase(catalog, item) + item.name + ".json",
    signal,
  );
  return decodeAsset(await response.json(), item);
}
// A grasp moves one root instance. Keyed equipment (e.g. the piano)
// may instead have only local member motion. Avoid choosing among loads.
export function roomTarget(item: Item, asset: Asset) {
  if (item.kind !== "environment" || !asset.roomViews) return;
  const nodes = new Set(
    asset.roomViews.flatMap((p) => p.moves.flatMap((m) => m.nodes)),
  );
  const roots = new Set(Array.from(nodes, (k) => k.split(".")[0]));
  const changing = asset.instances.filter(
    (i) => roots.has(i.name) && !item.robots?.includes(i.asset ?? i.name),
  );
  const loads = changing.filter((i) => nodes.has(i.name));
  const targets = loads.length ? loads : changing;
  if (targets.length === 1) return targets[0];
}

export function download(data: Uint8Array, filename: string) {
  const blob = new Blob([new Uint8Array(data)], {
    type: filename.endsWith(".glb")
      ? "model/gltf-binary"
      : filename.endsWith(".json")
        ? "application/json"
        : "application/octet-stream",
  });
  const anchor = document.createElement("a");
  anchor.href = URL.createObjectURL(blob);
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(anchor.href), 30000);
}
export function pythonCode(
  item: Item,
  rig?: Rig,
  width = item.size[0],
  instance?: string,
) {
  if (item.kind === "environment" && instance) {
    return `import roboassets as ra

objects = ra.place_environment(
    "${item.name}",${item.robot ? ` robot="${item.robot}",` : ""}
    widths_mm={"${instance}": ${width}},
)`;
  }
  if (item.kind === "model" && item.supplement === "props")
    return `from roboassets import props

model = props.load("${item.name}")
obj = props.visual("${item.name}")  # GLB bytes from the local pack`;
  if (item.kind === "model" && item.supplement === "construction")
    return `from roboassets import construction_parts

model = construction_parts.load("${item.name}")
obj = construction_parts.visual("${item.name}")  # GLB bytes from the local pack`;
  if (isRoadVehicle(item))
    return `import roboassets as ra

model = ra.load("${item.name}")
vehicle = ra.Vehicle(ra.Place("road", model))
pose = vehicle.drive(4.0, steering=0.35)
print(pose.center, pose.yaw)`;
  if (item.kind === "model" && item.line) return widthCode(item, width);
  if (item.kind === "model" && Object.hasOwn(flatware, item.name))
    return `import roboassets as ra

model = ra.load("${item.name}", fidelity="L1")
trial = ra.ParallelGrip().bind(model)
frames = trial.cycle()
print(trial.span, frames[280].height)`;
  if (item.kind === "model" && modelInfo[item.name]?.nominal_ml)
    return `import roboassets as ra

model = ra.load("${item.name}", fidelity="L1")
print(ra.model_info(model.name)["interior_ml"])`;
  if (
    item.kind === "model" &&
    (item.family === "turned_parts" || item.family === "spools")
  ) {
    return `import roboassets as ra\n\nmodel = ra.load("${item.name}", fidelity="L1")`;
  }
  if (rig && item.kind === "model" && item.family === "robot_hands") {
    const pose = "pinch" in rig.poses ? "pinch" : Object.keys(rig.poses)[0];
    return `import numpy as np
from roboassets.robots import load_robot

hand = load_robot("${item.name}")
wrist = np.eye(4)  # tool extends along +Z
base = wrist @ np.linalg.inv(hand.site_frames()["mount"])
q = hand.poses["${pose}"]
for name, frame in hand.site_frames(q).items():
    print(name, (base @ frame)[:3, 3])`;
  }
  if (rig && item.kind === "model" && item.mount?.arm) {
    const { arm, hand } = item.mount;
    const key = Object.keys(rig.samples ?? {})[0] ?? Object.keys(rig.poses)[0];
    return `from roboassets.robots import load_robot

robot = load_robot("${arm}", hand="${hand}")
q = robot.poses["${key}"]
print(robot.interaction_points(q))`;
  }
  if (rig)
    return `from roboassets.robots import load_robot\n\nrobot = load_robot("${item.name}")\nprint(robot.poses)\nposes = robot.part_poses()`;
  const call =
    item.kind === "model"
      ? "model = ra.load"
      : item.kind === "set"
        ? "objects = ra.place_set"
        : "objects = ra.place_environment";
  return `import roboassets as ra\n\n${call}("${item.name}"${item.kind === "environment" && item.robot ? `, robot="${item.robot}"` : ""})`;
}
export function scenarioCode(item: Item) {
  return `from roboscenario.asset_room import from_environment\n\nroom = from_environment(\n    "${item.name}",\n    archive="${item.name}.zip",\n    payload_kg=0.5,\n)\nfor task in room.tasks:\n    print(task.component, task.description)`;
}
export function sitePosition(part: Part, offset: Vec3): Vec3 {
  const [a, b, c] = part.size;
  const half =
    part.size.length === 3 ? [a / 2, b / 2, c / 2] : [a, a, b ? b / 2 : a];
  return part.center.map((v, i) => v + half[i] * offset[i]) as Vec3;
}
export function interactionPoints(model: NativeModel) {
  const parts = new Map(model.parts.map((p) => [p.name, p]));
  const sites = (model.sites ?? []).map((s) => {
    const part = parts.get(s.part)!;
    return {
      name: s.name,
      position: sitePosition(part, s.offset),
      actions: s.actions,
      link: part.link,
      part: s.part,
    };
  });
  return [
    ...sites,
    ...model.joints.map((j) => ({
      name: j.name + " handle",
      position: j.handle,
      link: j.name,
      actions: ["actuate"],
      part: "",
    })),
  ];
}

// The vertical drop test uses the primitive proxy, including for L1 assets
// whose contact view can show a more detailed native hull.
export function dropProxy(item: Item, asset: Asset) {
  if (
    item.kind !== "model" ||
    item.motion !== "free" ||
    asset.rig ||
    asset.joints.length
  )
    return;
  const parts = asset.model?.parts.filter((part) => part.collision);
  if (parts?.length === 1 && parts[0].link === "body" && parts[0].mass > 0)
    return parts[0];
}
