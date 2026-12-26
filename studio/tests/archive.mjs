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
  const nav = page.getByRole("navigation", { name: "Archive reason" });
  const link = (name) => nav.getByRole("link", { name, exact: true });
  const capture = async (id) => {
    if (process.env.ARCHIVE_SHOTS)
      await page.screenshot({
        path: process.env.ARCHIVE_SHOTS + "/" + id + ".png",
      });
  };
  await page.goto(origin);
  await main.getByText("Archive", { exact: true }).click();
  await link("All archived 13,161").waitFor();
  assert.equal(await page.locator("h1").innerText(), "Archive");
  await page.waitForTimeout(600);
  await capture("archive");
  await link("Furniture with props 401").click();
  await page.getByRole("searchbox").fill("bouquet_supply_floral_counter");
  await page.locator(".card h3 a").first().click();
  await page
    .locator(".archive-note h2")
    .filter({ hasText: "Furniture with props" })
    .waitFor();
  await main.getByText("Archive", { exact: true }).click();
  await link("Grasp points 800").click();
  await page.getByRole("searchbox").fill("pbr_serving_tongs");
  await page.locator(".card h3 a").first().click();
  const note = page.locator(".archive-note");
  await note.getByText(/15.639 mm/).waitFor();
  await page.locator(".back").click();
  assert.equal(
    await page.getByRole("searchbox").inputValue(),
    "pbr_serving_tongs",
  );
  assert.equal(
    await link("Grasp points 1").getAttribute("aria-current"),
    "page",
  );
  await page.getByRole("button", { name: "Clear search", exact: true }).click();
  await link("Geometry & product 1,252").click();
  await page.getByRole("searchbox").fill("pbr_dash_pizza_griddle");
  await page.locator(".card h3 a").first().click();
  await note.getByText(/Clamshell pizza maker/).waitFor();
  await page.waitForTimeout(900);
  await capture("review");
  await note.getByText("Compare dimensions").click();
  await page.locator(".compare-page").waitFor();
  await page.goBack();
  await note.waitFor();
  await main.getByText("Archive", { exact: true }).click();
  await link("Similar previews 68").click();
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
    /7,545 active designs/,
  );
  assert.equal(await nav.count(), 0);
  assert.deepEqual(errors, []);
  console.log(
    "Archive search, reasons, evidence, comparison, return and mobile layouts passed",
  );
} finally {
  await browser.close();
}
