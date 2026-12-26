import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { unzipSync, strFromU8 } from "fflate";
import { Matrix4, Vector3 } from "three";
import { launchBrowser } from "../scripts/chromium.mjs";

const browser = await launchBrowser();
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 940 },
    acceptDownloads: true,
  });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const button = (name) => page.getByRole("button", { name, exact: true });
  async function visit(id) {
    await page.goto(
      (process.env.STUDIO_ORIGIN ?? "http://127.0.0.1:3019") + "/?id=" + id,
    );
    await page
      .locator('.viewport[data-status="ready"]')
      .waitFor({ timeout: 60000 });
  }
  async function download(name) {
    const pending = page.waitForEvent("download");
    await button(name).click();
    return readFileSync(await (await pending).path());
  }
  async function visual(expected) {
    const bytes = await download("Save posed GLB");
    assert.equal(bytes.readUInt32LE(0), 0x46546c67);
    assert.equal(bytes.readUInt32LE(8), bytes.length);
    const doc = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    for (const name of expected)
      assert(
        doc.nodes.some((n) => n.name === name),
        name,
      );
    return doc;
  }
  await visit("microwave");
  const panel = page.locator(".device-panel");
  await page.getByLabel("Task instruction").fill("Start a ten-second cycle");
  await button("Capture before").click();
  const snapshot = unzipSync(await download("Save image and state"));
  const { camera } = JSON.parse(strFromU8(snapshot["observation.json"]));
  const matrix = new Matrix4()
    .fromArray(camera.projection)
    .multiply(new Matrix4().fromArray(camera.view))
    .multiply(new Matrix4().fromArray(camera.model));
  // Microwave key 1 in the visual's original metre frame. This exercises
  // ray casting, the visible legend and the same event path as a user click.
  const point = new Vector3(0.176, 0.204, 0.204).applyMatrix4(matrix);
  const canvas = page.locator(".stage canvas").first();
  await canvas.scrollIntoViewIfNeeded();
  const box = await canvas.boundingBox();
  await page.mouse.click(
    box.x + (box.width * (1 + point.x)) / 2,
    box.y + (box.height * (1 - point.y)) / 2,
  );
  assert.equal(await panel.locator("output").textContent(), "00:01");
  await button("0").click();
  await panel.getByRole("button", { name: "Start", exact: true }).click();
  const pair = unzipSync(await download("Save after and download pair"));
  const record = JSON.parse(strFromU8(pair["transition.json"]));
  assert.equal(record.instruction, "Start a ten-second cycle");
  assert.equal(record.before.state.running, false);
  assert.equal(record.after.state.running, true);
  assert.deepEqual(
    record.actions.map((a) => a.key),
    ["1", "0", "Start"],
  );
  assert.equal(record.actions[0].part, "key_0");
  assert.equal(record.actions[0].source, "mesh");
  assert.notDeepEqual(pair["before.png"], pair["after.png"]);
  for (const side of ["before", "after"]) {
    const png = Buffer.from(pair[side + ".png"]);
    assert.equal(png.readUInt32BE(16), record[side].camera.width);
    assert.equal(png.readUInt32BE(20), record[side].camera.height);
  }
  await button("Reset device").click();
  assert.equal(await panel.locator("output").textContent(), "00:00");
  await visit("bench_blender");
  await button("Blend").click();
  const blender = await visual(["vessel", "handle_mount_0.311"]);
  assert(!blender.nodes.some((n) => n.name === "wall0"));
  const lid = page.getByRole("slider", { name: "Lid", exact: true });
  await lid.focus();
  await lid.press("End");
  await panel.getByText("Interlock stopped cycle").waitFor();
  assert.equal(await panel.locator("output").textContent(), "OFF");
  await visit("espresso_machine");
  await button("Pull shot").click();
  await visual(["demitasse", "pour_0.016"]);
  await visit("casio_dh12");
  for (const key of ["7", "*", "8", "="]) await button(key).click();
  assert.equal(await panel.locator("output").textContent(), "56");
  await visit("pbr_satechi_slim_wireless_keypad");
  for (const key of ["7", "5"]) await button(key).click();
  assert.equal(await panel.locator("output").textContent(), "75");
  await visit("dresser");
  const drawer = page.getByRole("slider", { name: "Drawer 3", exact: true });
  const saved = unzipSync(await download("Save image and state"));
  const view = JSON.parse(strFromU8(saved["observation.json"])).camera;
  const pull = new Vector3(0, 0.790375, 0.283)
    .applyMatrix4(new Matrix4().fromArray(view.model))
    .applyMatrix4(new Matrix4().fromArray(view.view))
    .applyMatrix4(new Matrix4().fromArray(view.projection));
  await canvas.scrollIntoViewIfNeeded();
  const rect = await canvas.boundingBox();
  await page.mouse.click(
    rect.x + ((1 + pull.x) * rect.width) / 2,
    rect.y + ((1 - pull.y) * rect.height) / 2,
  );
  const endpoint = async (value) =>
    page.waitForFunction(
      ([el, v]) => el.value === v,
      [await drawer.elementHandle(), value],
      { timeout: 5000 },
    );
  await endpoint("100");
  await button("Close Drawer 3").click();
  await endpoint("0");
  await button("Open Drawer 3").click();
  await button("Stop motion").click();
  const stopped = await drawer.inputValue();
  await page.waitForTimeout(780);
  assert.equal(await drawer.inputValue(), stopped);
  await page.locator(".joints .reset").click();
  await endpoint("0");
  await visit("can");
  assert.equal(await panel.count(), 0);
  await visual([]);
  assert.deepEqual(errors, []);
  console.log(
    "Mesh input, transition data, interlock, key layouts and posed GLB exports passed.",
  );
} finally {
  await browser.close();
}
