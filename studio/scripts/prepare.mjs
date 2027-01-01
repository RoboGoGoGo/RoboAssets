import { addSupplements } from "./construction.mjs";
import { applyStatus } from "./status.mjs";
import {
  workbenchPacks,
  originalPacks,
  livingPacks,
  habitatPacks,
  craftPacks,
  operatePacks,
  capturePacks,
  dailyPacks,
  ikeaPacks,
} from "./release.mjs";
// Materialize the released browser archive, keeping the build independent of
// sibling Python packages, GPU drivers, remote APIs and the maintainer's build/.
import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  renameSync,
  writeFileSync,
} from "node:fs";
import { deflateSync, gunzipSync, gzipSync, inflateSync } from "node:zlib";
import {
  catalogState,
  isPrepared,
  statusRefresh,
  workbenchRefresh,
} from "./catalog-cache.mjs";
import { unzipSync } from "fflate";
import {
  release,
  releaseVersion,
  types,
  checkPreview,
  workbenchPack,
} from "./release.mjs";

// A second dev server or a local check must not invalidate all
// cached files while another browser is using the same checkout.
function writeChanged(path, bytes) {
  const content = Buffer.from(bytes);
  if (existsSync(path) && readFileSync(path).equals(content)) return;
  writeFileSync(path, content);
}
const read = (path) => readFileSync(path, "utf8");
const version = releaseVersion();
const root = "public/catalog";
const folder = `${root}/${version}`;
const stamp = "generated/catalog-state.json";
const state = catalogState(version);
if (process.argv.includes("--if-needed")) {
  if (isPrepared(stamp, state, folder)) process.exit(0);
  if (statusRefresh(stamp, state, folder)) {
    const path = root + "/index.gz";
    const manifest = JSON.parse(gunzipSync(readFileSync(path)));
    assert.equal(manifest.version, version);
    applyStatus(
      Object.fromEntries(
        manifest.items
          .filter(
            (m) =>
              m.quality &&
              !["construction", "props", "imported"].includes(m.supplement),
          )
          .map((m) => [m.name, m.quality]),
      ),
    );
    const tmp = path + "." + process.pid + ".tmp";
    writeFileSync(tmp, gzipSync(JSON.stringify(manifest), { level: 9 }));
    renameSync(tmp, path);
    writeChanged(
      stamp,
      JSON.stringify({ state, files: JSON.parse(read(stamp)).files }),
    );
    console.log("Updated RoboAssets catalog status. Reused existing models.");
    process.exit(0);
  }
  console.log(
    "Preparing RoboAssets models and previews. Large releases can take several minutes.",
  );
}
function fullRelease() {
  const thumbnails = `../docs/studio-previews-${version}.zip`;
  if (!existsSync(thumbnails)) {
    console.error(
      `Missing docs/studio-previews-${version}.zip. Restore it from the matching release or run npm run previews in studio/ to render the catalog locally.`,
    );
    process.exit(1);
  }
  const {
    entries,
    robots,
    robotIndex,
    digest,
    retailPreviews,
    revised,
    meshDigest,
  } = release(version);
  const previews = unzipSync(readFileSync(thumbnails));
  assert.equal(
    Buffer.from(previews["source.sha256"]).toString().trim(),
    digest,
    "Rebuild previews for this browser release with npm run previews",
  );
  if (Buffer.from(previews["meshes.sha256"] ?? []).toString() !== meshDigest) {
    const details = unzipSync(
      readFileSync(`../docs/studio-details-${version}.zip`),
    );
    for (const name of revised)
      previews[name + ".webp"] = details[name + ".webp"];
    previews["meshes.sha256"] = details["meshes.sha256"];
  }
  assert.equal(
    Buffer.from(previews["meshes.sha256"]).toString(),
    meshDigest,
    "Refresh the revised Studio previews with npm run previews -- --meshes",
  );
  Object.assign(previews, retailPreviews);

  // Replace the legacy five-box tools in place, preserving their size lines.
  const tools = unzipSync(readFileSync("public/reviews/striking-studies.zip"));
  const pack = JSON.parse(Buffer.from(tools["index.json"]));
  assert.equal(pack.version, version);
  const originals = new Map(
    entries.filter((e) => e.family === "mallets").map((e) => [e.name, e]),
  );
  for (const {
    name,
    size,
    environment,
    interactions,
    materials,
  } of pack.models) {
    const entry = originals.get(name);
    assert(entry, name);
    originals.delete(name);
    const stem = "mallets/" + name;
    Object.assign(entry, {
      size,
      environment,
      interactions,
      materials,
      file: deflateSync(tools[stem + ".glb"]),
      native: Buffer.from(tools[stem + ".ggg"]).toString("base64"),
    });
    delete entry.patterns;
    previews[name + ".webp"] = tools["previews/" + name + ".webp"];
  }
  assert.equal(originals.size, 0);

  return { entries, previews, robots, robotIndex };
}
const cached =
  process.argv.includes("--if-needed") && workbenchRefresh(stamp, state, folder)
    ? JSON.parse(gunzipSync(readFileSync(root + "/index.gz")))
    : undefined;
if (cached) assert.equal(cached.version, version);
const { entries, previews, robots, robotIndex } = cached
  ? {
      ...workbenchPack(version),
      robotIndex: { models: {}, mounts: cached.mounts },
      robots: {},
    }
  : fullRelease();
// Check the complete preview pack before replacing any files served by Next.
for (const { name, kind } of entries) {
  checkPreview(previews[`${name}.webp`], types[kind], name);
}
mkdirSync(folder, { recursive: true });
const models = new Set(
  entries.filter((r) => r.kind === "Models").map((r) => r.name),
);
const index = cached
  ? cached.items.filter(
      (i) =>
        !["workbench", "construction", "props", "imported"].includes(
          i.supplement,
        ),
    )
  : [];
const configurations = cached?.configurations ?? [];
const names = new Set([...index, ...configurations].map((i) => i.name));
for (const item of index) if (item.quality) models.add(item.name);
const audit = JSON.parse(
  Buffer.from(
    unzipSync(readFileSync(`../docs/quality-${version}.zip`), {
      filter: ({ name }) => name === "quality.json",
    })["quality.json"],
  ),
);
assert.equal(audit.version, version);
applyStatus(audit.items);
for (const item of index) {
  if (item.quality) item.quality = audit.items[item.name];
}
const products = JSON.parse(read("../src/roboassets/data/product_names.json"));
assert.deepEqual(
  Object.keys(audit.items).sort(),
  [...models].filter((name) => !robotIndex.configurations?.[name]).sort(),
);
assert(Object.keys(products).every((name) => models.has(name)));
const layouts = cached
  ? {}
  : unzipSync(readFileSync("../docs/environments.zip"), {
      filter: ({ name }) =>
        name === "index.json" || name.startsWith("objects/"),
    });
const rooms = cached
  ? []
  : JSON.parse(Buffer.from(layouts["index.json"])).environments;
const sources = ["mobile_dual_arm.NOTICE.txt", "mobile_dual_arm.urdf"];
if (models.has("panda_arm")) sources.push("panda.NOTICE.txt", "panda.json");
for (const name of cached ? [] : sources) {
  assert(robots[`source/${name}`]?.length, `Missing robot source ${name}`);
  writeChanged(`${folder}/${name}`, robots[`source/${name}`]);
}
let checked = 0;
for (const row of entries) {
  if (++checked % 2000 === 0)
    console.log("Checking model files", checked, "of", entries.length);
  const {
    kind,
    name,
    image,
    file,
    native,
    joints,
    roomViews,
    patterns,
    ...fields
  } = row;
  assert(
    /^[a-z0-9_]+$/.test(name) && !names.has(name) && types[kind],
    `Invalid or duplicate entry ${name}`,
  );
  names.add(name);
  const path = `${folder}/${name}`;
  const preview = previews[`${name}.webp`];
  const source = Buffer.from(native, "base64");
  const binary = inflateSync(
    Buffer.isBuffer(file) ? file : Buffer.from(file, "base64"),
  );
  assert.equal(binary.toString("ascii", 0, 4), "glTF", name);
  assert.equal(binary.readUInt32LE(8), binary.length, name);
  const gltf = JSON.parse(
    binary.toString("utf8", 20, 20 + binary.readUInt32LE(12)),
  );
  const nodes = new Set(gltf.nodes.map((node) => node.name));
  const packet = {
    name,
    file: Buffer.isBuffer(file) ? file.toString("base64") : file,
    native,
    joints,
    patterns,
  };
  if (kind === "Models") {
    assert.equal(source.subarray(0, 6).toString("hex"), "474747014901", name);
    // Earlier presets sometimes have live joints but no mechanism tags.
    fields.mechanisms = [
      ...new Set(joints.map((j) => (j.pivot ? "hinge" : "slide"))),
    ];
    if (fields.family === "refrigerators") {
      fields.handle = joints.some((j) => j.name === "door_right")
        ? "Paired handles"
        : joints[0].axis[2] === 1
          ? "Left handle"
          : "Right handle";
    }
    const placed = layouts[`objects/${name}.ggg`];
    if (placed && !Buffer.from(placed).equals(source))
      packet.placed = Buffer.from(placed).toString("base64");
    const robot = robotIndex.models[name] ?? robotIndex.configurations?.[name];
    if (robot) {
      assert.equal(robot.family, fields.family, name);
      assert(Buffer.from(robots[robot.ggg]).equals(source), name);
    }
    if (robot?.joints) {
      const rig = JSON.parse(Buffer.from(robots[robot.rig]));
      assert.equal(rig.schema, "roboassets/robot/1");
      assert.equal(rig.name, name);
      assert.equal(rig.joints.length, robot.joints);
      const parents = new Set(["base"]);
      for (const joint of rig.joints) {
        assert(!parents.has(joint.name) && parents.has(joint.parent), name);
        assert(
          joint.members.every((k) => nodes.has(k)),
          joint.name,
        );
        parents.add(joint.name);
      }
      packet.rig = rig;
      packet.urdf = Buffer.from(robots[robot.urdf]).toString("base64");
      fields.motion = "articulated";
      fields.mechanisms = [
        ...new Set(
          rig.joints.map((j) => (j.kind === "revolute" ? "hinge" : "slide")),
        ),
      ].sort();
    }
    for (const joint of joints) {
      assert(
        joint.members.length && joint.members.every((n) => nodes.has(n)),
        `Missing joint geometry in ${name}`,
      );
    }
  } else {
    const { instances } = JSON.parse(source);
    if (kind === "Rooms") {
      assert(roomViews?.length, name);
      for (const view of roomViews) {
        assert(view.title && view.moves.length, name);
        const seen = new Set();
        for (const move of view.moves) {
          assert(
            move.matrix.length === 16 && move.matrix.every(Number.isFinite),
            name,
          );
          for (const node of move.nodes) {
            assert(nodes.has(node) && !seen.has(node), name + " " + node);
            seen.add(node);
          }
        }
      }
      packet.roomViews = roomViews;
      const units = fields.parts.filter(
        (id) => robotIndex.models[id]?.role === "robot",
      );
      assert.deepEqual(rooms[name].robots, units, name);
      assert.deepEqual(fields.robots, units, name);
      assert.equal(fields.description, rooms[name].description);
      assert.deepEqual(fields.access, rooms[name].access, name);
      assert.deepEqual(JSON.parse(source).access, fields.access, name);
      assert(fields.footprints[fields.access.target], name);
      assert(
        units.length > 0 &&
          (units.length === 1 || name === "delivery_warehouse"),
        name,
      );
      for (const { asset, object } of instances) {
        const stem = "objects/" + (object ?? asset);
        const native = layouts[stem + ".ggg"];
        assert(native, stem);
        if (!object) continue;
        assert(/^[a-z0-9_]+$/.test(object), object);
        packet.variants ??= {};
        packet.variants[object] = {
          native: Buffer.from(native).toString("base64"),
          file: deflateSync(layouts[stem + ".glb"]).toString("base64"),
        };
      }
    }
    assert.deepEqual(
      instances.map((i) => i.asset ?? i.name),
      fields.parts,
      name,
    );
    assert(
      instances.every(
        (i) => models.has(i.asset ?? i.name) && nodes.has(i.name),
      ),
      `Missing instance in ${name}`,
    );
  }
  if (kind === "Models" && !robotIndex.configurations?.[name]) {
    const quality = audit.items[name];
    const product = products[name];
    assert(
      ["products", "parametric", "simulation"].includes(quality.collection),
      name,
    );
    if (quality.collection === "products") assert(product, name);
    if (product) {
      assert(quality.product_variants.includes(name), name);
      for (const id of quality.product_variants)
        assert.deepEqual(
          audit.items[id].product_variants,
          quality.product_variants,
          name,
        );
    } else assert.deepEqual(quality.product_variants, [], name);
    if (fields.product) assert.deepEqual(product, fields.product, name);
    assert.equal(quality.grade, product ? "Q1" : "Q0", name);
    for (const ref of quality.references)
      assert.equal(new URL(ref.source).protocol, "https:", name);
    if (product) {
      assert.deepEqual(
        quality.references,
        [{ scope: "product", ...product }],
        name,
      );
      fields.product = product;
    }
    fields.quality = quality;
  }
  // Keep the exact bytes of both download formats, separate from the search data.
  writeChanged(`${path}.json`, JSON.stringify(packet));
  writeChanged(`${path}.webp`, preview);
  const list = robotIndex.configurations?.[name] ? configurations : index;
  list.push({ kind: types[kind], name, ...fields });
}
function hash(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}
const downloads = [
  "browser",
  "robots",
  "visuals",
  "retail",
  ...ikeaPacks,
  ...dailyPacks,
  ...capturePacks,
  ...originalPacks,
  ...livingPacks,
  ...habitatPacks,
  ...craftPacks,
  ...operatePacks,
  "access200",
  "motion200",
  "objects200",
  "spaces200",
  "home200",
  "studio200",
  ...workbenchPacks(version),
  "refrigerators",
  "quality",
  "sizes",
  "environments",
  "everyday",
  "catalog",
].map((id) => {
  const file = ["environments", "everyday"].includes(id)
    ? `${id}.zip`
    : `${id}-${version}.zip`;
  if (
    cached &&
    !id.startsWith("workbench") &&
    !["catalog", "quality"].includes(id)
  ) {
    const existing = cached.downloads.find(
      (d) => d.file === file && d.id === id,
    );
    assert(existing, file);
    return existing;
  }
  const path = `../docs/${file}`;
  const data = readFileSync(path);
  writeChanged(`${folder}/${file}`, data);
  const download = { id, file, bytes: data.length, sha256: hash(data) };
  if (id.startsWith("workbench")) {
    const info = unzipSync(data, {
      filter: ({ name }) => name === "index.json",
    });
    const models = JSON.parse(Buffer.from(info["index.json"])).models;
    return { ...download, cover: models[0].name, count: models.length };
  }
  return download;
});
for (const name of ["LICENSE", "LICENSE-CONTENT"])
  writeChanged(`${root}/${name}.txt`, readFileSync(`../${name}`));
writeChanged(`${root}/notices.txt`, notices());
addSupplements(index, folder, version, writeChanged);
// A stock item can reference the catalog only if the packet we actually
// publish still reproduces the exact kitchen mesh after all overlays.
const kitchen = unzipSync(readFileSync("public/kitchens.zip"), {
  filter: ({ name }) => name === "index.json",
});
const library = JSON.parse(Buffer.from(kitchen["index.json"]));
for (const { name, catalog, sha256 } of Object.values(library.models)) {
  if (!sha256) continue;
  assert.equal(catalog, version, name);
  assert.match(name, /^[a-z0-9_]+$/);
  const packet = JSON.parse(read(`${folder}/${name}.json`));
  assert.equal(packet.name, name);
  assert.equal(
    hash(inflateSync(Buffer.from(packet.file, "base64"))),
    sha256,
    "Rebuild the kitchen library for " + name,
  );
}
const manifest = gzipSync(
  JSON.stringify({
    version,
    items: index,
    configurations,
    mounts: robotIndex.mounts,
    downloads,
  }),
  { level: 9 },
);
writeChanged(`${root}/index.gz`, manifest);
// Publish the completion marker only after every entry passed validation.
mkdirSync("generated", { recursive: true });
writeChanged(
  stamp,
  JSON.stringify({ state, files: readdirSync(folder).sort() }),
);
console.log(
  `RoboAssets ${version} · ${index.length} entries · ${Math.ceil(manifest.length / 1024)} KiB index · full-size previews`,
);

function notices() {
  const sections = [];
  const legal = /^(?:licen[sc]e|notice|copying|copyright)(?:[._-].*)?$/i;
  const { dependencies } = JSON.parse(read("package.json"));
  for (const name of [
    ...Object.keys(dependencies),
    "scheduler",
    "styled-jsx",
    "@swc/helpers",
    "tslib",
  ].sort()) {
    const path = `node_modules/${name}`;
    const pkg = JSON.parse(read(`${path}/package.json`));
    const licenses = readdirSync(path)
      .filter((file) => legal.test(file))
      .sort();
    assert(licenses.length, `No notice for ${name}`);
    sections.push(
      `${name} ${pkg.version} · https://www.npmjs.com/package/${name}`,
    );
    for (const file of licenses) sections.push(read(`${path}/${file}`));
  }
  const compiled = "node_modules/next/dist/compiled";
  for (const file of readdirSync(compiled, { recursive: true }).sort()) {
    if (legal.test(file.split(/[\\/]/).at(-1)))
      sections.push(`Next.js · ${file}`, read(`${compiled}/${file}`));
  }
  return sections.join("\n\n");
}
