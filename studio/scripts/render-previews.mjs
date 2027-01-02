import {
  originalPacks,
  livingPacks,
  habitatPacks,
  craftPacks,
  operatePacks,
  capturePacks,
  dailyPacks,
  ikeaPacks,
} from "./release.mjs";
// Optional maintainer step. All rendering is local. No listener or URL fetches.
import { mkdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { inflateSync } from "node:zlib";
import { unzipSync, zipSync } from "fflate";
import ts from "typescript";
import objectTypes from "../../src/roboassets/data/object_types.json" with { type: "json" };
import { launchBrowser } from "./chromium.mjs";

import {
  release,
  supplement,
  releaseVersion,
  types,
  checkPreview,
} from "./release.mjs";
const pack = process.argv[2]?.slice(2);
const draft = process.argv.includes("--draft");
if (draft && pack !== "workbench")
  throw Error("Draft inspection requires Workbench");
const travel = process.argv.includes("--travel");
const rear = process.argv.includes("--rear");
if (rear && !travel) throw Error("Rear inspection requires --travel");
if (
  travel &&
  !operatePacks.includes(pack) &&
  pack !== "sewing100" &&
  pack !== "workbench"
)
  throw Error("Travel views require Workbench, Operate or sewing100");
const staged = [
  "retail",
  "studio200",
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
  "workbench",
  "refrigerators",
].includes(pack)
  ? unzipSync(readFileSync(`generated/${pack}${draft ? "-draft" : ""}.zip`))
  : null;
const {
  version,
  entries,
  revised,
  meshDigest,
  digest: hash,
} = staged
  ? {
      version: releaseVersion(),
      entries: supplement(staged, releaseVersion(), pack),
    }
  : release();
const meshesOnly = process.argv[2] === "--meshes";
const args = staged ? [] : meshesOnly ? [...revised] : process.argv.slice(2);
// Version render logic separately from each model. Adding a room should not
// invalidate previews for thousands of unchanged meshes.
const inputs = createHash("sha256");
for (const path of [
  "scripts/render-previews.mjs",
  "src/lighting.ts",
  "src/finishes.ts",
  "src/ground.ts",
  "src/geometry.ts",
  "scripts/preview-scene.mjs",
  "package-lock.json",
])
  inputs.update(readFileSync(path));
const output = draft
  ? rear
    ? "generated/draft-rear"
    : travel
      ? "generated/draft-travel"
      : "generated/draft"
  : travel
    ? rear
      ? "generated/travel-rear"
      : "generated/travel"
    : `generated/previews-${inputs.digest("hex").slice(0, 12)}`;
mkdirSync(output, { recursive: true });
const compile = (name) =>
  ts.transpileModule(readFileSync("src/" + name + ".ts", "utf8"), {
    compilerOptions: {
      module: ts.ModuleKind.ESNext,
      target: ts.ScriptTarget.ES2022,
    },
  }).outputText;
const browser = await launchBrowser();
const files = {
  "/lighting.js": compile("lighting"),
  "/finishes.ts": compile("finishes"),
  "/ground.js": compile("ground"),
  "/geometry.js": compile("geometry"),
  "/preview-scene.mjs": readFileSync("scripts/preview-scene.mjs"),
  "/three.module.js": readFileSync("node_modules/three/build/three.module.js"),
  "/three.core.js": readFileSync("node_modules/three/build/three.core.js"),
};
try {
  const page = await browser.newPage();
  page.on("pageerror", (e) => console.error(e));
  await page.route("**/*", (route) => {
    const { pathname: path } = new URL(route.request().url());
    if (path === "/")
      return route.fulfill({
        contentType: "text/html",
        body: `<script type="importmap">{"imports":{"three":"/three.module.js","three/addons/":"/addons/"}}</script><script type="module" src="/preview-scene.mjs"></script>`,
      });
    if (path in files)
      return route.fulfill({
        contentType: "text/javascript",
        body: files[path],
      });
    if (/^\/addons\/[A-Za-z0-9_/]+\.js$/.test(path))
      return route.fulfill({
        contentType: "text/javascript",
        path: "node_modules/three/examples/jsm/" + path.slice(8),
      });
    return route.abort();
  });
  await page.goto("http://studio.test/");
  await page.waitForFunction(() => window.preview !== undefined, null, {
    timeout: 10000,
  });
  const previews = {};
  let count = 0;
  for (const {
    name,
    kind: rawKind,
    family,
    file,
    native,
    joints,
    patterns,
  } of entries) {
    if (args.length && !args.includes(name)) continue;
    const kind = types[rawKind];
    // The same GLB can be compressed differently by Python and Node.js.
    const model = inflateSync(Buffer.from(file, "base64"));
    // Printed labels are separate GLB nodes. Mirror Studio's attachment to the
    // marked part without changing the native joint membership in the packet.
    let posed = travel || family?.endsWith("_cases") ? joints : [];
    if (posed?.length && native && kind === "model") {
      const { asset } = JSON.parse(
        inflateSync(Buffer.from(native, "base64").subarray(6)),
      );
      if (asset.markings?.length)
        posed = posed.map((joint) => ({
          ...joint,
          members: joint.members.concat(
            asset.markings
              .filter((mark) => joint.members.includes(mark.part))
              .map((mark) => "print." + mark.name),
          ),
        }));
    }
    if (travel && name === "pennant_gate_sign")
      posed = posed.map((j) => ({ ...j, travel: Math.PI / 2 }));
    if (travel && rear && name === "secant_angle_rule")
      posed = posed.map((j) =>
        j.name === "angle" ? { ...j, travel: Math.PI / 3 } : j,
      );
    // Show one moving element at a time when their paths cross.
    if (travel && name === "selvedge_folding_board")
      posed = posed.filter((j) => j.name === (rear ? "hem" : "right"));
    if (travel && name === "sencha_tea_steeper")
      posed = posed.filter((j) => j.name === (rear ? "cup" : "basket"));
    if (travel && name === "mallow_pet_feeder")
      posed = posed.filter((j) => j.name === "lid");
    if (travel && name === "relay_parcel_hatch") {
      const side = rear ? "rear" : "front";
      posed = posed.filter((j) => j.name === side || j.name === side + "_up");
    }
    const digest = createHash("sha256")
      .update(model)
      .update(
        JSON.stringify([
          kind,
          family,
          posed?.length ? posed : joints,
          patterns,
        ]),
      )
      .digest("hex")
      .slice(0, 20);
    const target =
      travel || draft
        ? `${output}/${name}.webp`
        : `${output}/${name}-${digest}.webp`;
    if (draft || travel || args.length || !existsSync(target)) {
      const data = await page.evaluate(
        (params) => window.preview(...params),
        [
          model.toString("base64"),
          kind !== "model",
          /fleet|vehicles|transport|truck/.test(family),
          posed,
          family?.endsWith("_adapters"),
          patterns,
          travel,
          rear,
          objectTypes.objects.soup_ladle.includes(name),
        ],
      );
      writeFileSync(target, Buffer.from(data, "base64"));
    }
    previews[`${name}.webp`] = readFileSync(target);
    checkPreview(previews[`${name}.webp`], kind, name);
    if (++count % 200 === 0 || args.length) console.log(count, name, target);
  }
  if (draft) {
    console.log("Draft preview in", output);
  } else if (travel) {
    console.log(count, pack, "in motion");
  } else if (staged) {
    for (const [name, data] of Object.entries(previews))
      staged["previews/" + name] = data;
    const volume =
      pack === "workbench"
        ? JSON.parse(Buffer.from(staged["index.json"])).volume
        : undefined;
    if (volume !== undefined && !/^workbench[0-9]+$/.test(volume))
      throw Error("Invalid Workbench volume");
    writeFileSync(
      `../docs/${volume ?? pack}-${version}.zip`,
      zipSync(staged, { level: 6, mtime: new Date(2020, 0, 1) }),
    );
    console.log("Packed", count, pack, "models and previews");
  } else if (!args.length || meshesOnly) {
    previews["meshes.sha256"] = Buffer.from(meshDigest);
    previews["source.sha256"] = Buffer.from(hash + "\n");
    previews["LICENSE-CONTENT"] = readFileSync("../LICENSE-CONTENT");
    previews["LICENSE"] = readFileSync("../LICENSE");
    previews["mobile_dual_arm.NOTICE.txt"] = readFileSync(
      "../src/roboassets/data/mobile_dual_arm.NOTICE.txt",
    );
    previews["README.txt"] = Buffer.from(
      `RoboAssets ${version} studio renders by RoboGoGoGo and contributors. CC BY 4.0.\nhttps://github.com/RoboGoGoGo/RoboAssets\n`,
    );
    writeFileSync(
      `../docs/studio-${meshesOnly ? "details" : "previews"}-${version}.zip`,
      zipSync(previews, { level: 3, mtime: new Date(2020, 0, 1) }),
    );
    console.log("Packed", count, "previews");
  }
} finally {
  await browser.close();
}
