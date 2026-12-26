import R from "@dimforge/rapier3d-compat";
import { interactionPoints, type Asset } from "./assets.ts";

const ready = R.init();
export type Face = "front" | "back";
export type Tool = NonNullable<Asset["model"]>;

// Native coordinates, metres and seconds. Isolate impact from gravity and
// table friction. Each visible member contributes a box to the rigid body.
export async function strike(model: Tool, face: Face) {
  await ready;
  const sign = face === "front" ? -1 : 1;
  const [x, y, z] = interactionPoints(model).find(
    (p) => p.name === "strike_" + face,
  )!.position;
  const start = y + sign * 0.024;
  const world = new R.World({ x: 0, y: 0, z: 0 });
  try {
    world.timestep = 0.001;
    world.lengthUnit = 0.1;
    const tool = world.createRigidBody(
      R.RigidBodyDesc.dynamic().setLinvel(0, sign * 0.8, 0),
    );
    const members = model.parts.filter((p) => p.visible);
    const mass = model.parts.find((p) => p.collision)!.mass;
    const volume = members.reduce(
      (sum, p) => sum + p.size[0] * p.size[1] * p.size[2],
      0,
    );
    for (const p of members) {
      const [a, b, c] = p.size;
      world.createCollider(
        R.ColliderDesc.cuboid(a / 2, b / 2, c / 2)
          .setTranslation(...p.center)
          .setDensity(mass / volume)
          .setFriction(p.friction),
        tool,
      );
    }
    const block = world.createRigidBody(
      R.RigidBodyDesc.dynamic().setTranslation(x, start, z),
    );
    world.createCollider(
      R.ColliderDesc.cuboid(0.007, 0.014, 0.007).setMass(0.06),
      block,
    );
    const frames = [{ travel: 0, speed: 0 }];
    for (let ms = 1; ms <= 60; ms++) {
      world.step();
      frames.push({
        travel: sign * (block.translation().y - start) * 1000,
        speed: sign * block.linvel().y,
      });
    }
    return frames;
  } finally {
    world.free();
  }
}
