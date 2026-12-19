import * as T from "three";
import type { Asset, Part } from "./assets.ts";
import { vector } from "./geometry.ts";

// Mirror roboassets.Vehicle using native Z-up metres, with -X forward.
// Each road wheel consists of the tire, rim and hub on the same half axle.
export function roadWheels(asset: Asset) {
  const groups = new Map<string, Part[]>();
  for (const part of asset.model!.parts) {
    if (!part.visible || part.round_axis !== "y") continue;
    const [x, y] = part.center;
    const key = x + "/" + Math.sign(y);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(part);
  }
  const wheels = Array.from(groups.values(), (parts) => {
    const tire = parts.reduce((a, b) => (a.size[0] > b.size[0] ? a : b));
    return {
      parts,
      center: tire.center,
      radius: tire.size[0] / 2,
      roll: 0,
      steering: 0,
    };
  });
  const axles = [...new Set(wheels.map((w) => w.center[0]))].sort(
    (a, b) => a - b,
  );
  const front = axles[0];
  const rear = axles.slice(1).reduce((a, b) => a + b, 0) / (axles.length - 1);
  return { wheels, front, rear };
}

export function travel(
  gear: ReturnType<typeof roadWheels>,
  pose: { x: number; y: number; yaw: number },
  distance: number,
  steering: number,
) {
  const { wheels, front, rear } = gear;
  const tangent = Math.tan(steering);
  const curvature = tangent / (rear - front);
  const angle = distance * curvature;
  const half = angle / 2;
  const chord = distance * (half ? Math.sin(half) / half : 1);
  const yaw = pose.yaw;
  pose.x +=
    rear * (Math.cos(yaw) - Math.cos(yaw + angle)) -
    chord * Math.cos(yaw + half);
  pose.y +=
    rear * (Math.sin(yaw) - Math.sin(yaw + angle)) -
    chord * Math.sin(yaw + half);
  pose.yaw += angle;
  for (const w of wheels) {
    const [x, y] = w.center;
    const forward = 1 + curvature * y;
    const lateral = x === front ? tangent : 0;
    w.steering = Math.atan2(lateral, forward);
    w.roll -= (distance * Math.hypot(forward, lateral)) / w.radius;
  }
}

export type Command = "forward" | "reverse" | "left" | "right" | "brake";
const approach = (value: number, target: number, delta: number) =>
  value + T.MathUtils.clamp(target - value, -delta, delta);

export function createDrive(
  asset: Asset,
  root: T.Object3D,
  invalidate: () => void,
) {
  const gear = roadWheels(asset);
  const pose = { x: 0, y: 0, yaw: 0 };
  // fleet._lights uses the same 60 x 95 mm lamp cross-section on all road
  // vehicles. Isolate the lenses from shared paint and plate materials.
  const lamps = asset
    .model!.parts.filter(
      (p) => p.visible && p.size[0] === 0.06 && p.size[2] === 0.095,
    )
    .map((part) => {
      const node = root.getObjectByName(part.name) as T.Mesh<
        T.BufferGeometry,
        T.MeshStandardMaterial
      >;
      const original = node.material;
      const lens = original.clone();
      const rear = part.center[0] > 0;
      lens.emissive.setHex(rear ? 0xff1204 : 0xfff4d9);
      lens.emissiveIntensity = rear ? 0.15 : 1.6;
      return { node, original, lens, rear };
    });
  const keys = new Set<Command>();
  const joints = gear.wheels.map((wheel) => {
    const members = wheel.parts.map((part) => {
      const node = root.getObjectByName(part.name)!;
      return { node, rest: node.matrix.clone() };
    });
    const rim = [...wheel.parts].sort((a, b) => b.size[0] - a.size[0])[1];
    const side = Math.sign(rim.center[1]);
    const offset = rim.center[1] - wheel.center[1] + (side * rim.size[1]) / 2;
    return { members, wheel, pivot: vector(wheel.center), offset };
  });
  // The released hubs are rotationally symmetric. One instanced draw of lug
  // nuts makes rolling visible without editing the model or collision mesh.
  const bolts = new T.InstancedMesh(
    new T.CylinderGeometry(1, 1, 1, 6),
    new T.MeshStandardMaterial({
      color: 0x424750,
      metalness: 0.7,
      roughness: 0.36,
    }),
    joints.length * 5,
  );
  bolts.frustumCulled = false;
  const transform = new T.Matrix4(),
    temp = new T.Matrix4();
  const size = new T.Vector3();
  function sync() {
    root.rotation.y = pose.yaw;
    let i = 0;
    for (const { members, wheel, pivot, offset } of joints) {
      transform
        .makeRotationY(wheel.steering)
        .multiply(temp.makeRotationZ(-wheel.roll))
        .setPosition(pivot);
      for (let j = 0; j < 5; j++) {
        const a = (2 * Math.PI * j) / 5,
          r = wheel.radius;
        temp
          .makeRotationX(Math.PI / 2)
          .scale(size.set(0.043 * r, 0.04 * r, 0.043 * r))
          .setPosition(0.38 * r * Math.cos(a), 0.38 * r * Math.sin(a), -offset);
        bolts.setMatrixAt(i++, temp.premultiply(transform));
      }
      transform.multiply(temp.makeTranslation(-pivot.x, -pivot.y, -pivot.z));
      for (const { node, rest } of members) {
        node.matrix.multiplyMatrices(transform, rest);
        node.matrixWorldNeedsUpdate = true;
      }
    }
    bolts.instanceMatrix.needsUpdate = true;
  }
  let speed = 0,
    steering = 0,
    odometer = 0;
  function stop() {
    keys.clear();
    speed = 0;
    invalidate();
  }
  function reset(active: boolean) {
    stop();
    steering = odometer = pose.x = pose.y = pose.yaw = 0;
    for (const w of gear.wheels) w.roll = w.steering = 0;
    for (const { node, original, lens } of lamps)
      node.material = active ? lens : original;
    if (active) root.add(bolts);
    else bolts.removeFromParent();
    sync();
  }
  return {
    pose,
    reset,
    stop,
    output: null as HTMLOutputElement | null,
    input(key: Command, down: boolean) {
      if (down) keys.add(key);
      else keys.delete(key);
      invalidate();
    },
    tick(dt: number) {
      const throttle =
        Number(keys.has("forward")) - Number(keys.has("reverse"));
      const turn = Number(keys.has("left")) - Number(keys.has("right"));
      const old = steering;
      steering = approach(steering, turn * T.MathUtils.degToRad(32), dt * 1.4);
      speed = keys.has("brake")
        ? 0
        : approach(
            speed,
            throttle * (throttle > 0 ? 6 : 3),
            dt * (throttle ? 3 : 5),
          );
      for (const { lens, rear } of lamps)
        if (rear) lens.emissiveIntensity = keys.has("brake") ? 2 : 0.15;
      const distance = speed * dt;
      if (distance || steering !== old) {
        travel(gear, pose, distance, steering);
        odometer += Math.abs(distance);
        sync();
      }
      if (this.output)
        this.output.value =
          (speed * 3.6).toFixed(1) +
          " km/h · " +
          odometer.toFixed(1) +
          " m · " +
          Math.round(Math.abs(T.MathUtils.radToDeg(steering))) +
          "°" +
          (steering > 0 ? " L" : steering < 0 ? " R" : "");
      if (speed || steering !== old) invalidate();
      return steering !== old || (distance !== 0 && steering !== 0);
    },
    dispose() {
      bolts.removeFromParent();
      for (const { node, original, lens } of lamps) {
        node.material = original;
        lens.dispose();
      }
      bolts.dispose();
      bolts.geometry.dispose();
      bolts.material.dispose();
    },
  };
}
