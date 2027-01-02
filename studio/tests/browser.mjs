import { strict as assert } from "node:assert";
import { createHash } from "node:crypto";
import { mkdirSync, readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { unzipSync } from "fflate";
import { launchBrowser } from "../scripts/chromium.mjs";
import { serve } from "../scripts/serve.mjs";

const { downloads, version } = JSON.parse(
  gunzipSync(readFileSync("out/catalog/index.gz")),
);
const { server, origin } = await serve();
const browser = await launchBrowser();
mkdirSync("test-results", { recursive: true });
const errors = [];
const paths = [];
const sha256 = (b) => createHash("sha256").update(b).digest("hex");
async function newPage(options) {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 960 },
    ...options,
  });
  page.setDefaultTimeout(15000);
  // Switching between the catalog and a rendered kitchen tears down a full WebGL scene.
  page.setDefaultNavigationTimeout(60000);
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (msg) => {
    if (
      msg.type() === "error" &&
      !msg.text().includes("Failed to load resource")
    )
      errors.push(msg.text());
  });
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (/^https?:$/.test(url.protocol)) {
      if (url.origin !== origin) errors.push("Remote request " + url);
      paths.push(url.pathname);
    }
  });
  return page;
}
const page = await newPage({
  permissions: ["clipboard-read", "clipboard-write"],
});
const role = (role, name, p = page) => p.getByRole(role, { name, exact: true });
const button = (name, p) => role("button", name, p);
const link = (name, p) => role("link", name, p);
const field = (name, p) => role("combobox", name, p);
const range = (name, p) => role("slider", name, p);
async function view(id, p = page) {
  await p.goto(origin + "/?id=" + id);
  await ready(id, p);
}
async function ready(id, p = page) {
  await p.waitForFunction(
    (id) =>
      document.querySelector(".asset-id code")?.textContent === id &&
      document.querySelector('.viewport[data-status="ready"] .ruler')
        ?.textContent,
    id,
  );
  await p.evaluate(() => document.fonts.ready);
}
async function shoot(name, p = page) {
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({
    path: "test-results/" + name + ".png",
    animations: "disabled",
  });
}
async function audit(name, p = page) {
  if (!(await p.evaluate(() => !!window.axe)))
    await p.addScriptTag({ path: "node_modules/axe-core/axe.min.js" });
  const issues = await p.evaluate(async () => {
    const result = await window.axe.run(document, {
      runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"],
    });
    return result.violations.map((v) => ({
      id: v.id,
      element: v.nodes[0].target,
      reason: v.nodes[0].failureSummary,
    }));
  });
  if (issues.length) errors.push({ name, issues });
}
async function frame() {
  await page.evaluate(
    () =>
      new Promise((done) =>
        requestAnimationFrame(() => requestAnimationFrame(() => done())),
      ),
  );
  // Compare settled frames so the initial pose and reset have the same finish.
  await page
    .locator(".stage canvas[data-refining]")
    .waitFor({ state: "detached" });
  return sha256(await page.locator(".stage canvas").screenshot());
}
async function download(name, filename, p = page) {
  const [result] = await Promise.all([
    p.waitForEvent("download"),
    button(name, p).click(),
  ]);
  assert.equal(result.suggestedFilename(), filename);
  return readFileSync(await result.path());
}
async function noOverflow(p = page) {
  assert(
    await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
  );
}
try {
  await page.goto(origin);
  const cards = page.locator(".card");
  await cards.first().waitFor();
  assert.equal(await cards.count(), 24);
  assert(
    !paths.some((path) => path.endsWith(".json") || path.endsWith(".zip")),
    "Gallery requested a model or archive",
  );
  await page.evaluate(() =>
    Promise.all(
      [...document.querySelectorAll(".card img")]
        .slice(0, 12)
        .map((i) => i.decode()),
    ),
  );
  assert(
    await page
      .locator(".card img")
      .evaluateAll((images) =>
        images
          .slice(0, 12)
          .every((i) => i.naturalWidth === 480 && i.naturalHeight === 360),
      ),
    "The live gallery must use the full model renders",
  );
  await page
    .locator(".result-head strong")
    .filter({ hasText: "8,519" })
    .waitFor();
  await shoot("library");
  assert(
    await page
      .locator('.card-link[data-kind="model"] h3')
      .evaluateAll(
        (titles) =>
          titles.length === 24 &&
          titles.every((h) => h.scrollWidth <= h.clientWidth + 1),
      ),
    "Featured models should fit their card titles",
  );
  await audit("library");
  const typeMenu = page.locator(".type-picker");
  await typeMenu.click();
  const types = role("dialog", "Object types");
  const searchTypes = types.getByRole("searchbox");
  await searchTypes.fill("press garlic");
  await types
    .locator(".type-options button")
    .filter({ hasText: "Garlic press" })
    .waitFor();
  await types
    .locator(".type-options img")
    .first()
    .evaluate((img) => img.decode());
  await audit("object types");
  await searchTypes.press("Enter");
  await page.waitForURL(
    (url) => url.searchParams.get("object") === "garlic_press",
  );
  await cards.nth(2).waitFor({ state: "detached" });
  assert.equal(await cards.count(), 2);
  await typeMenu.click();
  await button("Clear garlic press filter", types).click();
  await cards.nth(23).waitFor();
  assert(!new URL(page.url()).searchParams.has("object"));
  await button("Filters").click();
  const physical = role("dialog", "Filter models");
  await field("Object type", physical).selectOption("pizza_wheel");
  await field("Feature", physical).selectOption("pad_path");
  await physical.getByText(/widest checked opening/).waitFor();
  await physical.getByLabel("Max. grip span (mm)").fill("28");
  await physical.getByLabel("Max. mass (g)").fill("100");
  await physical.getByLabel("Max. side length (mm)").fill("178");
  await button("Show 1 design", physical).click();
  await cards.nth(1).waitFor({ state: "detached" });
  assert.equal(await typeMenu.locator("small").innerText(), "1");
  assert.deepEqual(await cards.locator(".card-fit span").allInnerTexts(), [
    "85 mm opening",
    "25.44 mm grip",
    "48 g",
    "178 mm longest side",
  ]);
  await button("Clear filters").click();
  await cards.nth(23).waitFor();
  await link("Next page").click();
  await link("Page 2").waitFor();
  assert.equal(new URL(page.url()).searchParams.get("page"), "2");
  await field("Sort by").selectOption("latest");
  const latestUrl = new URL(page.url());
  assert.equal(latestUrl.searchParams.get("sort"), "latest");
  assert(!latestUrl.searchParams.has("page"));
  await page.reload();
  await cards.first().waitFor();
  assert.equal(await field("Sort by").inputValue(), "latest");
  assert.equal(await cards.count(), 24);
  await link("Next page").waitFor();
  await field("Sort by").selectOption("featured");
  await page.goBack();
  await link("Open Warehouse forklift").waitFor();
  await button("List view").click();
  await page.locator(".rows .card-size").first().waitFor();
  await field("Sort by").selectOption("name");
  const titles = await page.locator(".card h3").allTextContents();
  const byName = new Intl.Collator("en", { numeric: true });
  assert.equal(titles.length, 24);
  assert.deepEqual(titles, titles.toSorted(byName.compare));
  await field("Sort by").selectOption("featured");
  await button("Grid view").click();
  await button("Filters").click();
  await field("Mechanism").selectOption("hinge");
  await field("Motion").selectOption("articulated");
  await shoot("filters");
  await audit("filters");
  await page.getByRole("button", { name: /Show \d.*design/ }).click();
  await page.keyboard.press("/");
  const search = page.getByRole("searchbox");
  assert(await search.evaluate((i) => i === document.activeElement));
  await search.fill("refrigerator");
  await link("Open Refrigerator").waitFor();
  await search.fill("RA101");
  await page.getByText("No matches", { exact: true }).waitFor();
  await button("Clear filters").click();
  await link("Open Corn flakes").waitFor();
  assert.equal(await cards.count(), 1);
  await button("Save Corn flakes").click();
  await page.reload();
  await button("Unsave Corn flakes").waitFor();
  await link("Open Corn flakes").click();
  await ready("corn_flakes");
  console.log(
    "Search, filters, ordering, pagination, bookmarks, lazy loading and navigation passed",
  );
  const initial = await frame();
  await field("Camera view").selectOption("back");
  assert.notEqual(await frame(), initial);
  await button("Interaction points").click();
  await page.locator(".markers button").nth(1).waitFor();
  await page.waitForFunction(
    () => document.querySelector(".markers button:nth-child(2)")?.style.left,
  );
  const positions = await page
    .locator(".markers button")
    .evaluateAll((all) => all.map((b) => b.getBoundingClientRect().x));
  assert(
    Math.abs(positions[0] - positions[1]) >= 25,
    "Back-view markers overlap",
  );
  await shoot("barcode");
  await audit("barcode");
  await button("Collision shapes").click();
  await shoot("collision");
  assert.equal(await page.locator(".markers button:visible").count(), 0);
  await button("Collision shapes").click();
  await button("Interaction points").click();
  await button("Reset camera").click();
  await range("Explode").press("End");
  assert.notEqual(await frame(), initial);
  await range("Explode").press("Home");
  await button("Copy share link").click();
  assert.equal(
    await page.evaluate(() => navigator.clipboard.readText()),
    origin + "/?id=corn_flakes",
  );
  const corn = JSON.parse(
    readFileSync("out/catalog/" + version + "/corn_flakes.json"),
  );
  assert.deepEqual(
    await download("Download GGG", "corn_flakes.ggg"),
    Buffer.from(corn.native, "base64"),
  );
  await link("Asset library").click();
  assert.equal(await search.inputValue(), "RA101");
  await page.keyboard.press("/");
  await search.fill("cabover_drop_side");
  await link("Search Extended Models").click();
  await link("Open Cabover drop side").click();
  await ready("cabover_drop_side");
  await field("Chassis").selectOption("tandem_drop_side");
  await ready("tandem_drop_side");
  await field("Truck body").selectOption("tandem_water_body");
  await ready("tandem_water_body");
  assert.equal(await field("Chassis").inputValue(), "tandem_water_body");
  await shoot("truck");
  await audit("truck");
  await button("Drop test").click();
  await button("Drop").click();
  await button("Exit drop test").click();
  await button("Drive").click();
  const telemetry = page.locator(".drive-stats");
  await telemetry.waitFor();
  const readDrive = (pattern) =>
    page.waitForFunction(
      (pattern) =>
        new RegExp(pattern).test(
          document.querySelector(".drive-stats")?.textContent ?? "",
        ),
      pattern.source,
    );
  await page.keyboard.down("w");
  await page.keyboard.down("a");
  await readDrive(/^[1-9].*32° L$/);
  await page.keyboard.up("w");
  await page.keyboard.up("a");
  await page.keyboard.down("Space");
  await readDrive(/^0\.0 km\/h/);
  await page.keyboard.up("Space");
  await button("Reset drive").click();
  await readDrive(/^0\.0 km\/h · 0\.0 m · 0°$/);
  const reverse = await button("Reverse").boundingBox();
  await page.mouse.move(reverse.x + 10, reverse.y + 10);
  await page.mouse.down();
  await readDrive(/^-/);
  await page.mouse.move(10, 10);
  await page.mouse.up();
  await readDrive(/^0\.0 km\/h/);
  await audit("drive");
  await button("Exit drive").click();
  await button("Drive").waitFor();
  assert.equal(await telemetry.count(), 0);
  await button("Save Tandem water body").click();
  await link("Saved 2").click();
  await link("Open Tandem water body").waitFor();
  await audit("saved");
  const selected = unzipSync(
    await download("Download all (2)", "roboassets-saved.zip"),
  );
  assert(
    selected["objects/tandem_water_body.glb"] &&
      selected["objects/corn_flakes.ggg"],
  );
  await link("Compare sizes").click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  assert.equal(await page.locator(".compare-titles h2").count(), 2);
  await page.goto(origin + "/?reuse=all&id=golf_ball");
  await ready("golf_ball");
  await link("Compare sizes").click();
  await page.getByLabel("Search comparison models").fill("table tennis ball");
  await page.getByRole("button", { name: /^Choose Table tennis ball/ }).click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  const widths = await page
    .locator(".dimension-line")
    .evaluateAll((all) => all.map((a) => a.getBoundingClientRect().width));
  assert(Math.abs(widths[0] / widths[1] - 43 / 40) < 0.001);
  await button("Side").click();
  await button("Copy share link").click();
  const shareURL = await page.evaluate(() => navigator.clipboard.readText());
  await page.goto(shareURL);
  await page.locator('.drawing[data-status="ready"]').waitFor();
  assert.equal(await button("Side").getAttribute("aria-pressed"), "true");
  await audit("comparison");
  await button("Replace Golf ball").click();
  await page.getByLabel("Search comparison models").fill("billiard ball");
  await page
    .getByRole("button", { name: /^Choose Billiard ball/ })
    .first()
    .click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  await button("Remove Table tennis ball").click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  assert.equal(await page.locator(".compare-titles h2").count(), 1);
  await page.goto(origin + "/?family=toy_castles");
  await link("Open Sandstone citadel").waitFor();
  assert.equal(await page.locator(".card").count(), 6);
  await search.fill("Sandstone citadel");
  await page.locator(".card:only-child").waitFor();
  await search.fill("Sandstone citadel 191 mm");
  await page.getByText("191 mm in Python", { exact: true }).waitFor();
  await link("Open Sandstone citadel").click();
  await ready("sandstone_citadel_180mm");
  const customWidth = role("spinbutton", "Width in Python (mm)");
  await customWidth.waitFor();
  assert.equal(await customWidth.inputValue(), "191");
  assert.match(await page.locator("#width-hint").innerText(), /180 mm/);
  await page.goto(origin + "/?family=toy_castles");
  await link("Open Sandstone citadel").waitFor();
  await search.fill("Sandstone citadel 203 mm");
  await link("Open Sandstone citadel 203 mm").click();
  await ready("sandstone_citadel_203mm");
  assert.equal(await field("Nominal width").locator("option").count(), 5);
  assert.equal(await page.locator(".more .card").count(), 4);
  assert.equal(
    await page
      .locator(".more")
      .getByText(/Sandstone citadel/)
      .count(),
    0,
  );
  await page.locator(".usage summary").click();
  assert.equal(await customWidth.inputValue(), "203");
  await customWidth.fill("227");
  assert.equal(await button("Copy Python code").count(), 0);
  await customWidth.fill("191");
  await button("Copy Python code").click();
  const python = await page.evaluate(() => navigator.clipboard.readText());
  assert.match(python, /toy_castles\/sandstone_citadel/);
  assert.match(python, /width_mm=191/);
  assert.equal(
    await field("Nominal width").inputValue(),
    "sandstone_citadel_203mm",
  );
  await shoot("custom-width");
  await audit("custom-width");
  await field("Nominal width").selectOption("sandstone_citadel_180mm");
  await ready("sandstone_citadel_180mm");
  await link("Compare sizes").click();
  await page.getByLabel("Search comparison models").fill("sandstone citadel");
  const castleWidths = field("Width of Sandstone citadel");
  assert.equal(await castleWidths.locator("option").count(), 4);
  await castleWidths.selectOption("sandstone_citadel_203mm");
  await page
    .getByRole("button", { name: /^Choose Sandstone citadel 203 mm/ })
    .click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  assert.deepEqual(
    (await page.locator(".compare-titles h2").allTextContents()).map((t) =>
      t.trim(),
    ),
    ["Sandstone citadel 180 mm", "Sandstone citadel 203 mm"],
  );
  await page.goto(origin + "/?id=turning_cell&instance=field_case_480mm_2");
  await ready("turning_cell");
  const usage = page
    .locator(".usage summary")
    .filter({ hasText: "Use in Python" });
  await usage.click();
  const caseWidth = role("spinbutton", "Width for field_case_480mm_2 (mm)");
  assert.equal(await caseWidth.inputValue(), "480");
  await caseWidth.fill("391");
  await button("Copy Python code").click();
  const roomCode = await page.evaluate(() => navigator.clipboard.readText());
  assert.match(roomCode, /ra\.place_environment\(\s+"turning_cell"/);
  assert(roomCode.includes('widths_mm={"field_case_480mm_2": 391}'));
  await shoot("instance-width");
  await audit("instance-width");
  await button("Clear selection").click();
  await usage.click();
  assert.equal(await caseWidth.count(), 0);
  assert(
    !(await page.locator(".usage code").first().innerText()).includes(
      "widths_mm",
    ),
  );
  await view("entry_bench_740mm");
  await field("Nominal width").selectOption("entry_bench_1280mm");
  await ready("entry_bench_1280mm");
  await view("assembly_vise_212mm");
  await field("Nominal width").selectOption("assembly_vise_268mm");
  await ready("assembly_vise_268mm");
  const clamp = range("Clamp");
  await clamp.press("End");
  assert.equal(await clamp.inputValue(), "100");
  const vise = "bench_vises/assembly_vise_268mm.glb";
  const sizes = unzipSync(
    readFileSync(`out/catalog/${version}/sizes-${version}.zip`),
    { filter: ({ name }) => name === vise },
  );
  assert.equal(
    sha256(await download("Download GLB", "assembly_vise_268mm.glb")),
    sha256(sizes[vise]),
  );
  await shoot("vise");
  await view("twin_way_idler");
  await field("Guide").selectOption("quad_way_idler");
  await ready("quad_way_idler");
  await field("Carriage").selectOption("quad_way_cradle");
  await ready("quad_way_cradle");
  console.log(
    "Camera, labels, collision display, geometry downloads, variants and saved ZIP passed",
  );
  await view("cortado_mug");
  const strip = page.locator(".model-strip");
  assert(await button("Previous models").isDisabled());
  await button("Next models").click();
  await page.waitForFunction(
    () => document.querySelector(".model-strip").scrollLeft > 40,
  );
  await strip.locator('a[href*="id=pbr_gladelig_blue_mug"]').click();
  await ready("pbr_gladelig_blue_mug");
  const selectedModel = strip.locator('a[aria-current="page"]');
  assert.match(
    await selectedModel.getAttribute("href"),
    /id=pbr_gladelig_blue_mug/,
  );
  await download("Download GGG", "pbr_gladelig_blue_mug.ggg");
  const mugCount = await strip.locator("a").count();
  await link("Compare models", page.locator(".object-picker")).click();
  const sameType = page.getByLabel("Mug models only");
  await sameType.waitFor();
  assert(await sameType.isChecked());
  const alternatives = page.locator(".choose-row button");
  assert.equal(await alternatives.count(), mugCount - 1);
  await sameType.uncheck();
  assert((await alternatives.count()) > mugCount);
  await sameType.check();
  await page.getByLabel("Search comparison models").fill("dinera");
  await alternatives.first().click();
  await page.locator('.drawing[data-status="ready"]').waitFor();
  assert.equal(await page.locator(".compare-titles h2").count(), 2);
  assert.equal(
    await page.locator(".comparison-data dt").getByText("Grip span").count(),
    2,
  );
  await page.locator(".compare-page a.back").click();
  await ready("pbr_gladelig_blue_mug");
  await noOverflow();
  await link("View in kitchen").click();
  const placed = page.locator(".stock-panel[open]");
  const cup = placed.getByRole("combobox").nth(1);
  await placed.waitFor({ timeout: 45000 });
  assert.equal(await cup.inputValue(), "pbr_gladelig_blue_mug");
  const model = placed.getByRole("link", { name: "View in Models" });
  assert.equal(await model.getAttribute("href"), "/?id=pbr_gladelig_blue_mug");
  await button("Next mug variant").click({ timeout: 45000 });
  const changed = await cup.inputValue();
  assert.notEqual(changed, "pbr_gladelig_blue_mug");
  assert.equal(await model.getAttribute("href"), "/?id=" + changed);
  await button("Restore item").click({ timeout: 45000 });
  assert.equal(await cup.inputValue(), "cortado_mug");
  const example =
    "/kitchens/?seed=706812&template=townhouse_bar&size=standard&stock=breakfast&density=everyday&household=87&placement=19&slot=cortado_mug&maxGrip=85&maxMass=500";
  await page.goto(origin + example);
  const variants = page.locator(".produce-panel");
  const variant = variants.locator(".produce-choice select");
  const kitchenReady = () =>
    page
      .locator(".kitchen-stage [role=status]")
      .waitFor({ state: "hidden", timeout: 45000 });
  await variants.waitFor({ timeout: 45000 });
  await kitchenReady();
  assert.equal(await variant.locator("option").count(), 8);
  await variants.locator("summary").click();
  const approach = field("Pad approach", variants);
  await approach.selectOption("1");
  await page.waitForURL((url) => url.searchParams.get("padPath") === "1");
  assert.deepEqual(
    await variant
      .locator("option")
      .evaluateAll((rows) => rows.map((row) => row.value)),
    ["cortado_mug", "pbr_camping_mug", "pbr_batikbotia_mug"],
  );
  await approach.selectOption("");
  await page.waitForURL((url) => !url.searchParams.has("padPath"));
  assert.equal(await variant.locator("option").count(), 8);
  await variants.locator("[name=variants]").fill("17");
  await button("Apply seed").click();
  await kitchenReady();
  const savedKitchen = async () =>
    JSON.parse(await download("Save recipe", "kitchen_706812.json"));
  const limited = await savedKitchen();
  assert.equal(limited.swaps.cortado_mug, "pbr_skuggstubb_mug");
  assert.equal(limited.produce.tomato, "roma");
  assert(!("editor" in limited));
  await button("Pin variant").click();
  await kitchenReady();
  await page.reload();
  await variants.waitFor({ timeout: 45000 });
  await kitchenReady();
  assert.equal(await variant.locator("option").count(), 8);
  assert.equal(
    await button("Pinned", variants).getAttribute("aria-pressed"),
    "true",
  );
  assert.deepEqual(await savedKitchen(), limited);
  await variants.locator(".kitchen-fields select").selectOption("tomato");
  await variants.locator("summary").click();
  await variants.getByLabel("Vary").selectOption("selected");
  const required = variants.getByLabel("Required action");
  await required.selectOption("peel");
  assert(await variant.isDisabled());
  assert(await button("Shuffle variants").isDisabled());
  await required.selectOption("grasp");
  assert.equal(new URL(page.url()).searchParams.get("interaction"), "grasp");
  assert(await variant.isEnabled());
  await button("Shuffle variants").click();
  await kitchenReady();
  assert.deepEqual(await savedKitchen(), {
    ...limited,
    produce: { ...limited.produce, tomato: "vine" },
  });
  await variants.getByRole("button", { name: "Find in kitchen" }).click();
  const quick = page.locator(".scene-variant");
  await button("Dismiss selection", quick).click();
  await page.locator(".kitchen-stage canvas").click();
  assert.equal(await quick.locator("select").inputValue(), "vine");
  // A stale file must leave the previous recipe visible and editable.
  const beforeSwap = page.url();
  await page.route(
    "**/produce/salad.glb*",
    (route) => route.fulfill({ body: readFileSync("out/produce/vine.glb") }),
    { times: 1 },
  );
  await button("Next variant", quick).click();
  await page.locator(".kitchen-retry").waitFor();
  assert.equal(page.url(), beforeSwap);
  assert(await variant.isEnabled());
  assert.equal(await variant.inputValue(), "vine");
  assert.equal((await savedKitchen()).produce.tomato, "vine");
  await button("Retry").click();
  await page.locator(".kitchen-retry").waitFor({ state: "hidden" });
  await kitchenReady();
  assert.equal(await page.locator(".kitchen-retry").count(), 0);
  assert.equal(await variant.inputValue(), "salad");
  assert.deepEqual(await savedKitchen(), {
    ...limited,
    produce: { ...limited.produce, tomato: "salad" },
  });
  await button("Dismiss selection", quick).click();
  await noOverflow();
  await view("sponge");
  assert.equal(await strip.locator("a").count(), 3);
  await strip.locator('a[href*="id=scan_big_o_sponges"]').click();
  await ready("scan_big_o_sponges_assorted_cellulose_12_pack");
  assert.match(await selectedModel.innerText(), /Big O/);
  await download(
    "Download GLB",
    "scan_big_o_sponges_assorted_cellulose_12_pack.glb",
  );
  await audit("object-picker");
  await view("refrigerator");
  assert.equal(await button("Drop test").count(), 0);
  const closed = await frame();
  const original = await download("Download GLB", "refrigerator.glb");
  await range("Door").press("End");
  assert.match(await range("Door").getAttribute("aria-valuetext"), /^84\.8°/);
  assert.notEqual(await frame(), closed);
  await shoot("hinge");
  assert.deepEqual(
    await download("Download GLB", "refrigerator.glb"),
    original,
  );
  await button("Reset").click();
  assert.equal(await range("Door").inputValue(), "0");
  await page.getByText("Joint physics", { exact: true }).click();
  await role("spinbutton", "Torque (N·m)").fill("1");
  await button("+ Pulse").click();
  const speed = page.locator('[aria-label="Joint telemetry"]');
  await speed.filter({ hasText: "2.00 s" }).waitFor();
  assert.equal(await range("Door").inputValue(), "5");
  assert.notEqual(await frame(), closed);
  await audit("joint physics");
  await button("− Pulse").click();
  await button("Reset").click();
  await page.waitForTimeout(250);
  assert.equal(await range("Door").inputValue(), "0");
  assert.equal(await speed.textContent(), "");
  await view("freezer_bay");
  await range("Left").press("End");
  assert.equal(await range("Right").inputValue(), "0");
  await view("cnc_mill");
  await range("Feed").press("End");
  assert.equal(await range("Feed").getAttribute("aria-valuetext"), "45 mm");
  await button("Wireframe").click();
  await button("Ground grid").click();
  await button("Expand viewer").click();
  await button("Exit expanded view").waitFor();
  await shoot("wire");
  await page.keyboard.press("Escape");
  await button("Expand viewer").waitFor();
  const canvas = page.locator('canvas[aria-label^="Interactive 3D view"]');
  await canvas.press("ArrowLeft");
  await button("Zoom in").click();
  await button("Zoom out").click();
  await button("Fit view").click();
  await view("parallel_gripper");
  await range("Paired jaws").press("End");
  await shoot("gripper");
  console.log(
    "Joint travel, read-only rest poses, keyboard, wireframe and expanded viewer passed",
  );
  await link("Environments").click();
  await link("Open Neighborhood market").waitFor();
  const replayLinks = page.locator('a[href="/kitchens/tasks/"]');
  assert.equal(await replayLinks.count(), 0);
  const cover = page.locator(".card img").first();
  assert.deepEqual(
    await cover.evaluate(async (i) => {
      await i.decode();
      return [i.naturalWidth, i.naturalHeight];
    }),
    [864, 576],
  );
  await shoot("environments");
  await link("Page 2").click();
  const kitchens = page.locator('[data-kind="kitchen"]');
  await kitchens.first().waitFor();
  assert.equal(await kitchens.count(), 24);
  await noOverflow(page);
  await kitchens.first().getByRole("link").click();
  await page.locator(".kitchen-info").waitFor();
  assert.match(
    await page.locator(".kitchen-info").innerText(),
    /One-wall · Compact/,
  );
  assert.equal(await replayLinks.count(), 0);
  const cameras = page.locator(".camera-panel");
  async function checkGrid(width, count = 6) {
    const images = cameras.locator(
      `.sensor-grid[aria-busy=false] canvas[width="${width}"][height="${(width * 5) / 8}"]`,
    );
    await images.nth(count - 1).waitFor();
    assert.equal(await images.count(), count);
    const [left, right] = await images.evaluateAll((els) =>
      els.map((el) => el.getBoundingClientRect().toJSON()),
    );
    assert.equal(left.top, right.top);
    assert(left.right <= right.left);
  }
  await checkGrid(960, 4);
  await field("Add robot").selectOption("mobile_panda");
  await checkGrid(960);
  await cameras.locator(".sensor-feed").filter({ hasText: "Wrist" }).click();
  await cameras.getByText("Adjust wrist camera").waitFor();
  await checkGrid(960);
  await button("VLA · 320 × 200", cameras).click();
  await checkGrid(320);
  await button("Demo · 960 × 600", cameras).click();
  await checkGrid(960);
  await button("Remove robot").click();
  await cameras
    .locator(".sensor-feed")
    .filter({ hasText: "Wrist" })
    .waitFor({ state: "detached" });
  await checkGrid(960, 4);
  assert(!new URL(page.url()).searchParams.has("robot"));
  await field("Add robot").selectOption("mobile_panda");
  await checkGrid(960);
  await button("Show cabinet and fridge contents").click();
  await noOverflow(page);
  await button("Restore doors").click();
  await button("Show route to mug").click();
  await button("Show ceiling").click();
  await button("Hide ceiling").click();
  await field("Counter setup").selectOption("breakfast");
  await field("Placement").selectOption({ value: "14" });
  await page.waitForURL((url) => url.searchParams.get("placement") === "14");
  assert.equal(new URL(page.url()).searchParams.get("stock"), "breakfast");
  await kitchenReady();
  await link("Environments").click({ timeout: 60000 });
  await kitchens.first().waitFor();
  assert.equal(new URL(page.url()).searchParams.get("page"), "2");
  await link("Page 1").click();
  await link("Open Neighborhood market").click();
  await ready("neighborhood_market");
  const list = page.locator(".instance-list");
  assert.equal(await list.locator("button").count(), 167);
  await page.getByLabel("Find an object").fill("corn flakes");
  await list
    .getByRole("button", { name: "Corn flakes 2", exact: true })
    .click();
  await button("Copy share link").click();
  const url = await page.evaluate(() => navigator.clipboard.readText());
  assert.equal(url, origin + "/?id=neighborhood_market&instance=corn_flakes_2");
  await page.goto(url);
  await ready("neighborhood_market");
  await shoot("environment");
  await audit("environment");
  await button("Isolate selection").click();
  await button("Focus selection").click();
  await shoot("isolate");
  await link("Open model").click();
  await ready("corn_flakes");
  await link("Neighborhood market").click();
  await ready("neighborhood_market");
  await page.getByLabel("Find an object").fill("rice");
  assert.equal(await page.getByLabel("Find an object").inputValue(), "rice");
  const layout = JSON.parse(
    await download("Download layout JSON", "neighborhood_market.json"),
  );
  assert.equal(layout.instances.length, 167);
  const pack = unzipSync(
    await download("ZIP with all objects", "neighborhood_market.zip"),
  );
  assert.equal(Object.keys(pack).length, 98);
  await button("Clear selection").click();
  await page.getByLabel("Find an object").fill("");
  const rect = await canvas.boundingBox();
  await canvas.click({
    position: { x: rect.width * 0.32, y: rect.height * 0.58 },
  });
  await page.locator(".selection").waitFor();
  assert(new URL(page.url()).searchParams.has("instance"));
  await link("Sets").click();
  await link("Open Wooden railway").click();
  await ready("wooden_railway");
  await list.locator("button").first().click();
  await link("Open model").click();
  await ready("rail_tunnel");
  console.log(
    "Ray picking, room links, selection, isolation, navigation, layout ZIP and sets passed",
  );
  await view("home_kitchen");
  assert.equal(await field("Add robot").inputValue(), "");
  assert.equal(
    await role("group", "Room preview").getByRole("button").count(),
    4,
  );
  await field("Add robot").selectOption("mobile_panda");
  await button("Grasp pose").waitFor();
  const preview = role("group", "Room preview");
  const poses = preview.getByRole("button");
  assert.equal(await poses.count(), 9);
  for (const width of [320, 960, 1440]) {
    await page.setViewportSize({ width, height: 960 });
    const layout = await poses.evaluateAll((buttons) => ({
      rows: new Set(buttons.map((b) => b.offsetTop)).size,
      overflow: buttons
        .filter(
          (b) =>
            b.scrollWidth > b.clientWidth || b.scrollHeight > b.clientHeight,
        )
        .map((b) => b.textContent),
    }));
    assert(layout.rows >= 3, `Room previews crowded at ${width}px`);
    assert.deepEqual(layout.overflow, [], `Clipped room labels at ${width}px`);
    await noOverflow();
  }
  for (const title of [
    "Open refrigerator",
    "Open freezer",
    "Open cabinets",
    "Start",
  ]) {
    const control = button(title, preview);
    await control.click();
    assert.equal(await control.getAttribute("aria-pressed"), "true");
  }
  await view("parts_stockroom");
  await field("Add robot").selectOption("shelf_picker_robot");
  await button("Retract").waitFor();
  const initialStockroom = await frame();
  const roomLayout = await download(
    "Download layout JSON",
    "parts_stockroom.json",
  );
  await button("Retract").click();
  assert.notEqual(await frame(), initialStockroom);
  assert.deepEqual(
    await download("Download layout JSON", "parts_stockroom.json"),
    roomLayout,
  );
  await button("Start").click();
  assert.equal(await frame(), initialStockroom);
  await button("Focus Shelf picker robot in room").click();
  await button("Show whole environment").waitFor();
  assert.equal(
    new URL(page.url()).searchParams.get("instance"),
    "shelf_picker_robot",
  );
  await shoot("room-focus");
  await button("Show whole environment").click();
  await link("Open model Shelf picker robot").click();
  await ready("shelf_picker_robot");
  const rest = await frame();
  await button("Carry").click();
  assert.notEqual(await frame(), rest);
  const rig = JSON.parse(
    await download("Joint tree", "shelf_picker_robot.rig.json"),
  );
  assert.equal(rig.joints.length, 10);
  assert(rig.poses.carry);
  const urdf = await download("Robot URDF", "shelf_picker_robot.urdf");
  const robotFiles = unzipSync(
    readFileSync("out/catalog/" + version + "/robots-" + version + ".zip"),
  );
  assert.equal(
    sha256(urdf),
    sha256(robotFiles["robots/shelf_picker_robot.urdf"]),
  );
  await audit("robot");
  await shoot("robot");
  await view("turning_cell");
  await field("Add robot").selectOption("polar_loading_robot");
  await button("Seat").waitFor();
  const toggleTarget = button("Follow flanged bronze bushing");
  const roomScale = await page.locator(".ruler").textContent();
  await toggleTarget.click();
  const pickup = await frame();
  assert.notEqual(await page.locator(".ruler").textContent(), roomScale);
  await button("Seat").click();
  assert.notEqual(await frame(), pickup);
  assert.equal(await toggleTarget.getAttribute("aria-pressed"), "true");
  await shoot("turning-chuck");
  await button("Fit view").click();
  await frame();
  assert.equal(await toggleTarget.getAttribute("aria-pressed"), "false");
  assert.equal(await page.locator(".ruler").textContent(), roomScale);
  await view("precision_tweezers");
  await button("Wire").click();
  await page.mouse.move(0, 0);
  const fullTool = await frame();
  await button("Inspect grasp").click();
  assert.notEqual(await frame(), fullTool);
  await audit("grasp close-up");
  await button("Fit view").click();
  await page.mouse.move(0, 0);
  assert.equal(await frame(), fullTool);
  await page.locator(".sample-toggle input").uncheck();
  assert.equal(await button("Inspect grasp").count(), 0);
  const fitted = "cylindrical_robot_with_precision_tweezers";
  await field("Mount on arm").selectOption(fitted);
  await ready(fitted);
  await button("Wire").click();
  await button("Inspect grasp").click();
  await audit("wrist tool");
  await shoot("wrist-tool");
  const replacement = "cylindrical_robot_with_dexterous_right_hand";
  await field("Wrist tool").selectOption(replacement);
  await ready(replacement);
  await button("Pinch").click();
  await field("Finger controls").selectOption("arm");
  assert.equal(await page.locator(".sliders input").count(), 4);
  assert.equal(
    sha256(await download("Robot URDF", replacement + ".urdf")),
    sha256(robotFiles["robots/" + replacement + ".urdf"]),
  );
  await field("Mount on arm").selectOption("dexterous_right_hand");
  await ready("dexterous_right_hand");
  await view("internal_bore_gripper");
  await button("Pulley").click();
  await page.locator(".part-link").click();
  await ready("poly_v_pulley");
  await view("wheeled_humanoid");
  await button("Pinch").click();
  await field("Joint group").selectOption("left_index");
  assert.equal(await page.locator(".sliders input").count(), 4);
  assert.equal(
    await page.locator(".finger-controls output").textContent(),
    "24 mm",
  );
  await view("stage_piano");
  await button("C♯4").click();
  await field("Keyboard range").selectOption("6");
  await button("C7").click();
  assert.equal(
    await page.locator(".pressed-keys").textContent(),
    "Pressed C♯4, C7",
  );
  await audit("keyboard");
  await noOverflow();
  console.log(
    "Room previews, robot focus, articulation and robot downloads passed",
  );
  await link("Downloads").click();
  await page.locator(".archives").waitFor();
  await shoot("downloads");
  await audit("downloads");
  for (const pack of downloads) {
    const [result] = await Promise.all([
      page.waitForEvent("download", { timeout: 60000 }),
      // Chromium can drop a burst of download clicks before sending a request.
      page.locator(`.archive a[download="${pack.file}"]`).click({ delay: 155 }),
    ]).catch((cause) => {
      throw new Error("Could not start download of " + pack.file, { cause });
    });
    assert.equal(result.suggestedFilename(), pack.file);
    assert.equal(
      sha256(readFileSync(await result.path())),
      pack.sha256,
      pack.file,
    );
    await result.delete();
  }
  await link("Kitchen gripper replays").click();
  await field("Recording").selectOption("fork");
  await button("Lift").click();
  assert.match(
    await range("Playback position").getAttribute("aria-valuetext"),
    /^Lift,/,
  );
  await button("Rewind").click();
  assert.equal(await range("Playback position").inputValue(), "0");
  await page.goto(origin + "/homes/?seed=2");
  await field("Add robot").waitFor();
  assert.equal(await replayLinks.count(), 0);
  await page.goto(origin + "/?q=frenchs+mustard");
  await link("Open French's Classic Yellow Mustard").click();
  await page
    .locator("h1")
    .filter({ hasText: "French's Classic Yellow Mustard" })
    .waitFor();
  await page
    .locator(".asset-id code")
    .filter({ hasText: "mustard_squeeze_bottle" })
    .waitFor();
  assert.equal(
    new URL(await link("reference product").getAttribute("href")).hostname,
    "www.mccormick.com",
  );
  await noOverflow();
  await page.goto(origin + "/?q=Nalgene+2104-0016");
  await link("Real Products").click();
  const name =
    "Thermo Scientific Nalgene 2104-0016 Wide-Mouth HDPE Bottle 500 mL";
  await link("Open " + name).click();
  await ready("nalgene_2104_0016");
  await page
    .locator(".room-summary")
    .filter({ hasText: "44 mm bore" })
    .waitFor();
  await noOverflow();
  const beforeDrop = await frame();
  await button("Drop test").click();
  const timeline = range("Drop time");
  await button("Drop").click();
  await page.waitForFunction(
    () => Number(document.querySelector('[aria-label="Drop time"]').value) > 0,
  );
  await button("Pause").click();
  await button("Resume").waitFor();
  await timeline.press("End");
  await button("Replay").waitFor();
  const tipped = await frame();
  await button("Reset drop").click();
  assert.equal(await timeline.inputValue(), "0");
  assert.notEqual(await frame(), tipped);
  await field("Tilt").selectOption("0");
  await field("Height").selectOption("0.168");
  await field("Floor friction").selectOption("0.2");
  await field("Playback").selectOption("1");
  await button("Drop").click();
  await button("Replay").waitFor();
  assert.notEqual(await frame(), tipped);
  await audit("drop test");
  await noOverflow();
  await button("Exit drop test").click();
  assert.equal(await frame(), beforeDrop);
  const water = await newPage({ reducedMotion: "reduce" });
  for (const [id, action, final] of [
    ["ikea_40581474", "Serve", "109.375"],
    ["picardie_highball", "Pour", "225.125"],
    ["pbr_koncis_whisk", "Whisk", "41.5%"],
    ["pbr_vardagen_dough_whisk", "Mix", "14.6%"],
  ]) {
    await view(id, water);
    const archive = "/water/" + id + ".zip";
    assert.ok(!paths.includes(archive));
    const fluid = action === "Mix" ? "batter" : "water";
    await button(action + " " + fluid, water).click();
    const time = range("Replay time", water);
    assert.equal(await time.inputValue(), "0");
    assert.ok(paths.includes(archive));
    await time.press("End");
    await button("Replay from start", water).waitFor();
    assert.ok(
      (await water.locator(".water-volumes").innerText()).includes(final),
    );
    await button("Reset " + fluid + " replay", water).click();
    assert.equal(await time.inputValue(), "0");
    await noOverflow(water);
    await audit(action + " " + fluid, water);
    await water.keyboard.press("Escape");
    await time.waitFor({ state: "detached" });
    await water.setViewportSize({ width: 352, height: 758 });
  }
  await water.close();
  await view("ikea_80584512");
  await button("Lever test").click();
  const leverTime = range("Lever test time");
  assert.equal(await leverTime.inputValue(), "0");
  await button("Press & release").click();
  await page
    .locator(".tool-panel output")
    .filter({ hasText: "9.6 mm" })
    .waitFor();
  await button("Reset lever test").click();
  assert.equal(await leverTime.inputValue(), "0");
  await noOverflow();
  await audit("Lever test");
  await button("Exit lever test").click();
  await leverTime.waitFor({ state: "detached" });
  await view("ikea_80620341");
  assert.equal(await button("Lever test").count(), 0);
  for (const id of ["cheese_plane", "pbr_koncis_cheese_plane"]) {
    await view(id);
    await button("Slide test").click();
    const slideTime = range("Slide test time");
    assert.equal(await slideTime.inputValue(), "0");
    await button("Pull plane").click();
    await page
      .locator(".tool-panel output")
      .filter({ hasText: "32.0 mm · 0.00 N" })
      .waitFor();
    await button("Reset slide test").click();
    assert.equal(await slideTime.inputValue(), "0");
    await noOverflow();
    await audit("Slide test");
    await button("Exit slide test").click();
    await slideTime.waitFor({ state: "detached" });
  }
  await view("berry_strainer_165mm");
  await button("Grip test").click();
  const opening = field("Opening", page.locator(".grip-panel"));
  assert.equal(Number(await opening.inputValue()), 8.8 / 1000);
  await page
    .locator(".grip-panel")
    .getByText(/clear the mesh from above/)
    .waitFor();
  await opening.selectOption("0.085");
  await page
    .locator(".grip-panel")
    .getByText(/Checked opening.*8.8 mm/)
    .waitFor();
  await noOverflow();
  await button("Exit grip test").click();
  await view("rubber_mallet_280mm");
  await button("Grip test").click();
  const gripTime = range("Grip test time");
  await button("Lift").click();
  await page
    .locator(".grip-panel output")
    .filter({ hasText: "Holding → Released" })
    .waitFor();
  await field("Per jaw").selectOption("1");
  assert.equal(await gripTime.inputValue(), "0");
  await gripTime.press("End");
  await page
    .locator(".grip-panel output")
    .filter({ hasText: "Contact lost → Released" })
    .waitFor();
  await button("Reset grip test").click();
  assert.equal(await gripTime.inputValue(), "0");
  await noOverflow();
  await button("Exit grip test").click();
  await button("Drop test").waitFor();
  await page.goto(origin + "/?collection=products&q=ketchup");
  await link("Open Heinz Tomato Ketchup").click();
  await ready("ketchup");
  const ketchup = page.locator(
    '.model-strip a[href*="id=ketchup_squeeze_bottle"]',
  );
  const bottles = page.locator(".model-strip a");
  const browseOnly = bottles.filter({ hasText: "Catalog only" });
  assert.equal((await bottles.count()) - (await browseOnly.count()), 3);
  assert.equal(
    await browseOnly
      .locator('img[src$="/oval_ketchup_squeeze_bottle.webp"]')
      .count(),
    1,
  );
  await ketchup.click();
  await ready("ketchup_squeeze_bottle");
  assert.equal(await ketchup.getAttribute("aria-current"), "page");
  await page.goto(origin + "/?q=anvil_to_tower");
  await page.getByText("No matches", { exact: true }).waitFor();
  await link("Search Extended Models").click();
  await link("Simulation Components").click();
  await link("Open Anvil to tower").waitFor();
  await link("Parametric Assets").click();
  await page.getByRole("searchbox").fill("cabover drop side");
  await link("Open Cabover drop side").waitFor();
  await audit("collections");
  console.log(
    "Product references, package variants and collection navigation passed",
  );
  await page.goto(origin + "/");
  await link("All designs").waitFor();
  assert.equal(await link("Laboratory models (131)").count(), 0);
  assert.equal(await link("Equipment (17)").count(), 0);
  await page.goto(origin + "/?reuse=extended");
  await link("Equipment (17)").click();
  await page
    .getByRole("heading", { name: "Extended Models", exact: true })
    .waitFor();
  assert.equal(await page.locator(".lab-card").count(), 17);
  await page
    .locator(".lab-card")
    .filter({ hasText: "Quince wire cheese cutter" })
    .click();
  await ready("quince_wire_cheese_cutter");
  await range("Bow").press("End");
  await range("Fence").press("End");
  await page.locator(".room-summary").getByText("38.0 mm").waitFor();
  await page.locator(".joints .section-head .reset").click();
  assert.equal(await range("Bow").inputValue(), "0");
  assert.equal(await range("Fence").inputValue(), "0");
  await page.goto(origin + "/?reuse=extended");
  await link("Equipment previews (4)").click();
  await page
    .locator(".lab-card")
    .filter({ hasText: "Pippin bottle capper" })
    .click();
  await ready("pippin_bottle_capper");
  const clearance = page.locator(".room-summary");
  await clearance.getByText("52.0 mm").waitFor();
  await button("Raise").click();
  await clearance.getByText("0.0 mm", { exact: true }).waitFor();
  await button("Reset equipment").click();
  await clearance.getByText("52.0 mm").waitFor();
  await link("Kitchen equipment").click();
  await link("All designs (21)").click();
  await button("Working poses").click();
  await page.getByRole("searchbox").fill("fry cutter");
  await page.locator(".lab-card img[src$='-travel.webp']").waitFor();
  await page.locator(".lab-card").click();
  await ready("lotte_fry_cutter");
  await button("Push").click();
  assert.equal(await range("Feed").inputValue(), "100");
  await button("Reset equipment").click();
  assert.equal(await range("Feed").inputValue(), "0");
  await link("Kitchen equipment").click();
  assert.equal(await page.locator(".lab-card").count(), 1);
  await page.goto(origin + "/?reuse=extended");
  await link("Laboratory models (131)").click();
  await page
    .getByRole("heading", { name: "Extended Models", exact: true })
    .waitFor();
  await page
    .getByRole("heading", { name: "Laboratory models", exact: true })
    .waitFor();
  assert.equal(await page.locator(".lab-card").count(), 131);
  await field("Laboratory category").selectOption("Manipulation");
  await page.getByRole("searchbox").fill("team_lift");
  await page
    .locator(".lab-card")
    .filter({ hasText: "Cooperative lift" })
    .click();
  const replay = page.frameLocator("iframe.lab-replay");
  await replay.getByText("Offline replay", { exact: true }).waitFor();
  const replayTimeline = replay.getByRole("slider", {
    name: "Frame",
    exact: true,
  });
  await replayTimeline.press("End");
  assert.equal(await replayTimeline.inputValue(), "20");
  await replayTimeline.press("Home");
  assert.equal(await replayTimeline.inputValue(), "0");
  await noOverflow();
  await link("Laboratory models").click();
  assert.equal(await field("Laboratory category").inputValue(), "Manipulation");
  assert.equal(await page.getByRole("searchbox").inputValue(), "team_lift");
  assert.equal(await page.locator(".lab-card").count(), 1);
  await page.goto(origin + "/?id=nonexistent");
  await page.getByText("Asset not found").waitFor();
  await link("Browse models").click();
  await link("Open Warehouse forklift").waitFor();
  await noOverflow();
  console.log(
    `All ${downloads.length} archive downloads and the unknown-ID recovery link passed`,
  );
  const phone = await newPage({
    viewport: { width: 390, height: 844 },
    isMobile: true,
    hasTouch: true,
  });
  await phone.goto(origin);
  await link("Open Warehouse forklift", phone).waitFor();
  await shoot("phone", phone);
  await audit("phone", phone);
  await noOverflow(phone);
  await field("Category", phone).selectOption("vehicles");
  await link("Open Warehouse forklift", phone).tap();
  await ready("warehouse_forklift", phone);
  await link("Compare sizes", phone).tap();
  await phone.getByLabel("Search comparison models").fill("yard_forklift");
  await phone.getByRole("button", { name: /^Choose Yard forklift/ }).tap();
  await phone.locator('.drawing[data-status="ready"]').waitFor();
  await noOverflow(phone);
  await shoot("comparison-phone", phone);
  await phone.locator(".back").tap();
  await ready("warehouse_forklift", phone);
  await button("Ground grid", phone).tap();
  await shoot("phone-viewer", phone);
  await audit("phone-viewer", phone);
  await noOverflow(phone);
  await link("Environments", phone).tap();
  await link("Open Studio apartment", phone).tap();
  await ready("studio_apartment", phone);
  await phone.locator(".instance-list button").first().tap();
  await link("Open model", phone).waitFor();
  await noOverflow(phone);
  await phone.setViewportSize({ width: 320, height: 680 });
  await link("Downloads", phone).tap();
  await phone.locator(".archive").first().waitFor();
  await noOverflow(phone);
  const fallback = await newPage();
  await fallback.addInitScript(() => {
    const get = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, ...args) {
      return type === "webgl2" ? null : get.call(this, type, ...args);
    };
  });
  await fallback.goto(origin + "/?id=corn_flakes");
  await fallback.locator('[data-status="fallback"]').waitFor();
  assert.deepEqual(
    await download("Download GGG", "corn_flakes.ggg", fallback),
    Buffer.from(corn.native, "base64"),
  );
  assert.deepEqual(errors, []);
  console.log(
    "Mobile touch navigation, WebGL fallback and offline-only network audit passed",
  );
} catch (error) {
  console.error("Last desktop URL", page.url(), errors);
  await shoot("failure").catch(() => {});
  throw error;
} finally {
  await browser.close();
  server.close();
}
