// Run after prepare:catalog. Report one row per active packet, including widths.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { gunzipSync, inflateSync } from "node:zlib";
import assert from "node:assert/strict";
import { category } from "../src/catalog.ts";
import {
  advance,
  bindDevice,
  initial,
  pose,
  press,
  readout,
} from "../../browser/devices.ts";

export function inspect(item, packet) {
  const bytes = inflateSync(Buffer.from(packet.file, "base64"));
  assert.equal(bytes.readUInt32LE(0), 0x46546c67);
  assert.equal(bytes.readUInt32LE(8), bytes.length);
  const scene = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
  const parts = new Set(scene.nodes.map((n) => n.name));
  const primitives = scene.meshes.flatMap((m) => m.primitives);
  const triangles = primitives.reduce(
    (n, p) => n + scene.accessors[p.indices ?? p.attributes.POSITION].count / 3,
    0,
  );
  assert(triangles > 0 && Number.isInteger(triangles));
  const hardware = JSON.parse(
    inflateSync(Buffer.from(packet.native, "base64").subarray(6)),
  ).asset;
  assert.equal(hardware.name, item.name);
  const device = bindDevice(item, hardware);
  const patterned = new Set(
    scene.nodes
      .filter((n) => Object.hasOwn(packet.patterns ?? {}, n.name))
      .map((n) => n.mesh),
  );
  const satin = scene.meshes.some(
    (mesh, index) =>
      !patterned.has(index) &&
      mesh.primitives.some((p) => {
        const material = scene.materials?.[p.material];
        const finish = material?.pbrMetallicRoughness;
        return (
          p.attributes.TEXCOORD_0 === undefined &&
          finish?.roughnessFactor >= 0.24 &&
          finish.roughnessFactor <= 0.7 &&
          !finish.baseColorTexture &&
          !finish.metallicRoughnessTexture &&
          !material.normalTexture &&
          material.alphaMode !== "BLEND"
        );
      }),
  );
  if (device) {
    for (const id of [
      ...Object.keys(device.bindings),
      device.display,
      device.emitter,
      ...(device.emitters ?? []),
      device.rotor?.hub,
      ...(device.rotor?.blades ?? []),
    ].filter(Boolean))
      assert(parts.has(id), id);
    if (device.rotor) assert(device.rotor.blades.length >= 3);
    assert(
      device.actions.length > 0 &&
        device.actions.every((k) => typeof k === "string" && k.length),
    );
    if (device.guard) assert(device.guarded.length, "unbound guard");
    let sequence = initial();
    for (const action of device.actions) {
      const q = { valve: 1 };
      const s = advance(device, press(device, initial(), action, q), 0.25, q);
      sequence = advance(device, press(device, sequence, action, q), 0.25, q);
      for (const current of [s, sequence]) {
        assert(!/NaN|Infinity/.test(readout(device, current, q)), action);
        assert(
          Object.values(current).every(
            (v) => typeof v !== "number" || Number.isFinite(v),
          ),
          action,
        );
      }
      assert(
        Object.values(pose(device, s, q)).every((v) => v >= 0 && v <= 1),
        action,
      );
    }
  }
  return {
    category: category(item),
    collection: item.quality.collection,
    triangles,
    satin: Number(satin),
    device,
    materials: scene.materials?.length ?? 0,
    colorMaps:
      scene.materials?.filter((m) => m.pbrMetallicRoughness?.baseColorTexture)
        .length ?? 0,
    normalMaps: scene.materials?.filter((m) => m.normalTexture).length ?? 0,
    rig: packet.rig?.joints.length ?? 0,
    operation: device?.kind ?? "",
    actions: device?.actions.length ?? 0,
    boundParts: Object.keys(device?.bindings ?? {}).length,
  };
}
const electronics = process.argv.includes("--electronics");
const manifest = JSON.parse(
  gunzipSync(readFileSync("public/catalog/index.gz")),
);
for (const item of manifest.items.filter((i) =>
  electronics
    ? i.kind === "model" && category(i) === "electronics"
    : i.quality?.status === "active",
)) {
  try {
    const packet = JSON.parse(
      readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".json",
      ),
    );
    const result = inspect(item, packet);
    if (electronics) {
      const preview = readFileSync(
        "public/catalog/" + manifest.version + "/" + item.name + ".webp",
      );
      assert.equal(preview.toString("ascii", 8, 12), "WEBP");
      const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");
      result.status = item.quality.status;
      result.preview = hash(preview);
      result.glb = hash(inflateSync(Buffer.from(packet.file, "base64")));
      result.nativeFile = hash(Buffer.from(packet.native, "base64"));
      result.product = item.product?.name ?? "";
      result.source = item.product?.source ?? item.quality.origin?.source ?? "";
    }
    console.log(JSON.stringify({ id: item.name, ...result }));
  } catch (err) {
    console.error(item.name, err.message);
    process.exitCode = 1;
  }
}
