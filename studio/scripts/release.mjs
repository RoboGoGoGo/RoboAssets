export const operatePacks = [
  "throwing100",
  "turnbins100",
  "winders100",
  "rotors100",
  "winches100",
  "tumblers100",
  "polishers100",
  "flywheels100",
  "paddles100",
  "pinwheels100",
  "stamps100",
  "presses100",
  "punches100",
  "crimps100",
  "tampers100",
  "fences100",
  "sliders100",
  "bookstops100",
  "gauges100",
  "cutters100",
];
export const craftPacks = [
  "sewing100",
  "musicians100",
  "florists100",
  "baristas100",
  "citrus100",
  "mills100",
  "cutlery100",
  "spices100",
  "tasklamps100",
  "amps100",
  "stereos100",
  "solder100",
  "pillar100",
  "barrows100",
  "jacks100",
  "easels100",
  "lanterns100",
  "rockets100",
  "kennels100",
  "swings100",
];
export const habitatPacks = [
  "hall100",
  "media100",
  "potting100",
  "laundry100",
  "bakers100",
  "cookers100",
  "scales100",
  "toasters100",
  "players100",
  "terminals100",
  "synths100",
  "projectors100",
  "vices100",
  "grinders100",
  "reels100",
  "feeders100",
  "grills100",
  "drums100",
  "boats100",
  "planes100",
];
export const livingPacks = [
  "desks100",
  "washstands100",
  "benches100",
  "counters100",
  "kettles100",
  "blenders100",
  "pans100",
  "drippers100",
  "fans100",
  "radios100",
  "meters100",
  "optics100",
  "drills100",
  "watering100",
  "carts100",
  "cats100",
  "stools100",
  "tables100",
  "trains100",
  "trucks100",
];
export const originalPacks = [
  "consoles100",
  "towers100",
  "pottery100",
  "lights100",
  "hifi100",
  "mixers100",
  "coffee100",
  "seating100",
  "instruments100",
  "workshop100",
];
export const capturePacks = Array.from(
  { length: 20 },
  (_, i) => "objects" + String(i + 1).padStart(2, "0"),
);
export const dailyPacks = [
  "appliances160",
  "electronics160",
  "groceries200",
  "tools160",
  "bath160",
  "household160",
];
export const ikeaPacks = Array.from(
  { length: 12 },
  (_, i) => "ikea" + String(i + 1).padStart(2, "0"),
);
import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync } from "node:fs";
import { unzipSync } from "fflate";
import { deflateSync, gunzipSync, inflateSync } from "node:zlib";
import { unpack } from "../../browser/unpack.mjs";

export const types = { Models: "model", Rooms: "environment", Sets: "set" };

// Each tool change has its own mesh, native assembly and joint tree. Only
// standard assemblies belong to the searchable inventory.
export function addWristTools(entries, robots) {
  const index = JSON.parse(Buffer.from(robots["index.json"]));
  const original = new Map(entries.map((entry) => [entry.name, entry]));
  const active = new Set();
  for (const [arm, options] of Object.entries(index.mounts ?? {})) {
    const base = original.get(arm);
    assert(base?.family === "robot_arms", arm);
    for (const [hand, name] of Object.entries(options)) {
      const tool = original.get(hand);
      assert(tool?.family === "robot_hands", hand);
      tool.mount = { hand };
      assert(!active.has(name), name);
      active.add(name);
      if (name === arm) {
        base.mount = { arm, hand };
        continue;
      }
      const file = index.configurations[name];
      assert(!original.has(name) && file?.family === base.family, name);
      entries.push({
        name,
        kind: "Models",
        family: file.family,
        mount: { arm, hand },
        size: file.size_mm,
        materials: file.materials,
        interactions: file.interactions,
        environment: base.environment,
        motion: "articulated",
        behavior: null,
        components: [],
        codes: [],
        joints: [],
        file: deflateSync(robots[file.glb]).toString("base64"),
        native: Buffer.from(robots[file.ggg]).toString("base64"),
      });
    }
    assert(base.mount, arm);
  }
  for (const key of Object.keys(index.configurations ?? {}))
    assert(active.has(key), key);
  return index;
}

export function releaseVersion() {
  const version = /^version\s*=\s*"(\d+\.\d+\.\d+)"/m.exec(
    readFileSync("../pyproject.toml", "utf8"),
  )?.[1];
  assert(version, "Missing RoboAssets release version");
  return version;
}

// Released GLBs store flat PBR factors. Keep authored patterns separate so
// downloads remain byte-identical and layouts need no extra model requests.
function addPatterns(entries) {
  const models = new Map();
  for (const row of entries) {
    if (row.kind !== "Models") continue;
    const native = Buffer.from(row.native, "base64");
    const { asset } = JSON.parse(inflateSync(native.subarray(6)));
    const patterns = asset.parts
      .filter(
        (part) =>
          part.visible &&
          ["oak", "oak_cross", "stone", "brushed"].includes(
            part.finish.pattern,
          ),
      )
      .map((part) => [part.name, part.finish.pattern]);
    if (patterns.length) row.patterns = Object.fromEntries(patterns);
    models.set(row.name, patterns);
  }
  for (const row of entries) {
    if (row.kind === "Models") continue;
    const { instances } = JSON.parse(Buffer.from(row.native, "base64"));
    const patterns = instances.flatMap(({ name, asset }) =>
      models
        .get(asset ?? name)
        .map(([part, pattern]) => [name + "." + part, pattern]),
    );
    if (patterns.length) row.patterns = Object.fromEntries(patterns);
  }
}

function expand(library) {
  const inflate = (value) => inflateSync(Buffer.from(value, "base64"));
  // Studio prepares every model. Inflate each shared view once for the batch.
  const views = library.buffers?.map(inflate);
  return Array.isArray(library)
    ? library
    : library.items.map(({ shared, file, ...row }) => {
        const glb = unpack(file, shared, (index) => views[index], inflate);
        return { ...row, file: deflateSync(glb).toString("base64") };
      });
}

export function supplement(files, version, pack = "retail") {
  const index = JSON.parse(Buffer.from(files["index.json"]));
  assert.equal(index.version, version);
  assert.equal(index.units, "mm");
  return index.models.map((row) => {
    if (pack === "workbench") {
      assert.equal(row.product, null);
      assert.equal(row.motion === "articulated", !!row.joints?.length);
    } else if (pack === "refrigerators") {
      assert.equal(row.family, pack);
      assert(row.joints?.length);
    } else if (
      originalPacks.includes(pack) ||
      livingPacks.includes(pack) ||
      habitatPacks.includes(pack) ||
      craftPacks.includes(pack) ||
      operatePacks.includes(pack)
    ) {
      assert.equal(row.product, null);
      assert.equal(
        Boolean(row.joints?.length),
        [
          "towers100",
          "consoles100",
          ...livingPacks.slice(0, 4),
          ...habitatPacks.slice(0, 4),
          ...craftPacks.slice(0, 4),
          ...operatePacks,
        ].includes(pack),
      );
    } else if (capturePacks.includes(pack) && row.name.startsWith("prop_")) {
      assert.equal(row.product, null);
    } else
      assert(
        row.product?.name?.trim() &&
          new URL(row.product.source).protocol === "https:",
        `Missing product reference for ${row.name}`,
      );
    const stem = row.family + "/" + row.name;
    return {
      ...row,
      kind: "Models",
      supplement: pack === "retail" ? "retail expansion" : pack,
      codes: [],
      joints: row.joints ?? [],
      // Keep bulk geometry off the JS heap. Encode each packet only when writing it.
      file: deflateSync(files[stem + ".glb"]),
      native: Buffer.from(files[stem + ".ggg"]).toString("base64"),
    };
  });
}

export function workbenchPacks(version, files = readdirSync("../docs")) {
  const suffix = "-" + version + ".zip";
  const ids = files
    .filter((name) => name.endsWith(suffix))
    .map((name) => name.slice(0, -suffix.length))
    .filter((id) => /^workbench[0-9]+$/.test(id))
    .sort((a, b) => Number(a.slice(9)) - Number(b.slice(9)));
  ids.forEach((id, i) =>
    assert.equal(
      id,
      "workbench" + String(i + 2).padStart(2, "0"),
      "Nonconsecutive Workbench volume",
    ),
  );
  return ["workbench", ...ids];
}

export function workbenchPack(version) {
  const entries = [],
    previews = {};
  for (const id of workbenchPacks(version)) {
    const files = unzipSync(readFileSync(`../docs/${id}-${version}.zip`));
    const index = JSON.parse(Buffer.from(files["index.json"]));
    assert.equal(index.volume ?? "workbench", id);
    const models = supplement(files, version, "workbench");
    assert(models.length);
    for (const model of models) {
      const key = model.name + ".webp";
      assert(!previews[key], "Duplicate Workbench design " + model.name);
      previews[key] = files["previews/" + key];
      entries.push(model);
    }
  }
  addPatterns(entries);
  return { entries, previews };
}

export function release(version = releaseVersion()) {
  const archive = readFileSync(`../docs/browser-${version}.zip`);
  const files = unzipSync(archive);
  const html = Buffer.from(files["RoboAssets.html"]).toString("utf8");
  const marker = '<script type="application/json" id="data">';
  const start = html.indexOf(marker);
  assert(start !== -1, "Missing embedded catalog");
  const library = JSON.parse(
    html.slice(start + marker.length, html.indexOf("</script>", start)),
  );
  // Offline rooms embed their appliances and cookware. Studio loads each
  // model once in its original catalog pack.
  const entries = expand(library).filter((row) => !row.roomDependency);
  const robotArchive = readFileSync(`../docs/robots-${version}.zip`);
  const robots = unzipSync(robotArchive);
  const robotIndex = addWristTools(entries, robots);
  assert.equal(robotIndex.version, version);
  const products = unzipSync(readFileSync(`../docs/retail-${version}.zip`));
  const extra = supplement(products, version);
  const retailPreviews = Object.fromEntries(
    extra.map(({ name }) => [
      name + ".webp",
      products["previews/" + name + ".webp"],
    ]),
  );
  // The two knives ship in both packs. Keep their original catalog positions.
  const batch = unzipSync(readFileSync(`../docs/studio200-${version}.zip`));
  const studio = supplement(batch, version);
  const previous = new Map(extra.map((entry) => [entry.name, entry]));
  assert.equal(studio.length, 200);
  for (const entry of studio) {
    const original = previous.get(entry.name);
    if (original) {
      assert(entry.file.equals(original.file), entry.name);
      assert.equal(entry.native, original.native, entry.name);
    } else {
      extra.push({ ...entry, supplement: "studio200" });
      retailPreviews[entry.name + ".webp"] =
        batch["previews/" + entry.name + ".webp"];
    }
  }
  const cold = unzipSync(readFileSync(`../docs/refrigerators-${version}.zip`));
  for (const entry of supplement(cold, version, "refrigerators")) {
    extra.push(entry);
    retailPreviews[entry.name + ".webp"] =
      cold["previews/" + entry.name + ".webp"];
  }
  const names = new Set([...entries, ...extra].map((row) => row.name));
  for (const pack of [
    "home200",
    "spaces200",
    "objects200",
    "motion200",
    "access200",
    ...ikeaPacks,
    ...dailyPacks,
    ...capturePacks,
    ...originalPacks,
    ...livingPacks,
    ...habitatPacks,
    ...craftPacks,
    ...operatePacks,
  ]) {
    const files = unzipSync(readFileSync(`../docs/${pack}-${version}.zip`));
    const additions = supplement(files, version, pack);
    assert.equal(
      additions.length,
      originalPacks.includes(pack) ||
        livingPacks.includes(pack) ||
        habitatPacks.includes(pack) ||
        craftPacks.includes(pack) ||
        operatePacks.includes(pack)
        ? 100
        : capturePacks.includes(pack)
          ? 50
          : pack === "ikea12"
            ? 190
            : dailyPacks.includes(pack) && pack !== "groceries200"
              ? 160
              : 200,
    );
    for (const entry of additions) {
      assert(!names.has(entry.name), entry.name);
      names.add(entry.name);
      extra.push(entry);
      retailPreviews[entry.name + ".webp"] =
        files["previews/" + entry.name + ".webp"];
    }
  }
  const workbench = workbenchPack(version);
  extra.push(...workbench.entries);
  Object.assign(retailPreviews, workbench.previews);
  entries.push(...extra);
  // Apply updates after joining the catalog. A retail item can now receive
  // the same mesh, contact and preview fixes as a base model. Leave each
  // versioned source archive and its original downloads intact.
  const meshes = readFileSync(`../docs/studio-meshes-${version}.json.gz`);
  const revised = expand(JSON.parse(gunzipSync(meshes)));
  const byName = new Map(entries.map((row) => [row.name, row]));
  for (const { name, file, native, size, product, joints } of revised) {
    assert(byName.has(name), name);
    const row = byName.get(name);
    row.file = file;
    if (native) Object.assign(row, { native, size, product, joints });
    delete retailPreviews[name + ".webp"];
  }
  addPatterns(entries);
  const hash = createHash("sha256").update(archive);
  if (robotIndex.mounts) hash.update(robotArchive);
  return {
    version,
    entries,
    robots,
    robotIndex,
    retailPreviews,
    revised: new Set(revised.map((row) => row.name)),
    meshDigest: createHash("sha256").update(meshes).digest("hex"),
    digest: hash.digest("hex"),
  };
}

// WebP files produced by Chromium have a VP8, VP8L or extended header.
// Only full-size studio renders may enter the visible catalog.
export function checkPreview(bytes, kind, name) {
  const data = Buffer.from(bytes ?? []);
  assert(
    data.length >= 30 &&
      data.toString("ascii", 0, 4) === "RIFF" &&
      data.readUInt32LE(4) + 8 === data.length &&
      data.toString("ascii", 8, 12) === "WEBP",
    `Missing or corrupt preview for ${name}`,
  );
  const format = data.toString("ascii", 12, 16);
  let size;
  if (format === "VP8X")
    size = [data.readUIntLE(24, 3) + 1, data.readUIntLE(27, 3) + 1];
  if (format === "VP8 ")
    size = [data.readUInt16LE(26) & 0x3fff, data.readUInt16LE(28) & 0x3fff];
  if (format === "VP8L") {
    const packed = data.readUInt32LE(21);
    size = [(packed & 0x3fff) + 1, ((packed >>> 14) & 0x3fff) + 1];
  }
  assert.deepEqual(
    size,
    kind === "model" ? [480, 360] : [864, 576],
    `Unexpected preview resolution for ${name}`,
  );
}
