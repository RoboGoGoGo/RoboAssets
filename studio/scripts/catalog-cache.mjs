import {
  constructionPacks,
  ledger,
  propsLedger,
  propsPacks,
} from "./construction.mjs";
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
// A warm dev launch only stats the inputs and lists the output directory.
// Builds, tests and explicit preparation still verify every file.
import { readFileSync, readdirSync, statSync } from "node:fs";

export function catalogState(version) {
  const inputs = [
    "scripts/catalog-cache.mjs",
    "scripts/prepare.mjs",
    "scripts/construction.mjs",
    ledger,
    propsLedger,
    "../src/roboassets/data/imported.json",
    "public/reviews/striking-studies.zip",
    "public/kitchens.zip",
    "scripts/release.mjs",
    "../browser/unpack.mjs",
    "package.json",
    "package-lock.json",
    "../pyproject.toml",
    "../src/roboassets/data/product_names.json",
    "../LICENSE",
    "../LICENSE-CONTENT",
    "../docs/everyday.zip",
    "scripts/status.mjs",
    "../src/roboassets/data/catalog_status.json",
    "../src/roboassets/data/active_reviews.json",
    "../src/roboassets/data/model_fit.json",
    "../docs/environments.zip",
    `../docs/studio-meshes-${version}.json.gz`,
    ...[
      ...constructionPacks,
      ...propsPacks,
      "imported",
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
      "catalog",
      "studio-previews",
      "studio-details",
    ].map((name) => `../docs/${name}-${version}.zip`),
  ];
  return JSON.stringify(
    inputs.map((path) => {
      const info = statSync(path, { throwIfNoEntry: false });
      return [path, info?.size, info?.mtimeMs];
    }),
  );
}

export function isPrepared(stamp, state, folder) {
  try {
    const saved = JSON.parse(readFileSync(stamp, "utf8"));
    if (saved.state !== state || !Array.isArray(saved.files)) return false;
    for (const file of [
      "index.gz",
      "LICENSE.txt",
      "LICENSE-CONTENT.txt",
      "notices.txt",
    ])
      if (!statSync(`${folder}/../${file}`).size) return false;
    const files = new Set(readdirSync(folder));
    // A metadata refresh may reuse packets only if the cached downloads
    // still match the release inputs. Release tests also check hashes.
    for (const [source, size] of JSON.parse(state)) {
      if (!source.startsWith("../docs/") || !source.endsWith(".zip")) continue;
      const name = source.slice("../docs/".length);
      if (files.has(name) && statSync(folder + "/" + name).size !== size)
        return false;
    }
    return saved.files.every((name) => files.has(name));
  } catch {
    return false;
  }
}

// Review decisions and stock measurements affect search metadata only. Reuse the last
// fully verified packet set, including the original file-presence checks.
export function statusRefresh(stamp, state, folder) {
  try {
    const previous = JSON.parse(readFileSync(stamp, "utf8")).state;
    const assets = (snapshot) =>
      JSON.stringify(
        JSON.parse(snapshot).filter(
          ([path]) =>
            path !== "../src/roboassets/data/catalog_status.json" &&
            path !== "../src/roboassets/data/active_reviews.json" &&
            path !== "../src/roboassets/data/model_fit.json" &&
            path !== "scripts/catalog-cache.mjs" &&
            path !== "scripts/status.mjs",
        ),
      );
    return (
      previous !== state &&
      assets(previous) === assets(state) &&
      isPrepared(stamp, previous, folder)
    );
  } catch {
    return false;
  }
}

// This path rebuilds the Workbench, construction packs, recipe index, audit
// and visibility. Other release packets must still match their inputs.
export function workbenchRefresh(stamp, state, folder) {
  try {
    const previous = JSON.parse(readFileSync(stamp, "utf8")).state;
    const fixed = (snapshot) =>
      JSON.stringify(
        JSON.parse(snapshot).filter(
          ([path]) =>
            !/^\.\.\/docs\/(workbench[0-9]*|construction[0-9]+|props[0-9]+|quality|catalog)-[0-9.]+\.zip$/.test(
              path,
            ) &&
            ![
              "scripts/catalog-cache.mjs",
              "scripts/construction.mjs",
              ledger,
              propsLedger,
              "../src/roboassets/data/imported.json",
              "../src/roboassets/data/catalog_status.json",
              "../src/roboassets/data/active_reviews.json",
              "../src/roboassets/data/model_fit.json",
            ].includes(path),
        ),
      );
    return (
      previous !== state &&
      fixed(previous) === fixed(state) &&
      isPrepared(stamp, previous, folder)
    );
  } catch {
    return false;
  }
}
