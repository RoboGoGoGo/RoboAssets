import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import type { Asset } from "./assets";
import { releaseObject, stageObject, studioLight } from "./lighting";
import type { Drawing } from "./scale";

// One renderer serves all columns. Keep the same pixels per millimetre even
// though stageObject normalizes each mesh for lighting and depth precision.
export async function elevations(
  canvas: HTMLCanvasElement,
  assets: Asset[],
  signal: AbortSignal,
) {
  const context = canvas.getContext("webgl2", { alpha: true, antialias: true });
  if (!context) throw new Error("WebGL 2 unavailable");
  const loader = new GLTFLoader();
  const objects = await Promise.all(
    assets.map(async (asset) => {
      const { scene } = await loader.parseAsync(
        new Uint8Array(asset.glb).buffer,
        "",
      );
      return stageObject(scene, asset.patterns);
    }),
  );
  if (signal.aborted) {
    for (const object of objects) releaseObject(object.group);
    signal.throwIfAborted();
  }
  const renderer = new T.WebGLRenderer({
    canvas,
    context,
    alpha: true,
    antialias: true,
  });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
  renderer.autoClear = false;
  const scene = new T.Scene();
  const light = studioLight(scene, renderer, 1024);
  const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 16);
  signal.addEventListener(
    "abort",
    () => {
      for (const { group } of objects) releaseObject(group);
      light.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
    { once: true },
  );
  return function render(d: Drawing) {
    if (signal.aborted) return;
    const { plane, column, width, height, baseline, pixelsPerMM } = d;
    renderer.setSize(width, height, false);
    renderer.clear();
    camera.up.set(0, plane === "top" ? 0 : 1, plane === "top" ? -1 : 0);
    camera.position.set(
      plane === "side" ? 6 : 0,
      plane === "top" ? 6 : 0,
      plane === "front" ? 6 : 0,
    );
    camera.lookAt(0, 0, 0);
    renderer.setScissorTest(true);
    objects.forEach(({ group, scale, extent }, index) => {
      const units = scale / (1000 * pixelsPerMM);
      camera.left = (-column * units) / 2;
      camera.right = (column * units) / 2;
      camera.bottom =
        (-(plane === "top" ? extent.z : extent.y) * scale) / 2 -
        baseline * units;
      camera.top = camera.bottom + height * units;
      camera.updateProjectionMatrix();
      renderer.setViewport(column * index, 0, column, height);
      renderer.setScissor(column * index, 0, column, height);
      scene.add(group);
      renderer.render(scene, camera);
      group.removeFromParent();
    });
    renderer.setScissorTest(false);
  };
}
