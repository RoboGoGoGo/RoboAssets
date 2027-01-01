import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { releaseObject, studioLight } from "./lighting.ts";
import { applyFinishes } from "./finishes.ts";
import { loadWater, type WaterReplay } from "./water.ts";
import { waterSurface } from "./waterSurface.ts";

export async function createWaterView(
  canvas: HTMLCanvasElement,
  name: string,
  mesh: Uint8Array,
  signal: AbortSignal,
  change: (frame: number, playing: boolean) => void,
) {
  const data = await loadWater(name, mesh, signal);
  signal.throwIfAborted();
  const scene = new T.Scene();
  const world = new T.Group();
  const scale = 4.5;
  world.scale.setScalar(scale);
  // The simulation is Z-up. Each glTF file already uses Y-up.
  world.rotation.x = -Math.PI / 2;
  scene.add(world);
  signal.addEventListener("abort", () => releaseObject(scene), { once: true });
  const actors: T.Group[] = [];
  const loader = new GLTFLoader();
  for (const bytes of data.models) {
    const root = (await loader.parseAsync(new Uint8Array(bytes).buffer, ""))
      .scene;
    if (signal.aborted) {
      releaseObject(root);
      signal.throwIfAborted();
    }
    root.rotation.x = Math.PI / 2;
    applyFinishes(root, {});
    root.traverse((o) => {
      if (o instanceof T.Mesh) {
        o.castShadow = !o.material.transparent;
        o.receiveShadow = true;
      }
    });
    const actor = new T.Group();
    actor.add(root);
    actor.matrixAutoUpdate = false;
    world.add(actor);
    actors.push(actor);
  }
  const surface = waterSurface(data);
  const water = new T.Mesh(
    surface.geometry,
    new T.MeshPhysicalMaterial({
      color: data.changedSides ? 0xffffff : 0x7cd2ec,
      vertexColors: !!data.changedSides,
      roughness: data.fluid === "batter" ? 0.36 : 0.105,
      transmission:
        data.fluid === "batter" ? 0 : data.changedSides ? 0.33 : 0.53,
      thickness: 0.028,
      ior: 1.333,
      envMapIntensity: data.fluid === "batter" ? 0.88 : 1.42,
    }),
  );
  water.frustumCulled = false;
  water.receiveShadow = true;
  world.add(water);
  const floor = new T.Mesh(
    new T.PlaneGeometry(50, 50),
    new T.MeshStandardMaterial({
      color: 0xd5dbe1,
      roughness: 0.83,
    }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.001;
  floor.receiveShadow = true;
  scene.add(floor);
  scene.background = new T.Color(0xf2f4f7);
  const renderer = new T.WebGLRenderer({ canvas, antialias: true });
  signal.addEventListener("abort", () => renderer.dispose(), { once: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const light = studioLight(scene, renderer, 1024);
  signal.addEventListener("abort", () => light.dispose(), { once: true });
  const camera = new T.PerspectiveCamera(32, 1, 0.02, 60);
  const controls = new OrbitControls(camera, canvas);
  controls.minDistance = 0.55;
  controls.maxDistance = 18;
  controls.maxPolarAngle = Math.PI * 0.492;
  function fit() {
    frameWater(camera, controls.target, data.held, scale);
    controls.update();
    render();
  }
  function render() {
    renderer.render(scene, camera);
  }
  let now = -1,
    running = false,
    request = 0;
  function paint(i: number) {
    if (now === i) return;
    now = i;
    for (const [j, o] of actors.entries()) {
      const m = data.poses[i][j];
      o.matrix.fromArray([...m, 0, 0, 0, 1]).transpose();
      o.matrixWorldNeedsUpdate = true;
    }
    surface.update(i);
    render();
    change(now, running);
  }
  function pause() {
    cancelAnimationFrame(request);
    running = false;
    change(now, false);
  }
  function seek(i: number) {
    pause();
    paint(i);
  }
  function play() {
    if (running) return;
    running = true;
    if (now === data.frames - 1) paint(0);
    else change(now, true);
    const start = performance.now(),
      offset = now;
    function next() {
      if (signal.aborted) return;
      const elapsed = (performance.now() - start) / 1000;
      const i = offset + Math.floor((elapsed * 0.5) / data.step);
      if (i >= data.frames - 1) {
        paint(data.frames - 1);
        pause();
      } else {
        paint(i);
        request = requestAnimationFrame(next);
      }
    }
    next();
  }
  function resize() {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    const old = camera.aspect;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
    if (Math.abs(old - camera.aspect) > 0.04 || now < 0) fit();
    else render();
  }
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  signal.addEventListener(
    "abort",
    () => {
      cancelAnimationFrame(request);
      observer.disconnect();
      controls.dispose();
    },
    { once: true },
  );
  resize();
  paint(0);
  controls.addEventListener("change", render);
  return { data, play, pause, seek, fit };
}

export type WaterController = Awaited<ReturnType<typeof createWaterView>>;

// Fit the entire swept path with a fixed camera, including the hanging loop
// at peak lift. The target and frame size are in metres in Three's Y-up space.
export function frameWater(
  camera: T.PerspectiveCamera,
  target: T.Vector3,
  held: WaterReplay["held"],
  scale: number,
) {
  const tool = held === "ladle";
  const whisk = held === "whisk";
  target
    .fromArray(
      whisk
        ? [0.004, 0.193, -0.054]
        : tool
          ? [0.028, 0.193, -0.058]
          : [-0.044, 0.144, -0.014],
    )
    .multiplyScalar(scale);
  const size = whisk
    ? Math.max(0.454, 0.273 / camera.aspect)
    : tool
      ? Math.max(0.554, 0.528 / camera.aspect)
      : Math.max(0.354, 0.36 / camera.aspect);
  camera.position
    .set(whisk ? -0.23 : tool ? -0.4 : 0.18, whisk ? 1.89 : 0.86, 1.55)
    .setLength(
      (size * scale) / (2 * Math.tan(T.MathUtils.degToRad(camera.fov / 2))),
    )
    .add(target);
  camera.lookAt(target);
}
