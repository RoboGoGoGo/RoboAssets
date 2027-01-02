// The release and the individual model inspector must use the same renderer.
// Serve only the local Three.js modules requested by the preview page.
import { readFileSync } from "node:fs";
import ts from "typescript";

export async function previewPage(browser) {
  const compile = (name) =>
    ts.transpileModule(readFileSync("src/" + name + ".ts", "utf8"), {
      compilerOptions: {
        module: ts.ModuleKind.ESNext,
        target: ts.ScriptTarget.ES2022,
      },
    }).outputText;
  const files = {
    "/lighting.js": compile("lighting"),
    "/finishes.ts": compile("finishes"),
    "/ground.js": compile("ground"),
    "/geometry.js": compile("geometry"),
    "/preview-scene.mjs": readFileSync("scripts/preview-scene.mjs"),
    "/three.module.js": readFileSync(
      "node_modules/three/build/three.module.js",
    ),
    "/three.core.js": readFileSync("node_modules/three/build/three.core.js"),
  };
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

  return page;
}
