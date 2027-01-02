import { tongsTest, loadTongs, loadTomato, type TongsRun } from "./tongsTest";
import { cleanerTest, loadCleaner } from "./cleanerTest";
import { wheelTest } from "./wheelTest";
import { pressTest } from "./pressTest";
import { loadSqueeze, squeezeTest } from "./squeezeTest";
import { peelTest } from "./peelTest";
import { produce } from "./produce";
import { toolTest } from "./toolTests";
import { slideTest } from "./slideTest";
import { observe } from "./observation";
import { bindDevice } from "../../browser/devices.ts";
import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { createAssembly, type Pose } from "./assembly";
import { dropProxy, loadSpecimen, type Asset } from "./assets";
import { isRoadVehicle, type Item } from "./catalog";
import type { GripTarget, GripSettings, GripFrame } from "./grip";
import { gripPads } from "./gripPads";
import type { DropFrame } from "./drop";
import { vector } from "./geometry";
import { catalogOnly, objectType } from "./objectTypes";
import { createDrive } from "./vehicle";
import { contactShadow } from "./ground";
import { overview, releaseObject, studioLight } from "./lighting";

export type Settings = Pose & {
  driving?: boolean;
  dropping?: boolean;
  gripping?: boolean;
  grid: boolean;
  points: boolean;
  rotate: boolean;
  follow?: boolean;
};
export type CameraView =
  "overview" | "front" | "back" | "top" | "bottom" | "left" | "right";
export type Viewer = Awaited<ReturnType<typeof createViewer>>;

function niceUnit(value: number) {
  const power = 10 ** Math.floor(Math.log10(value));
  return power * (value / power >= 5 ? 5 : value / power >= 2 ? 2 : 1);
}
function metric(m: number) {
  return m >= 1 ? m + " m" : Number((m * 1000).toPrecision(5)) + " mm";
}
export async function createViewer(
  canvas: HTMLCanvasElement,
  markers: HTMLDivElement,
  ruler: HTMLDivElement,
  item: Item,
  asset: Asset,
  select: (name: string) => void,
  signal: AbortSignal,
) {
  const context = canvas.getContext("webgl2", { alpha: true, antialias: true });
  if (!context) throw new Error("WebGL 2 unavailable");
  const { scene: root } = await new GLTFLoader().parseAsync(
    new Uint8Array(asset.glb).buffer,
    "",
  );
  if (signal.aborted) {
    releaseObject(root);
    signal.throwIfAborted();
  }
  const assembly = createAssembly(
    asset,
    root,
    item.kind === "model" && asset.model
      ? bindDevice(item, asset.model)
      : undefined,
  );
  const peeling = peelTest(item.name, asset.model);
  const cleaning = cleanerTest(item.name, asset.model);
  const rolling = wheelTest(item.name, asset.model);
  const pressing = pressTest(item.name, asset.model);
  const squeezing = squeezeTest(item.name, asset.model);
  const tongs = tongsTest(item.name, asset.model);
  let recordings: Map<string, TongsRun> | undefined;
  let run: TongsRun | undefined;
  let prepared = false;
  const { group, extent, bounds, selectedBounds, scale, names } = assembly;
  const renderer = new T.WebGLRenderer({
    canvas,
    context,
    antialias: true,
    alpha: true,
  });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
  const scene = new T.Scene();
  const studio = studioLight(scene, renderer, 1024);
  const shadow = contactShadow(renderer, scene);
  renderer.shadowMap.autoUpdate = false;
  const gridStep = niceUnit(0.23 / scale);
  const grid = new T.GridHelper(gridStep * scale * 64, 64, 0x8d989e, 0xb5bec6);
  grid.material.transparent = true;
  grid.material.opacity = 0.55;
  grid.material.depthWrite = false;
  grid.position.y = assembly.base - 0.002;
  const outline = new T.Box3Helper(new T.Box3(), new T.Color(0xf05a20));
  Object.assign(outline.material, { depthTest: false, transparent: true });
  outline.renderOrder = 10;
  scene.add(group, grid, outline);
  const camera = new T.PerspectiveCamera(32, 1, 0.0001, 60);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = false;
  controls.minDistance = 0.003;
  controls.maxDistance = 32;
  controls.autoRotateSpeed = 1.6;
  controls.zoomToCursor = true;

  const hero = overview(
    extent,
    item.kind !== "model",
    item.kind === "model" && /fleet|vehicles|transport|truck/.test(item.family),
    item.kind === "model" &&
      !catalogOnly(item.name) &&
      objectType(item.name) === "soup_ladle",
  );
  const views: Record<CameraView, T.Vector3> = {
    overview: hero,
    front: new T.Vector3(0, 0, 1),
    back: new T.Vector3(0, 0, -1),
    top: new T.Vector3(0, 1, 0.00001),
    bottom: new T.Vector3(0, -1, 0.00001),
    left: new T.Vector3(-1, 0, 0),
    right: new T.Vector3(1, 0, 0),
  };
  type Framing = "all" | "selection" | "sample" | "machine" | "needle";
  let current: Settings | undefined,
    frame = 0,
    disposed = false,
    autoFit = true,
    focused: Framing = "all";
  const drive = isRoadVehicle(item)
    ? createDrive(asset, root, invalidate)
    : undefined;
  const proxy = dropProxy(item, asset);
  const restPosition = group.position.clone();
  let pads: ReturnType<typeof gripPads> | undefined;
  let sweep: T.Box3 | undefined;
  let trial: GripSettings | undefined;
  let gripOffset = 0;
  function showGrip(
    target: GripTarget,
    frame: GripFrame,
    settings: GripSettings,
  ) {
    if (!current?.gripping || disposed) return;
    if (!pads) {
      pads = gripPads();
      scene.add(pads.group);
    }
    const k = current.edits?.scale ?? 1;
    const origin = restPosition.clone().multiplyScalar(k);
    origin.y += assembly.base * (1 - k);
    group.position.copy(origin);
    gripOffset = frame.height * scale;
    group.position.y += gripOffset;
    pads.place(target, frame);
    pads.group.position.multiplyScalar(scale).add(origin);
    pads.group.scale.setScalar(scale);
    if (trial !== settings) {
      trial = settings;
      sweep = bounds.clone();
      if (pads.group.visible) {
        sweep.union(new T.Box3().setFromObject(pads.group));
        sweep.max.y += settings.height * scale;
      }
      fit(hero);
    }
    grid.visible = false;
    shadow.update(assembly.base);
    renderer.shadowMap.needsUpdate = true;
    invalidate();
  }
  let dropHeight = 0;
  function showDrop({ position, rotation }: DropFrame, height: number) {
    if (!proxy || !current?.dropping || disposed) return;
    group.quaternion.copy(rotation);
    // Rotate about the proxy centre. Track horizontal motion with the grid.
    group.position
      .copy(vector(proxy.center))
      .multiplyScalar(-scale)
      .applyQuaternion(group.quaternion);
    group.position.y += assembly.base + position.y * scale;
    grid.position.x = -(position.x % gridStep) * scale;
    grid.position.z = -(position.z % gridStep) * scale;
    grid.visible = false;
    shadow.update(assembly.base);
    renderer.shadowMap.needsUpdate = true;
    if (dropHeight !== height) {
      dropHeight = height;
      fit(hero);
    }
    invalidate();
  }

  // Rotate the cached underbody footprint in the ground plane.
  shadow.plane.rotation.order = "YXZ";
  function resetDrive() {
    drive?.reset(true);
    shadow.plane.rotation.y = 0;
    grid.position.x = grid.position.z = 0;
    grid.visible = false;
    shadow.update(assembly.base, bounds);
    renderer.shadowMap.needsUpdate = true;
    fit(hero);
  }
  let last = 0,
    detailTimer = 0;
  const unit = new T.Vector3();
  function draw(time: number) {
    frame = 0;
    if (disposed || !current) return;
    if (controls.autoRotate) {
      controls.update(Math.min(0.1, (time - last) / 1000));
      invalidate();
    }
    if (current.driving && drive) {
      // Follow the catalog origin. Wrap the ground by whole cells to avoid
      // drift on long trips and reuse both shadow maps on straight runs.
      const turning = drive.tick(Math.min(0.1, (time - last) / 1000));
      grid.position.x = -(drive.pose.x % gridStep) * scale;
      grid.position.z = (drive.pose.y % gridStep) * scale;
      if (turning) {
        shadow.plane.rotation.y = drive.pose.yaw;
        renderer.shadowMap.needsUpdate = true;
      }
    }
    last = time;
    const above = camera.position.y > assembly.base;
    shadow.plane.visible =
      above && current.mode === "solid" && !current.isolate && !current.explode;
    grid.visible =
      (current.grid ||
        !!current.driving ||
        !!current.dropping ||
        !!current.gripping) &&
      above;
    if (assembly.metalDetail) {
      window.clearTimeout(detailTimer);
      assembly.metalDetail(false);
      delete canvas.dataset.refining;
      if (
        !current.driving &&
        !controls.autoRotate &&
        current.mode === "solid"
      ) {
        // A final still frame adds tool marks once input and joint motion stop.
        canvas.dataset.refining = "true";
        detailTimer = window.setTimeout(() => {
          if (disposed || frame) return;
          assembly.metalDetail?.(true);
          renderer.render(scene, camera);
          delete canvas.dataset.refining;
        }, 180);
      }
    }
    renderer.render(scene, camera);
    if (current.points && !current.isolate && current.mode !== "collision") {
      // Offset coincident labels in screen space. A leader line still
      // points to the exact projection, even when two sites align.
      const occupied: { x: number; y: number }[] = [];
      const width = canvas.clientWidth,
        height = canvas.clientHeight;
      assembly.markers.forEach((world, i) => {
        const marker = markers.children.item(i) as HTMLElement | null;
        if (!marker) return;
        const p = unit.copy(world).project(camera);
        marker.hidden =
          Math.abs(p.z) > 1 || Math.abs(p.x) > 1 || Math.abs(p.y) > 1;
        if (marker.hidden) return;
        const x = ((p.x + 1) * width) / 2,
          y = ((1 - p.y) * height) / 2;
        let dx = 0,
          dy = 0;
        for (let n = 0; n <= 48; n++) {
          const candidateX = Math.max(15, Math.min(width - 15, x + dx));
          const candidateY = Math.max(15, Math.min(height - 15, y + dy));
          dx = candidateX - x;
          dy = candidateY - y;
          if (
            !occupied.some(
              (a) => Math.hypot(a.x - candidateX, a.y - candidateY) < 29,
            )
          )
            break;
          const distance = 34 * (1 + Math.floor(n / 8));
          dx = Math.cos((n * Math.PI) / 4) * distance;
          dy = Math.sin((n * Math.PI) / 4) * distance;
        }
        occupied.push({ x: x + dx, y: y + dy });
        marker.style.left = x + dx + "px";
        marker.style.top = y + dy + "px";
        marker.style.setProperty(
          "--leader",
          Math.max(
            0,
            Math.hypot(dx, dy) -
              (occupied
                .slice(0, -1)
                .some((p) => Math.hypot(p.x - x, p.y - y) < 10)
                ? 22
                : 11),
          ) + "px",
        );
        marker.style.setProperty("--direction", Math.atan2(-dy, -dx) + "rad");
        marker.style.setProperty(
          "--label-shift",
          x + dx < 90 ? "-10%" : x + dx > width - 90 ? "-90%" : "-50%",
        );
      });
    }
    const metresPerPixel =
      (2 *
        controls.getDistance() *
        Math.tan(T.MathUtils.degToRad(camera.fov / 2))) /
      scale /
      canvas.clientHeight;
    if (metresPerPixel > 0 && Number.isFinite(metresPerPixel)) {
      const step = niceUnit(metresPerPixel * 100);
      const label = metric(step);
      if (ruler.textContent !== label) ruler.textContent = label;
      ruler.style.width = step / metresPerPixel + "px";
    }
  }
  function invalidate() {
    if (!disposed && !frame) frame = requestAnimationFrame(draw);
  }

  // Keep the entire reversal in view, then look into the chamber while the
  // teeth clear each port. Use the measured angle so scrubbing is reversible.
  function cleanerFocus(frame: number) {
    return cleaning
      ? T.MathUtils.smootherstep(cleaning.samples[frame][0], 3.84, 4.79)
      : 0;
  }
  function cleanerDirection(frame: number) {
    return new T.Vector3(0.24, 1.11, 0.73).lerp(
      new T.Vector3(-0.29, 0.11, 1),
      cleanerFocus(frame),
    );
  }

  // Fit in camera space with padding on both axes. A sphere alone leaves
  // narrow pieces very small and crops wide rooms in a portrait viewport.
  function fit(direction: T.Vector3, scope: Framing = "all") {
    const sample = scope === "sample" ? assembly.sample : undefined;
    const selection = scope === "selection" && !selectedBounds.isEmpty();
    const box = sample
      ? new T.Box3().setFromObject(sample, true)
      : selection
        ? selectedBounds
        : bounds;
    if (box.isEmpty()) return;
    // Keep a stable frame through needle strokes. Only a setup adjustment
    // moves the camera target, so advancing fabric never pans the view.
    const needle =
      (scope === "machine" || scope === "needle") &&
      asset.model?.joints.find((j) => j.name === "needle");
    focused = sample ? "sample" : selection ? "selection" : "all";
    const target = box.getCenter(controls.target);
    if (needle) {
      focused = scope;
      const f = current?.fractions;
      target.copy(vector(needle.handle));
      if (scope === "machine") target.add(new T.Vector3(0.157, 0.118, 0));
      else target.y -= 0.015;
      target.x += (f?.machine_x ?? 0) / 1000;
      target.z += (f?.machine_front ?? 0) / 1000;
      target.applyMatrix4(group.matrixWorld);
    }
    const forward = direction.clone().normalize();
    const right = new T.Vector3().crossVectors(camera.up, forward).normalize();
    const up = new T.Vector3().crossVectors(forward, right);
    const tan = Math.tan(T.MathUtils.degToRad(camera.fov / 2));
    const tracking = selection && current?.follow;
    const fillY = tracking
      ? 0.3
      : sample
        ? 0.43
        : canvas.clientHeight < 420
          ? selection
            ? 0.54
            : 0.62
          : selection
            ? 0.65
            : 0.73;
    let distance = needle
      ? ((scope === "machine" ? 0.43 : 0.115) * scale) /
        (tan * Math.min(camera.aspect, 1))
      : 0.01;
    const frame = current?.toolFrame;
    const slide =
      frame === undefined ? undefined : slideTest(item.name, asset.model);
    const blade =
      slide && asset.model?.sites?.find((s) => s.name === "blade")?.part;
    const draw =
      slide && frame !== undefined ? slide.samples[frame][0] * 0.001 : 0;
    if (slide) {
      const length = (slide.samples[0].length - 1) * slide.pitch;
      target
        .set(0, slide.height, -slide.y - length + slide.stroke / 2)
        .applyMatrix4(group.matrixWorld);
      distance = (0.046 * scale) / (tan * Math.min(1, camera.aspect));
    }
    const point = new T.Vector3();
    const fillX =
      (pressing || cleaning) && frame !== undefined
        ? 0.9
        : tracking
          ? 0.48
          : sample
            ? 0.52
            : slide
              ? 0.9
              : 0.81;
    function include() {
      const needed = Math.max(
        Math.abs(point.dot(right)) / (camera.aspect * fillX),
        Math.abs(point.dot(up)) / fillY,
      );
      distance = Math.max(distance, point.dot(forward) + needed / tan);
    }
    if (!needle && !(rolling && frame !== undefined))
      group.traverseVisible((node) => {
        if (
          !(node instanceof T.Mesh) ||
          (slide && names.has(node) && names.get(node) !== blade) ||
          (sample && node !== sample) ||
          (selection && names.get(node) !== current?.selected)
        )
          return;
        const vertices = node.geometry.getAttribute("position");
        for (let i = 0; i < vertices.count; i++) {
          point
            .fromBufferAttribute(vertices, i)
            .applyMatrix4(node.matrixWorld)
            .sub(target);
          // Frame the moving head at both ends of its stroke. Leave
          // the support at rest and let the long handle extend offscreen.
          if (slide && names.get(node) === blade) {
            point.z -= scale * draw;
            include();
            point.z += scale * slide.stroke;
          }
          include();
        }
      });
    if (current?.gripping && sweep) {
      const sphere = sweep.getBoundingSphere(new T.Sphere());
      target.copy(sphere.center);
      distance =
        sphere.radius /
        Math.sin(Math.atan(tan * Math.min(camera.aspect, 1) * 0.9));
    }
    if (current?.toolFrame !== undefined) {
      if (rolling) {
        const axle = rolling.samples[current.toolFrame][0] - rolling.stroke / 2;
        const radius = rolling.food;
        target
          .set(0.63 * axle - radius * 0.34, rolling.radius * 0.83, 0)
          .applyMatrix4(group.matrixWorld);
        distance =
          ((scale * radius) / tan) * Math.max(1.63 / camera.aspect, 1.32);
      }
      if (cleaning) {
        const focus = cleanerFocus(current.toolFrame);
        const [x, y, z] = cleaning.chamber;
        const center = vector([x, y, z]).applyMatrix4(group.matrixWorld);
        const radius = Math.max(0.032, 0.037 / camera.aspect);
        target.lerp(center, focus);
        distance = T.MathUtils.lerp(distance, (scale * radius) / tan, focus);
      }
      if (tongs) {
        // Fit the full stroke, including the retracted lock and widest tomato.
        const short = "collar" in tongs;
        const compact = canvas.clientWidth < 540;
        const clear =
          1 - (compact ? 116 : 84) / Math.max(1, canvas.clientHeight);
        target
          .set(0.0525, compact ? 0.065 : 0.052, short ? -0.058 : -0.046)
          .applyMatrix4(group.matrixWorld);
        distance =
          (scale / tan) *
          Math.max(
            (short ? 0.19 : 0.23) / camera.aspect,
            (short ? 0.158 : 0.162) / Math.max(0.44, clear),
          );
      }
      if (squeezing) {
        // The top controls cover the centre of the viewport on phones.
        const compact = canvas.clientWidth < 540;
        const clear =
          1 - (compact ? 138 : 96) / Math.max(1, canvas.clientHeight);
        target
          .set(0, compact ? 0.132 : 0.123, 0)
          .applyMatrix4(group.matrixWorld);
        distance =
          (0.134 * scale) /
          (tan * Math.min(0.83, Math.max(0.43, clear), camera.aspect * 1.75));
      }
      if (peeling) {
        target
          .set(peeling.center[0], peeling.center[2] + peeling.radius + 0.003, 0)
          .applyMatrix4(group.matrixWorld);
        // The straight tool's support passes above the blade. Allow for
        // both pins and the potato eyer at the start on a narrow screen.
        const halfHeight = peeling.roll ? 0.036 : peeling.yaw ? 0.052 : 0.043;
        const halfWidth = peeling.roll ? 0.052 : halfHeight;
        distance =
          (Math.max(halfHeight, halfWidth / camera.aspect) * scale) / tan;
      }
      const tool = toolTest(item.name, asset.model);
      if (tool?.joint.pivot) {
        // Keep the bowl and thumb pad in the same close-up for the entire stroke.
        target
          .copy(vector(tool.joint.pivot))
          .lerp(vector(tool.disc), 0.32)
          .applyMatrix4(group.matrixWorld);
        distance = (0.065 * scale) / (tan * Math.min(1, camera.aspect));
      }
    }
    if (current?.dropping && dropHeight) {
      // Keep the release and floor in view without zooming during a tumble.
      const radius = (extent.length() * scale) / 2;
      target.set(0, assembly.base + radius + (dropHeight * scale) / 2, 0);
      distance =
        (radius + (dropHeight * scale) / 2) /
        Math.sin(Math.atan(tan * Math.min(camera.aspect, 1) * 0.83));
    }
    if (current?.driving) {
      // Leave enough space for the longest diagonal at any heading.
      const radius = (extent.length() * scale) / 2;
      distance = Math.max(
        distance,
        radius / Math.sin(Math.atan(tan * Math.min(camera.aspect, 1) * 0.78)),
      );
    }
    camera.position.copy(target).addScaledVector(forward, distance);
    camera.near = Math.max(0.00001, Math.min(distance / 500, 0.002));
    camera.updateProjectionMatrix();
    controls.update();
    autoFit = true;
    invalidate();
  }
  const direction = () => camera.position.clone().sub(controls.target);
  function resize() {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (w < 1 || h < 1) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (autoFit && current) fit(direction(), focused);
    invalidate();
  }
  function apply(next: Settings) {
    const prev = current;
    current = next;
    const switchTrial =
      !!next.dropping !== !!prev?.dropping ||
      !!next.gripping !== !!prev?.gripping ||
      (next.toolFrame !== undefined) !== (prev?.toolFrame !== undefined);
    if (switchTrial) {
      // A vertical blade reflects the floor. Pitch the studio cards down for
      // the roll, returning them to their usual positions when it ends.
      if (rolling)
        scene.environmentRotation.x = next.toolFrame === undefined ? 0 : 0.62;
      pads?.dispose();
      pads = undefined;
      gripOffset = 0;
      sweep = undefined;
      trial = undefined;
      dropHeight = 0;
      group.position.copy(restPosition);
      group.quaternion.identity();
      grid.position.x = grid.position.z = 0;
    }
    const switchDrive = !!next.driving !== !!prev?.driving;
    if (switchDrive && drive) {
      drive.reset(!!next.driving);
      shadow.plane.rotation.y = 0;
      grid.position.x = grid.position.z = 0;
    }
    const poseChanged =
      switchTrial ||
      switchDrive ||
      !prev ||
      next.edits !== prev.edits ||
      next.follow !== prev.follow ||
      next.roomView !== prev.roomView ||
      next.hideSample !== prev.hideSample ||
      next.explode !== prev.explode ||
      next.toolFrame !== prev.toolFrame ||
      next.toolVariety !== prev.toolVariety ||
      next.fractions !== prev.fractions ||
      next.mode !== prev.mode ||
      next.isolate !== prev.isolate ||
      next.selected !== prev.selected ||
      next.feedback !== prev.feedback;
    if (poseChanged) {
      outline.visible = grid.visible = false;
      assembly.apply(next);
      if (next.gripping) group.position.y += gripOffset;
      if (
        next.mode === "solid" &&
        !next.isolate &&
        !next.explode &&
        (switchTrial ||
          switchDrive ||
          !prev ||
          next.toolFrame !== prev.toolFrame ||
          next.toolVariety !== prev.toolVariety ||
          next.edits?.scale !== prev.edits?.scale ||
          prev.mode !== "solid" ||
          prev.isolate ||
          prev.explode ||
          next.roomView !== prev.roomView ||
          next.hideSample !== prev.hideSample ||
          prev.fractions !== next.fractions)
      )
        shadow.update(assembly.base, bounds);
      renderer.shadowMap.needsUpdate = true;
      if (!selectedBounds.isEmpty() && !next.isolate && !next.follow) {
        const pad = selectedBounds.getSize(unit).length() * 0.02;
        outline.box.copy(selectedBounds).expandByScalar(pad);
        outline.visible = true;
      }
    }
    controls.autoRotate = next.rotate;
    if (next.feedback?.water?.placed && !prev?.feedback?.water?.placed) {
      const target = controls.target
        .set(0, 0.89, 0.015)
        .applyMatrix4(group.matrixWorld);
      const distance =
        (0.4 * scale) /
        (Math.tan((camera.fov * Math.PI) / 360) * Math.min(1, camera.aspect));
      camera.position
        .copy(target)
        .addScaledVector(new T.Vector3(0.16, 1, 0.55).normalize(), distance);
      camera.near = Math.min(0.002, distance / 500);
      camera.updateProjectionMatrix();
      controls.update();
      autoFit = false;
    } else if (
      !prev ||
      switchDrive ||
      switchTrial ||
      (prev.feedback?.water?.placed && !next.feedback?.water?.placed)
    )
      fit(
        next.toolFrame === undefined
          ? hero
          : cleaning
            ? cleanerDirection(next.toolFrame)
            : rolling
              ? new T.Vector3(-0.54, 0.72, 1)
              : pressing
                ? new T.Vector3(-0.57, -0.38, 1)
                : tongs
                  ? new T.Vector3(0.76, 1.9, -0.29)
                  : squeezing
                    ? new T.Vector3(0.3, 0.34, 1)
                    : peeling
                      ? peeling.roll
                        ? // Look through the space below the backing rail so that
                          // the lifted strip stays visible on the inverted tool.
                          new T.Vector3(1, 0.75, 0.64)
                        : new T.Vector3(0.48, 1, -0.8)
                      : new T.Vector3(0.83, 0.91, 0.66),
        next.follow ? "selection" : "all",
      );
    // Follow the moving tool through its full travel. Orbit,
    // pan or zoom to keep a manual camera for the remainder of the stroke.
    else if (
      (pressing || cleaning || rolling) &&
      autoFit &&
      next.toolFrame !== undefined &&
      next.toolFrame !== prev.toolFrame
    )
      fit(cleaning ? cleanerDirection(next.toolFrame) : direction(), focused);
    else if (autoFit && (next.edits?.scale ?? 1) !== (prev.edits?.scale ?? 1))
      fit(direction(), focused);
    else if (
      (next.follow && (!prev.follow || next.roomView !== prev.roomView)) ||
      (prev.follow && !next.follow && !next.selected)
    ) {
      fit(direction(), next.follow ? "selection" : "all");
      if (next.follow && !prev.follow)
        canvas.scrollIntoView({ block: "nearest", inline: "nearest" });
    } else if (
      next.isolate !== prev.isolate ||
      ((next.isolate || focused !== "all") && next.selected !== prev.selected)
    )
      fit(direction(), next.selected ? "selection" : "all");
    else if (
      (focused === "sample" &&
        (!assembly.sample || next.fractions !== prev.fractions)) ||
      next.explode !== prev.explode ||
      next.mode !== prev.mode ||
      (autoFit &&
        (next.fractions !== prev.fractions ||
          next.roomView !== prev.roomView ||
          next.hideSample !== prev.hideSample))
    )
      fit(direction(), focused);
    invalidate();
  }

  const ray = new T.Raycaster();
  let start: { x: number; y: number; id: number } | undefined;
  function down(event: PointerEvent) {
    start =
      event.isPrimary && event.button === 0
        ? { x: event.clientX, y: event.clientY, id: event.pointerId }
        : undefined;
  }
  function up(event: PointerEvent) {
    if (current?.driving || current?.dropping || current?.gripping) return;
    const from = start;
    start = undefined;
    if (
      !from ||
      event.pointerId !== from.id ||
      Math.hypot(event.clientX - from.x, event.clientY - from.y) > 5
    )
      return;
    const rect = canvas.getBoundingClientRect();
    const pointer = new T.Vector2(
      (2 * (event.clientX - rect.left)) / rect.width - 1,
      1 - (2 * (event.clientY - rect.top)) / rect.height,
    );
    ray.setFromCamera(pointer, camera);
    const objects: T.Object3D[] = [];
    group.traverseVisible((node) => {
      if (names.has(node)) objects.push(node);
    });
    const hit = ray.intersectObjects(objects, false)[0];
    select(hit ? (names.get(hit.object) ?? "") : "");
  }
  function zoom(factor: number) {
    autoFit = false;
    camera.position
      .sub(controls.target)
      .multiplyScalar(factor)
      .add(controls.target);
    controls.update();
    invalidate();
  }
  function keyDown(event: KeyboardEvent) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const step = Math.PI / 12;
    switch (event.key) {
      case "ArrowLeft":
        controls.rotateLeft(step);
        break;
      case "ArrowRight":
        controls.rotateLeft(-step);
        break;
      case "ArrowUp":
        controls.rotateUp(step);
        break;
      case "ArrowDown":
        controls.rotateUp(-step);
        break;
      case "+":
      case "=":
        zoom(0.8);
        break;
      case "-":
        zoom(1.25);
        break;
      case "r":
      case "R":
        if (current?.follow) select("");
        fit(hero);
        break;
      default:
        return;
    }
    event.preventDefault();
    controls.update();
    invalidate();
  }
  controls.addEventListener("change", invalidate);
  controls.addEventListener("start", () => {
    autoFit = false;
  });
  canvas.addEventListener("pointerdown", down, { signal });
  canvas.addEventListener("pointerup", up, { signal });
  canvas.addEventListener("keydown", keyDown, { signal });
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();
  function dispose() {
    disposed = true;
    observer.disconnect();
    window.clearTimeout(detailTimer);
    delete canvas.dataset.refining;
    cancelAnimationFrame(frame);
    controls.dispose();
    pads?.dispose();
    drive?.dispose();
    assembly.dispose();
    outline.dispose();
    grid.dispose();
    shadow.dispose();
    studio.dispose();
    renderer.dispose();
    renderer.forceContextLoss();
  }
  signal.addEventListener("abort", dispose, { once: true });
  return {
    drive,
    observer:
      item.kind === "environment"
        ? observe(root, "", false, invalidate)
        : undefined,
    get tongsRun() {
      return run;
    },
    async prepareTool(variety?: string) {
      if (signal.aborted) return false;
      if (prepared && (!variety || run?.key === variety)) return true;
      const previous = current;
      if (cleaning) {
        const poses = await loadCleaner(cleaning, asset, signal);
        if (signal.aborted || prepared) return false;
        assembly.addCleaner(cleaning, poses);
        prepared = true;
        return current === previous;
      }
      let attach: (object: T.Object3D) => void;
      let glb: Uint8Array;
      if (tongs) {
        recordings ??= await loadTongs(tongs, asset, signal);
        const selected = recordings.get(variety ?? tongs.default);
        if (!selected) throw Error("Unknown transfer");
        glb = await loadTomato(selected, signal);
        attach = (fruit) => {
          assembly.setTongs(selected, fruit);
          run = selected;
        };
      } else if (squeezing) {
        const sample = await loadSqueeze(squeezing, asset, signal);
        glb = sample.glb;
        attach = (glass) => assembly.addSqueeze(squeezing, glass, sample.tea);
      } else if (peeling) {
        const specimen = produce[peeling.specimen];
        if (specimen?.sha256.glb !== peeling.surface)
          throw Error("Changed produce surface");
        glb = (await loadSpecimen(specimen, signal)).glb;
        attach = (food) => assembly.addPeel(peeling, food);
      } else return false;
      const { scene: fixture } = await new GLTFLoader().parseAsync(
        new Uint8Array(glb).buffer,
        "",
      );
      if (
        signal.aborted ||
        (prepared && !variety) ||
        (variety && current?.toolFrame === undefined)
      ) {
        releaseObject(fixture);
        return false;
      }
      try {
        attach(fixture);
      } catch (err) {
        releaseObject(fixture);
        throw err;
      }
      prepared = true;
      return !!variety || current === previous;
    },
    async visual() {
      const { GLTFExporter } =
        await import("three/addons/exporters/GLTFExporter.js");
      if (
        disposed ||
        current?.mode !== "solid" ||
        current.explode ||
        current.isolate
      )
        throw Error("Use the complete solid view");
      assembly.metalDetail?.(true);
      // Export the visual tree in its original metre frame. The parent holds
      // Studio's normalization, selection boxes and invisible contact shapes.
      const visual = new T.Group();
      visual.scale.setScalar(current.edits?.scale ?? 1);
      visual.add(root.clone());
      const result = await new GLTFExporter().parseAsync(visual, {
        binary: true,
        onlyVisible: true,
      });
      if (!(result instanceof ArrayBuffer)) throw Error("Expected binary glTF");
      return new Uint8Array(result);
    },
    capture() {
      const visible = [grid.visible, outline.visible];
      grid.visible = outline.visible = false;
      try {
        assembly.metalDetail?.(true);
        renderer.render(scene, camera);
        const png = Uint8Array.from(
          atob(canvas.toDataURL("image/png").split(",")[1]),
          (c) => c.charCodeAt(0),
        );
        return {
          png,
          width: canvas.width,
          height: canvas.height,
          projection: camera.projectionMatrix.toArray(),
          view: camera.matrixWorldInverse.toArray(),
          model: group.matrixWorld.toArray(),
          convention:
            "glTF metres, Y up. Column-major matrices. Clip = projection * view * model * position.",
        };
      } finally {
        [grid.visible, outline.visible] = visible;
        invalidate();
      }
    },
    resetDrive,
    proxy,
    showDrop,
    showGrip,
    apply,
    zoom,
    view: (name: CameraView) => {
      fit(views[name]);
      if (cleaning && current?.toolFrame !== undefined) autoFit = false;
    },
    focus: () => fit(direction(), "selection"),
    sewingView: (scope: "machine" | "needle" | "all") => {
      fit(
        scope === "all"
          ? hero
          : scope === "needle"
            ? new T.Vector3(-0.44, 0.42, 1)
            : new T.Vector3(0.48, 0.34, 1),
        scope,
      );
      canvas.scrollIntoView({ block: "nearest", inline: "nearest" });
    },
    focusSample: () => {
      if (!assembly.sample) return;
      fit(direction(), "sample");
      canvas.scrollIntoView({ block: "nearest", inline: "nearest" });
    },
    frame: () => fit(direction()),
  };
}
