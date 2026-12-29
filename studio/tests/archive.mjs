import assert from "node:assert/strict";
import { launchBrowser } from "../scripts/chromium.mjs";
const browser = await launchBrowser();
try {
  const origin = process.env.STUDIO_ORIGIN ?? "http://127.0.0.1:3019";
  const page = await browser.newPage({
    viewport: { width: 1440, height: 920 },
  });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const main = page.getByRole("navigation", { name: "Main", exact: true });
  const nav = page.getByRole("navigation", { name: "Extended model filters" });
  const link = (name) => nav.getByRole("link", { name, exact: true });
  const capture = async (id) => {
    if (process.env.ARCHIVE_SHOTS)
      await page.screenshot({
        path: process.env.ARCHIVE_SHOTS + "/" + id + ".png",
      });
  };
  await page.goto(origin);
  await main.getByRole("link", { name: "Models", exact: true }).waitFor();
  assert.deepEqual(await main.getByRole("link").allTextContents(), [
    "Models",
    "Extended Models",
    "Environments",
    "Sets",
    "Downloads",
  ]);
  await main.getByText("Extended Models", { exact: true }).click();
  await link(/^All extended models (15,759|19,531)$/).waitFor();
  assert.equal(await page.locator("h1").innerText(), "Extended Models");
  await page.waitForTimeout(600);
  await capture("archive");
  await link("Everyday props 2,025").click();
  await page.locator(".card h3 a").first().click();
  await page
    .getByRole("link", { name: "Download this pack of 45 props" })
    .waitFor();
  await main.getByText("Extended Models", { exact: true }).click();
  await link("Construction parts 2,400").click();
  await page.getByRole("searchbox").fill("ldraw_6572");
  await page.locator(".card h3 a").first().click();
  await page
    .getByRole("link", { name: "Download this pack of 200 parts" })
    .waitFor();
  await main.getByText("Extended Models", { exact: true }).click();
  await link("Furniture with props 401").click();
  await page.getByRole("searchbox").fill("bouquet_supply_floral_counter");
  await page.locator(".card h3 a").first().click();
  await page
    .locator(".review-note h2")
    .filter({ hasText: "Furniture with props" })
    .waitFor();
  await main.getByText("Extended Models", { exact: true }).click();
  await link("Grasp points 115").click();
  await page.getByRole("searchbox").fill("prop_brass_diya_lantern");
  await page.locator(".card h3 a").first().click();
  const note = page.locator(".review-note");
  await note.getByText(/58.949 mm/).waitFor();
  await page.locator(".back").click();
  assert.equal(
    await page.getByRole("searchbox").inputValue(),
    "prop_brass_diya_lantern",
  );
  assert.equal(
    await link("Grasp points 1").getAttribute("aria-current"),
    "page",
  );
  await page.getByRole("button", { name: "Clear search", exact: true }).click();
  await link("Geometry & product 123").click();
  await page.getByRole("searchbox").fill("aftercare_tube_44mm");
  await page.locator(".card h3 a").first().click();
  await note.getByText(/Geometry & product/).waitFor();
  await page.waitForTimeout(900);
  await capture("review");
  await note.getByText("Compare dimensions").click();
  await page.locator(".compare-page").waitFor();
  await page.goBack();
  await note.waitFor();
  await main.getByText("Extended Models", { exact: true }).click();
  await link("Similar previews 43").click();
  await page.locator(".card h3 a").first().click();
  await note.getByText(/silhouette overlap/).waitFor();
  assert.equal(await note.locator("img").count(), 2);
  await page.locator(".back").click();
  for (const width of [930, 820, 781, 390, 360, 320]) {
    await page.setViewportSize({ width, height: 850 });
    await page.waitForTimeout(200);
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      String(width),
    );
    if (width === 390) await capture("mobile");
  }
  await main.getByText("Models", { exact: true }).click();
  await page
    .getByRole("heading", { name: "Asset library", exact: true })
    .waitFor();
  assert.match(
    await page.locator(".result-head p").textContent(),
    /9,463 active entries/,
  );
  assert.equal(await nav.count(), 0);
  assert.deepEqual(errors, []);
  console.log(
    "Extended Models search, reasons, evidence, comparison, return and mobile layouts passed",
  );
} finally {
  await browser.close();
}
