import R from "@dimforge/rapier3d-compat";
import type { Part } from "./assets.ts";

export type DropSettings = { height: number; tilt: number; friction: number };
export type DropFrame = {
  position: R.Vector;
  rotation: R.Rotation;
  speed: number;
};
const ready = R.init();
export const hz = 480;

// Simulate in metres in the viewer's Y-up basis, before display scaling.
// Height is clearance under the tilted proxy, independent of the mesh origin.
export async function simulateDrop(
  part: Part,
  { height, tilt, friction }: DropSettings,
) {
  await ready;
  const [a, b, c] = part.size;
  const angle = (tilt * Math.PI) / 180;
  const reach =
    b === undefined
      ? a
      : (c === undefined ? a : a / 2) * Math.abs(Math.sin(angle)) +
        ((c ?? b) / 2) * Math.abs(Math.cos(angle));
  const shape =
    c !== undefined
      ? R.ColliderDesc.cuboid(a / 2, c / 2, b / 2)
      : b !== undefined
        ? R.ColliderDesc.cylinder(b / 2, a)
        : R.ColliderDesc.ball(a);
  const world = new R.World({ x: 0, y: -9.81, z: 0 });
  try {
    world.timestep = 1 / hz;
    // On slender boxes, scale contact tolerances to the footprint.
    // Full height can leave the base rocking. Keep a centimetre floor so
    // millimetre-thin keys can still reach free-fall speed before impact.
    world.lengthUnit =
      c !== undefined && c > 5 * Math.min(a, b)
        ? Math.max(0.01, Math.min(a, b))
        : Math.max(...part.size);
    const body = world.createRigidBody(
      R.RigidBodyDesc.dynamic()
        .setTranslation(0, height + reach, 0)
        .setRotation({
          x: 0,
          y: 0,
          z: Math.sin(angle / 2),
          w: Math.cos(angle / 2),
        })
        .setCcdEnabled(true),
    );
    // Multiply square roots to match the native geometric-mean friction rule.
    world.createCollider(
      shape
        .setMass(part.mass)
        .setFriction(Math.sqrt(part.friction))
        .setFrictionCombineRule(R.CoefficientCombineRule.Multiply),
      body,
    );
    world.createCollider(
      new R.ColliderDesc(new R.HalfSpace({ x: 0, y: 1, z: 0 })).setFriction(
        Math.sqrt(friction),
      ),
    );
    const frames: DropFrame[] = [];
    for (let i = 0; i <= 3 * hz; i++) {
      if (i) world.step();
      const { x, y, z } = body.linvel();
      frames.push({
        position: body.translation(),
        rotation: body.rotation(),
        speed: Math.hypot(x, y, z),
      });
      if (body.isSleeping()) break;
    }
    return frames;
  } finally {
    world.free();
  }
}
