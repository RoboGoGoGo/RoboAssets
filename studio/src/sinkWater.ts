import * as T from "three";
import {
  cupDepth,
  surfaceHeight,
  vesselX,
  names,
  outlet,
  pourPose,
  underTap,
  vessels,
  type Water,
  type Vessel,
} from "../../browser/water.ts";

const floor = 0.6944;
const bottom = { cup: 0.006, bowl: 0.012, pot: 0.007 };

// Cross sections follow the open vessels in the native mixing trial.
const sections = {
  cup: [
    [0, 0],
    [42, 0],
    [42, 107],
    [41, 108],
    [39, 108],
    [38, 107],
    [38, 6],
    [0, 6],
  ],
  bowl: [
    [0, 0],
    [40, 0],
    [58, 12],
    [76, 30],
    [88, 70],
    [87, 72],
    [83, 72],
    [69, 30],
    [39, 12],
    [0, 12],
  ],
  pot: [
    [0, 0],
    [82, 0],
    [88, 7],
    [93, 14],
    [92, 69],
    [97, 92],
    [97, 94],
    [91, 94],
    [88, 69],
    [89, 14],
    [84, 7],
    [0, 7],
  ],
};

function vessel(key: Vessel, water: T.Material) {
  const group = new T.Group();
  group.name = "sink_" + key;
  const spec = vessels[key];
  const material = new T.MeshStandardMaterial({
    color: { cup: 0x1d7881, bowl: 0xffe6bb, pot: 0x424d59 }[key],
    metalness: key === "pot" ? 0.6 : 0.04,
    roughness: 0.26,
    side: T.DoubleSide,
  });
  const profile = sections[key].map(
    ([r, y]) => new T.Vector2(r / 1000, y / 1000 - spec.height / 2),
  );
  const shell = new T.Mesh(new T.LatheGeometry(profile, 48), material);
  shell.castShadow = true;
  shell.receiveShadow = true;
  group.add(shell);
  if (key === "pot") {
    const steel = new T.MeshStandardMaterial({
      color: 0xcdd6da,
      metalness: 0.75,
      roughness: 0.25,
    });
    const rim = new T.Mesh(new T.TorusGeometry(0.094, 0.002, 10, 64), steel);
    rim.rotation.x = Math.PI / 2;
    rim.position.y = 0.046;
    group.add(rim);
    for (const sign of [-1, 1]) {
      const handle = new T.Mesh(
        new T.TorusGeometry(0.027, 0.004, 10, 24, Math.PI),
        steel,
      );
      handle.rotation.x = (sign * Math.PI) / 2;
      handle.position.set(0, 0.022, sign * 0.088);
      group.add(handle);
    }
  }
  const liquid = new T.Mesh(
    key === "cup"
      ? new T.PlaneGeometry(1, 1, 1, 48)
      : new T.CircleGeometry(1, 48),
    water,
  );
  liquid.name = key + "_water";
  liquid.rotation.x = -Math.PI / 2;
  group.add(liquid);
  group.traverse((node) => {
    node.userData.instance = node === liquid ? "water" : "sink_" + key;
  });
  return { group, liquid };
}

function cupSurface(mesh: T.Mesh, fraction: number, angle: number) {
  const r = vessels.cup.radius;
  const slope = Math.tan(angle);
  const intercept = surfaceHeight(fraction, slope);
  const low = slope > 0 ? Math.max(-r, -intercept / slope) : -r;
  const high = slope < 0 ? Math.min(r, -intercept / slope) : r;
  const position = mesh.geometry.getAttribute("position");
  for (let i = 0; i < position.count; i++) {
    const x = low + ((high - low) * Math.floor(i / 2)) / 48;
    const y = intercept + slope * x + vessels.cup.height / 2 - cupDepth;
    const z = (i % 2 ? 1 : -1) * Math.sqrt(Math.max(0, r * r - x * x));
    position.setXYZ(i, x, y, z);
  }
  position.needsUpdate = true;
  mesh.geometry.computeVertexNormals();
  mesh.geometry.computeBoundingSphere();
  mesh.geometry.computeBoundingBox();
}

// The same local coordinates and flow state drive the single-model viewer
// and each installed kitchen, including those on rotated walls.
export function sinkWater(parent: T.Object3D) {
  const material = new T.MeshPhysicalMaterial({
    color: 0x5ec2e4,
    roughness: 0.12,
    transparent: true,
    opacity: 0.64,
    depthWrite: false,
    side: T.DoubleSide,
  });
  const stream = new T.Mesh(
    new T.CylinderGeometry(0.008, 0.005, 1, 16),
    material,
  );
  const surface = new T.Mesh(new T.BoxGeometry(0.5, 1, 0.33), material);
  const pour = new T.Mesh(
    new T.CylinderGeometry(0.006, 0.004, 1, 16),
    material,
  );
  stream.name = "faucet_stream";
  surface.name = "basin_water";
  pour.name = "cup_stream";
  parent.add(stream, surface, pour);
  for (const mesh of [stream, surface, pour]) mesh.userData.instance = "water";
  stream.visible = surface.visible = pour.visible = false;
  const kit = new T.Group();
  parent.add(kit);
  kit.visible = false;
  const models = {
    cup: vessel("cup", material),
    pot: vessel("pot", material),
    bowl: vessel("bowl", material),
  };
  for (const key of names) kit.add(models[key].group);
  function column(
    mesh: T.Mesh,
    x: number,
    z: number,
    top: number,
    base: number,
    radius: number,
  ) {
    mesh.scale.set(radius, top - base, radius);
    mesh.position.set(x, (top + base) / 2, z);
  }
  return (spout: number, rate: number, litres: number, w?: Water) => {
    surface.visible = litres > 0;
    const depth = litres / 182;
    surface.scale.y = depth;
    surface.position.set(0, floor + depth / 2, 0.04);
    const height = (key: Vessel) =>
      bottom[key] +
      (vessels[key].height - bottom[key]) *
        ((w?.[key].volume ?? 0) / vessels[key].capacity);
    const point = outlet(spout);
    const target = w && underTap(w, spout);
    stream.visible = rate > 0;
    column(
      stream,
      point.x,
      point.z,
      1.1025,
      floor + (target ? height(target) : depth),
      Math.sqrt(rate),
    );
    kit.visible = !!w?.placed;
    pour.visible = false;
    if (!w?.placed) return;
    const motion = w.pour && pourPose(w.pour);
    for (const key of names) {
      const spec = vessels[key],
        { group, liquid } = models[key];
      group.position.set(vesselX(w, key), floor + spec.height / 2, spec.z);
      group.rotation.z = 0;
      const f = w[key].volume / spec.capacity;
      liquid.visible = f > 0;
      if (key === "cup") {
        liquid.rotation.x = 0;
        if (liquid.visible) cupSurface(liquid, f, motion?.angle ?? 0);
        continue;
      }
      liquid.position.y =
        bottom[key] + (spec.height - bottom[key]) * f - spec.height / 2;
      const r = key === "bowl" ? 0.039 + 0.044 * Math.sqrt(f) : spec.radius;
      liquid.scale.setScalar(r);
    }
    if (w.pour && motion) {
      const { x, y, z, angle, pouring } = motion;
      const { group } = models.cup;
      group.position.set(x, floor + 0.054 + y, z);
      group.rotation.z = -angle;
      const lip = new T.Vector3(Math.sign(angle) * 0.038, 0.054, 0)
        .applyQuaternion(group.quaternion)
        .add(group.position);
      pour.visible = pouring;
      column(pour, lip.x, lip.z, lip.y, floor + height(w.pour.target), 1);
    }
  };
}
