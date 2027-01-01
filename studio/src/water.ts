import { strFromU8, unzipSync } from "fflate";
import index from "../data/water.json" with { type: "json" };

export const waterDemo = (name: string) =>
  Object.hasOwn(index, name) ? index[name as keyof typeof index] : undefined;

type Capture = {
  model: string;
  mesh: string;
  held: "glass" | "ladle" | "whisk";
  changedSides?: number[];
  fluid?: "batter";
  bodies: string[];
  profiles: [number, number][][];
  columns: string[];
  levels: number[];
  volume: number[][];
  poses: number[][][];
  cavity?: {
    body: number;
    center: number[];
    normal: number[];
    rays: number[];
    reach: number;
  };
  step: number;
  quantum: number;
  particles: number;
};

async function digest(bytes: Uint8Array) {
  const hash = await crypto.subtle.digest(
    "SHA-256",
    new Uint8Array(bytes).buffer,
  );
  return Array.from(new Uint8Array(hash), (x) =>
    x.toString(16).padStart(2, "0"),
  ).join("");
}

export async function decodeWater(
  name: string,
  mesh: Uint8Array,
  raw: Uint8Array,
) {
  const demo = waterDemo(name);
  if (!demo || (await digest(raw)) !== demo.sha256)
    throw Error("Liquid replay does not match this catalog.");
  const files = unzipSync(raw);
  const data: Capture = JSON.parse(strFromU8(files["scene.json"]));
  if (data.model !== name || (await digest(mesh)) !== data.mesh)
    throw Error(
      "The selected model has changed since this replay was recorded.",
    );
  const frames = data.poses.length;
  const count = data.particles * 3;
  const delta = files["deltas.bin"];
  if (
    delta.byteLength !== frames * count * 2 ||
    data.volume.length !== frames ||
    (demo.action === "Mix") !== (data.fluid === "batter") ||
    (data.held === "whisk" && data.changedSides?.length !== frames) ||
    data.levels.length !== frames
  )
    throw Error("Incomplete liquid recording.");
  const absolute = new Int16Array(
    delta.buffer,
    delta.byteOffset,
    frames * count,
  );
  for (let i = count; i < absolute.length; i++)
    absolute[i] += absolute[i - count];
  return {
    ...data,
    frames,
    models: data.bodies.map((key) =>
      key === data.held ? mesh : files[key + ".glb"],
    ),
    // Store in native Z-up coordinates until the entire scene is transformed.
    points(frame: number) {
      return absolute.subarray(frame * count, (frame + 1) * count);
    },
  };
}

export type WaterReplay = Awaited<ReturnType<typeof decodeWater>>;

export async function loadWater(
  name: string,
  mesh: Uint8Array,
  signal: AbortSignal,
) {
  const demo = waterDemo(name);
  if (!demo) throw Error("No liquid replay for this model.");
  const req = await fetch(
    "/water/" + name + ".zip?v=" + demo.sha256.slice(0, 12),
    { signal },
  );
  if (!req.ok) throw Error("Water replay download failed.");
  return decodeWater(name, mesh, new Uint8Array(await req.arrayBuffer()));
}
