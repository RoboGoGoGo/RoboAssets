// Software z-buffer shared by browser previews and offline audits. Camera
// space points use positive depth with image origin at the upper left.
import * as T from "three";
import {
  cameraFor,
  random,
  type Settings,
  type Observer,
  type Snapshot,
} from "./observation.ts";

type Point = [number, number, number];
export function sensorFrame(snapshot: Snapshot, settings: Settings) {
  const { samples, names, target, lenses } = snapshot;
  const {
    camera,
    width: w,
    height: h,
    focal,
    exposure,
  } = cameraFor(lenses[settings.camera], settings);
  // A common world-space key light keeps simultaneous cameras consistent.
  const lightSeed = random(settings.seed ^ 0xae30);
  const sun = new T.Vector3(-0.4, 0.85, 0.5);
  if (settings.seed)
    sun.applyAxisAngle(new T.Vector3(0, 1, 0), (lightSeed() - 0.5) * Math.PI);
  sun.normalize();
  const axis = sun.clone().transformDirection(camera.matrixWorldInverse);
  const ray = new T.Ray(
    new T.Vector3(),
    new T.Vector3(0.261, 0.537, 0.802).normalize(),
  );
  const count = w * h,
    near = camera.near;
  const targetId = names.indexOf(target);
  const depth = new Float32Array(count);
  const instance = new Uint32Array(count);
  const color = new Uint8ClampedArray(count * 4);
  const mask = new Uint8Array(count),
    finger = new Uint8Array(count);
  const frustum = new T.Frustum().setFromProjectionMatrix(
    camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse),
  );
  const collisions = new Set<string>();
  const tri = new T.Triangle(),
    point = new T.Vector3(),
    origin = new T.Vector3();
  let id = 0,
    grip = 0,
    r = 0,
    g = 0,
    b = 0;
  let vertices = new Float64Array(0);
  function draw(
    ax: number,
    ay: number,
    az: number,
    bx: number,
    by: number,
    bz: number,
    cx: number,
    cy: number,
    cz: number,
  ) {
    const iz = 1 / az,
      jz = 1 / bz,
      kz = 1 / cz;
    const x0 = w / 2 + focal * ax * iz - 0.5,
      y0 = h / 2 - focal * ay * iz - 0.5;
    const x1 = w / 2 + focal * bx * jz - 0.5,
      y1 = h / 2 - focal * by * jz - 0.5;
    const x2 = w / 2 + focal * cx * kz - 0.5,
      y2 = h / 2 - focal * cy * kz - 0.5;
    const l = Math.max(0, Math.ceil(Math.min(x0, x1, x2))),
      right = Math.min(w - 1, Math.floor(Math.max(x0, x1, x2)));
    const top = Math.max(0, Math.ceil(Math.min(y0, y1, y2))),
      bottom = Math.min(h - 1, Math.floor(Math.max(y0, y1, y2)));
    if (right < l || bottom < top) return;
    const dx = x1 - x0,
      dy = y1 - y0,
      ex = x2 - x0,
      ey = y2 - y0,
      area = dx * ey - dy * ex;
    if (Math.abs(area) < 1e-10) return;
    const nx = (by - ay) * (cz - az) - (bz - az) * (cy - ay),
      ny = (bz - az) * (cx - ax) - (bx - ax) * (cz - az),
      nz = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
    const light =
      (0.56 +
        0.44 *
          Math.abs(
            (axis.x * nx + axis.y * ny - axis.z * nz) /
              Math.sqrt(nx * nx + ny * ny + nz * nz),
          )) *
      exposure;
    for (let y = top; y <= bottom; y++) {
      let u = ((l - x0) * ey - (y - y0) * ex) / area,
        v = (dx * (y - y0) - dy * (l - x0)) / area;
      for (let x = l; x <= right; x++, u += ey / area, v -= dy / area) {
        if (u < -1e-8 || v < -1e-8 || u + v > 1.00000001) continue;
        const k = y * w + x,
          z = 1 / (iz + (jz - iz) * u + (kz - iz) * v);
        if (z > camera.far) continue;
        if (id === targetId) mask[k] = 1;
        if (depth[k] && depth[k] <= z) continue;
        depth[k] = z;
        instance[k] = id;
        finger[k] = grip;
        color[k * 4] = r * light;
        color[k * 4 + 1] = g * light;
        color[k * 4 + 2] = b * light;
      }
    }
  }
  function clipped(input: Point[]) {
    const poly: Point[] = [];
    let a = input[2];
    for (const b of input) {
      if (a[2] < near !== b[2] < near) {
        const t = (near - a[2]) / (b[2] - a[2]);
        poly.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), near]);
      }
      if (b[2] >= near) poly.push(b);
      a = b;
    }
    for (let i = 2; i < poly.length; i++)
      draw(...poly[0], ...poly[i - 1], ...poly[i]);
  }
  for (const sample of samples) {
    const { mesh, matrix, bounds } = sample;
    let crossings = 0;
    const close = bounds.distanceToPoint(camera.position) < 0.018;
    if (!close && !frustum.intersectsBox(bounds)) continue;
    id = sample.id;
    grip = +sample.gripper;
    const transform = camera.matrixWorldInverse
      .clone()
      .multiply(matrix).elements;
    const geo = mesh.geometry,
      pos = geo.getAttribute("position"),
      idx = geo.index;
    const material = Array.isArray(mesh.material)
      ? mesh.material[0]
      : mesh.material;
    const rgb =
      (material as T.MeshStandardMaterial).color?.getHex() ?? 0x93887a;
    r = rgb >> 16;
    g = (rgb >> 8) & 255;
    b = rgb & 255;
    if (vertices.length < pos.count * 3)
      vertices = new Float64Array(pos.count * 3);
    const a = vertices,
      m = transform;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i),
        y = pos.getY(i),
        z = pos.getZ(i);
      a[i * 3] = m[0] * x + m[4] * y + m[8] * z + m[12];
      a[i * 3 + 1] = m[1] * x + m[5] * y + m[9] * z + m[13];
      a[i * 3 + 2] = -(m[2] * x + m[6] * y + m[10] * z + m[14]);
    }
    const n = idx?.count ?? pos.count;
    for (let i = 0; i < n; i += 3) {
      const j = 3 * (idx ? idx.getX(i) : i),
        k = 3 * (idx ? idx.getX(i + 1) : i + 1),
        l = 3 * (idx ? idx.getX(i + 2) : i + 2);
      const ax = a[j],
        ay = a[j + 1],
        az = a[j + 2],
        bx = a[k],
        by = a[k + 1],
        bz = a[k + 2],
        cx = a[l],
        cy = a[l + 1],
        cz = a[l + 2];
      if (close && !collisions.has(names[id])) {
        tri.a.set(ax, ay, az);
        tri.b.set(bx, by, bz);
        tri.c.set(cx, cy, cz);
        if (ray.intersectTriangle(tri.a, tri.b, tri.c, false, point))
          crossings++;
        if (tri.closestPointToPoint(origin, point).length() < 0.018)
          collisions.add(names[id]);
      }
      if (az >= near && bz >= near && cz >= near)
        draw(ax, ay, az, bx, by, bz, cx, cy, cz);
      else if (az >= near || bz >= near || cz >= near)
        clipped([
          [ax, ay, az],
          [bx, by, bz],
          [cx, cy, cz],
        ]);
    }
    if (crossings % 2 && bounds.containsPoint(camera.position))
      collisions.add(names[id]);
  }
  let pixels = 0,
    projected = 0,
    gripper = 0;
  const noise = random(settings.seed ^ 0xba5e);
  for (let k = 0; k < count; k++) {
    pixels += +(instance[k] === targetId);
    projected += mask[k];
    gripper += finger[k];
    color[k * 4 + 3] = 255;
    if (!instance[k]) color.set([215, 224, 232], k * 4);
    if (settings.seed)
      for (let i = 0; i < 3; i++)
        color[k * 4 + i] += (noise() + noise() - 1) * 9;
  }
  const metrics = {
    pixels,
    projected,
    gripper,
    coverage: pixels / count,
    occlusion: projected ? 1 - pixels / projected : null,
    collisions: [...collisions],
  };
  const calibration = {
    width: w,
    height: h,
    fx: focal,
    fy: focal,
    cx: w / 2,
    cy: h / 2,
    near,
    far: camera.far,
    exposure,
    lightDirection: sun.toArray(),
    cameraToWorld: camera.matrixWorld.toArray(),
  };
  return {
    metrics,
    calibration,
    color,
    instance,
    depth,
    camera,
    target,
    names,
  };
}

export type Capture = ReturnType<typeof sensorFrame>;
export type GridCapture = {
  frames: Record<string, Capture>;
  settings: Settings;
  context: unknown;
  revision: unknown;
  fovs: Record<string, number>;
};

// Render one lens per animation frame so controls stay interactive. Complete
// the current pose together, then take the latest requested pose during replay.
export function cameraGrid(
  observer: Observer,
  settings: Settings,
  publish: (grid: GridCapture) => void,
) {
  let pending: { context: unknown; revision: unknown } | undefined;
  let timer: number | undefined;
  function begin() {
    const request = pending!;
    pending = undefined;
    const snapshot = observer.snapshot(settings.target);
    const views = Object.keys(snapshot.lenses);
    const frames: Record<string, Capture> = {};
    const fovs: Record<string, number> = {};
    let index = 0;
    function next() {
      const camera = views[index++];
      fovs[camera] = snapshot.lenses[camera].fov;
      frames[camera] = sensorFrame(snapshot, { ...settings, camera });
      if (index < views.length) {
        timer = requestAnimationFrame(next);
        return;
      }
      timer = pending ? requestAnimationFrame(begin) : undefined;
      publish({ ...request, frames, settings, fovs });
    }
    next();
  }
  return {
    request(revision: unknown, context: unknown) {
      pending = { revision, context };
      timer ??= requestAnimationFrame(begin);
    },
    cancel() {
      if (timer !== undefined) cancelAnimationFrame(timer);
      timer = undefined;
      pending = undefined;
    },
  };
}

export function imagePixels(frame: Capture, mode: string) {
  if (mode === "RGB") return frame.color;
  const data = new Uint8ClampedArray(frame.color.length);
  for (let k = 0; k < frame.depth.length; k++) {
    const z = frame.depth[k],
      v = 1 / (1 + z * 0.8),
      id = frame.instance[k];
    data[k * 4 + 3] = 255;
    if (!id) continue;
    if (mode === "Depth") {
      data[k * 4] = 250 * v * v;
      data[k * 4 + 1] = 215 * v;
      data[k * 4 + 2] = 80 + 130 * v;
    } else {
      const code = Math.imul(id, 0x9e3779b1);
      data[k * 4] = 40 + ((code >>> 24) % 216);
      data[k * 4 + 1] = 40 + (((code >>> 16) & 255) % 216);
      data[k * 4 + 2] = 40 + (((code >>> 8) & 255) % 216);
    }
  }
  return data;
}
