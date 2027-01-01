// Exercise the browser's catalog resolver in offline room and camera checks.
import { readFileSync } from "node:fs";
import { catalogLoader } from "../src/kitchenView.ts";

export const localModel = catalogLoader(async (url) => {
  const path = new URL(url, "http://localhost").pathname;
  return new Response(readFileSync("public" + path));
});
