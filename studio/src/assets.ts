import { gunzipSync, unzlibSync } from "fflate";
import type { Catalog, Item, Manifest, Vec3 } from "./catalog";

export type Joint = {
  name: string;
  axis: Vec3;
  pivot: Vec3 | null;
  travel: number;
  members: string[];
};
export type Part = {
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
  name: string;
  asset?: string;
  center: Vec3;
  yaw: number;
  actions: string[];
};
type NativeModel = {
  name: string;
  parts: Part[];
  sites?: Site[];
  joints: { name: string; handle: Vec3 }[];
  markings?: { part: string; name: string }[];
};
export interface Asset {
  name: string;
  glb: Uint8Array;
  native: Uint8Array;
  joints: Joint[];
  model?: NativeModel;
  instances: Instance[];
}
export interface Packet {
  name: string;
  file: string;
  native: string;
  joints?: Joint[];
}
const decode = (data: string) =>
  Uint8Array.from(atob(data), (c) => c.charCodeAt(0));
const parse = (data: Uint8Array) => JSON.parse(new TextDecoder().decode(data));
export function decodeAsset(packet: Packet, item: Item): Asset {
  if (packet.name !== item.name) throw Error("Mismatched asset");
  const glb = unzlibSync(decode(packet.file));
  const native = decode(packet.native);
  const model: NativeModel | undefined =
    item.kind === "model"
      ? parse(unzlibSync(native.subarray(6))).asset
      : undefined;
  const instances: Instance[] =
    item.kind === "model" ? [] : parse(native).instances;
  if (
    (item.kind === "model" && model?.name !== item.name) ||
    !Array.isArray(instances)
  )
    throw Error("Invalid native asset");
  return {
    name: item.name,
    glb,
    native,
    joints: packet.joints ?? [],
    model,
    instances,
  };
}
export async function request(path: string, signal?: AbortSignal) {
  const response = await fetch(path, { signal });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response;
}
export async function loadManifest(signal: AbortSignal): Promise<Manifest> {
  const data = new Uint8Array(
    await (await request("/catalog/index.gz", signal)).arrayBuffer(),
  );
  // Some static hosts add Content-Encoding: gzip for a .gz resource.
  return parse(data[0] === 0x1f ? gunzipSync(data) : data);
}
export async function loadAsset(
  catalog: Catalog,
  item: Item,
  signal?: AbortSignal,
) {
  const response = await request(catalog.base + item.name + ".json", signal);
  return decodeAsset(await response.json(), item);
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
export function pythonCode(item: Item) {
  const call =
    item.kind === "model"
      ? "model = ra.load"
      : item.kind === "set"
        ? "objects = ra.place_set"
        : "objects = ra.place_environment";
  return `import roboassets as ra\n\n${call}("${item.name}")`;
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
