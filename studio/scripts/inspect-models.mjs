// Local source-geometry checks for examples/inspect_models.py. Never repack a release.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve, join } from "node:path";
import { launchBrowser } from "./chromium.mjs";
import { previewPage } from "./preview-page.mjs";
import { checkPreview } from "./release.mjs";
import objectTypes from "../../src/roboassets/data/object_types.json" with { type: "json" };

const directory = resolve(process.argv[2]);
const entries = JSON.parse(readFileSync(0, "utf8"));
const directions = {
  overview: null,
  front: [0, 0, 1],
  side: [1, 0, 0],
  top: [0, 1, 0.00001],
  underside: [0, -1, 0.00001],
  rear: [0, 0, -1],
};

const browser = await launchBrowser();
try {
  const page = await previewPage(browser);
  for (const { name, family, joints, views } of entries) {
    if (!/^[a-zA-Z0-9_]+$/.test(name)) throw Error("Invalid model ID");
    const data = readFileSync(join(directory, name + ".glb")).toString(
      "base64",
    );
    const images = await page.evaluate(
      async (options) => {
        const images = [];
        for (const direction of options.directions) {
          const image = await window.preview(
            options.data,
            false,
            options.vehicle,
            options.joints,
            options.adapter,
            undefined,
            !!options.joints.length,
            false,
            options.ladle,
            direction,
          );
          images.push(image);
        }
        return images;
      },
      {
        data,
        joints,
        vehicle: /fleet|vehicles|transport|truck/.test(family),
        adapter: family.endsWith("_adapters"),
        ladle: objectTypes.objects.soup_ladle.includes(name),
        directions: views.map((view) => {
          if (!Object.hasOwn(directions, view))
            throw Error("Unknown view " + view);
          return directions[view];
        }),
      },
    );
    images.forEach((encoded, i) => {
      const bytes = Buffer.from(encoded, "base64");
      checkPreview(bytes, "model", name);
      const suffix = views[i] === "overview" ? "" : "-" + views[i];
      writeFileSync(join(directory, name + suffix + ".webp"), bytes);
    });
  }
} finally {
  await browser.close();
}
