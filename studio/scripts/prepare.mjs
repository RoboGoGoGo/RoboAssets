// Materialize the released browser archive, keeping the build independent of
// sibling Python packages, GPU drivers, remote APIs and the maintainer's build/.
import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import {
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  writeFileSync,
} from "node:fs";
import { gzipSync, inflateSync } from "node:zlib";
import { unzipSync } from "fflate";

// A second dev server or a local check must not invalidate all 13,000
// cached files while another browser is using the same checkout.
function writeChanged(path, bytes) {
  const content = Buffer.from(bytes);
  if (existsSync(path) && readFileSync(path).equals(content)) return;
  writeFileSync(path, content);
}
const read = (path) => readFileSync(path, "utf8");
const version = /^version\s*=\s*"(\d+\.\d+\.\d+)"/m.exec(
  read("../pyproject.toml"),
)?.[1];
assert(version, "Missing RoboAssets release version");
const root = "public/catalog";
const folder = `${root}/${version}`;
mkdirSync(folder, { recursive: true });
const archive = readFileSync(`../docs/browser-${version}.zip`);
const files = unzipSync(archive);
const html = Buffer.from(files["RoboAssets.html"]).toString("utf8");
const marker = '<script type="application/json" id="data">';
const start = html.indexOf(marker);
assert(start !== -1, "Missing embedded catalog");
const entries = JSON.parse(
  html.slice(start + marker.length, html.indexOf("</script>", start)),
);
const models = new Set(
  entries.filter((r) => r.kind === "Models").map((r) => r.name),
);
const names = new Set();
const types = { Models: "model", Rooms: "environment", Sets: "set" };
const index = [];
const thumbnails = `../docs/studio-previews-${version}.zip`;
const previews = existsSync(thumbnails)
  ? unzipSync(readFileSync(thumbnails))
  : null;
if (previews) {
  assert.equal(
    Buffer.from(previews["source.sha256"]).toString().trim(),
    hash(archive),
    "Rebuild previews for this browser release",
  );
}

for (const row of entries) {
  const { kind, name, image, file, native, joints, ...fields } = row;
  assert(
    /^[a-z0-9_]+$/.test(name) && !names.has(name) && types[kind],
    `Invalid or duplicate entry ${name}`,
  );
  names.add(name);
  const path = `${folder}/${name}`;
  const preview = previews
    ? previews[`${name}.webp`]
    : Buffer.from(image, "base64");
  assert(
    preview?.length &&
      Buffer.from(preview.subarray(8, 12)).toString() === "WEBP",
    `Missing preview for ${name}`,
  );
  const source = Buffer.from(native, "base64");
  const binary = inflateSync(Buffer.from(file, "base64"));
  assert.equal(binary.toString("ascii", 0, 4), "glTF", name);
  assert.equal(binary.readUInt32LE(8), binary.length, name);
  const gltf = JSON.parse(
    binary.toString("utf8", 20, 20 + binary.readUInt32LE(12)),
  );
  const nodes = new Set(gltf.nodes.map((node) => node.name));
  if (kind === "Models") {
    assert.equal(source.subarray(0, 6).toString("hex"), "474747014901", name);
    // Earlier presets sometimes have live joints but no mechanism tags.
    fields.mechanisms = [
      ...new Set(joints.map((j) => (j.pivot ? "hinge" : "slide"))),
    ];
    for (const joint of joints) {
      assert(
        joint.members.length && joint.members.every((n) => nodes.has(n)),
        `Missing joint geometry in ${name}`,
      );
    }
  } else {
    const { instances } = JSON.parse(source);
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
  // Keep the exact bytes of both download formats, separate from the search data.
  writeChanged(`${path}.json`, JSON.stringify({ name, file, native, joints }));
  writeChanged(`${path}.webp`, preview);
  index.push({ kind: types[kind], name, ...fields });
}
function hash(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}
const downloads = [
  "browser",
  "visuals",
  "environments",
  "everyday",
  "catalog",
].map((id) => {
  const file = ["environments", "everyday"].includes(id)
    ? `${id}.zip`
    : `${id}-${version}.zip`;
  const path = `../docs/${file}`;
  const data = readFileSync(path);
  writeChanged(`${folder}/${file}`, data);
  return { id, file, bytes: data.length, sha256: hash(data) };
});
for (const name of ["LICENSE", "LICENSE-CONTENT"])
  writeChanged(`${root}/${name}.txt`, readFileSync(`../${name}`));
writeChanged(`${root}/notices.txt`, notices());
const manifest = gzipSync(
  JSON.stringify({ version, items: index, downloads }),
  { level: 9 },
);
writeChanged(`${root}/index.gz`, manifest);
console.log(
  `RoboAssets ${version} · ${index.length} entries · ${Math.ceil(manifest.length / 1024)} KiB index · ${previews ? "studio" : "offline"} previews`,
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
