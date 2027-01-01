import { interactionPoints, type Asset, type Part } from "./assets.ts";
import type { Vec3 } from "./catalog.ts";
import type { Edits } from "./edits.ts";

export type GripTarget = {
  left: Vec3;
  right: Vec3;
  span: number;
  mass: number;
  friction: number;
};

export function gripTarget(
  model: NonNullable<Asset["model"]>,
  proxy: Part,
  edits?: Edits,
): GripTarget | undefined {
  if (
    !proxy.collision ||
    proxy.link !== "body" ||
    !(proxy.mass > 0) ||
    model.joints.length
  )
    return;
  const k = edits?.scale ?? 1;
  const sites = new Map(
    interactionPoints(model).map((s) => [
      s.name,
      s.position.map((x) => x * k) as Vec3,
    ]),
  );
  for (const [a, b] of [
    ["grasp_left", "grasp_right"],
    ["left_side", "right_side"],
  ]) {
    const left = sites.get(a),
      right = sites.get(b);
    if (!left || !right || Math.abs(left[2] - right[2]) > 1e-8) continue;
    const span = Math.hypot(...left.map((v, i) => v - right[i]));
    if (span > 1e-6)
      return {
        left,
        right,
        span,
        mass: proxy.mass * k ** 3,
        friction: edits?.friction[proxy.name] ?? proxy.friction,
      };
  }
}

export type GripSettings = {
  opening: number;
  force: number;
  padFriction: number;
  height: number;
};
export type GripFrame = {
  gap: number;
  lift: number;
  height: number;
  velocity: number;
  frictionForce: number;
  state: "open" | "holding" | "slipping" | "lost" | "released" | "blocked";
};
export const gripDt = 0.005,
  padHeight = 0.012;

// Same guided contact law and trajectory as roboassets.ParallelGrip.
// Forces are per jaw. Coefficients combine by geometric mean.
export function simulateGrip(
  target: GripTarget,
  { opening, force, padFriction, height }: GripSettings,
) {
  const { mass, span, friction } = target;
  if (
    ![opening, force, padFriction, height, mass, span, friction].every(
      (x) => Number.isFinite(x) && x >= 0,
    ) ||
    !opening ||
    !mass ||
    !span ||
    !height ||
    height > 0.5
  )
    throw Error("Invalid grip trial");
  const fits = span <= opening + 1e-10;
  const traction = 2 * Math.sqrt(friction * padFriction);
  const capacity = fits ? traction * force : 0;
  let peak = 0;
  const frames: GripFrame[] = [
    {
      gap: opening,
      lift: 0,
      height: 0,
      velocity: 0,
      frictionForce: 0,
      state: fits ? "open" : "blocked",
    },
  ];
  let lost = false;
  for (let i = 1; i <= 400; i++) {
    const prev = frames[i - 1];
    const closed = fits && i >= 50 && i <= 280;
    const closure = Math.max(0, Math.min(1, i / 50, (330 - i) / 50));
    const gap = closed ? span : opening - Math.max(0, opening - span) * closure;
    const u = Math.max(0, Math.min(1, (i - 50) / 150));
    const lift = height * u * u * (3 - 2 * u);
    if (closed) {
      // Force needed to follow the commanded motion, independent of any
      // slip in the actual trial. The static minimum ignores acceleration.
      const acceleration =
        (lift - 2 * prev.lift + frames[i - 2].lift) / (gripDt * gripDt);
      peak = Math.max(peak, Math.abs(9.81 + acceleration) * mass);
    }
    let velocity = prev.velocity - 9.81 * gripDt;
    let frictionForce = 0;
    if (closed && !lost) {
      const demand = (((lift - prev.lift) / gripDt - velocity) * mass) / gripDt;
      frictionForce = Math.max(-capacity, Math.min(capacity, demand));
      velocity += (frictionForce * gripDt) / mass;
    }
    const z = Math.max(0, prev.height + velocity * gripDt);
    if (z === 0) velocity = 0;
    const slip = Math.abs(lift - z);
    if (closed && slip > padHeight / 2) lost = true;
    const state = !fits
      ? "blocked"
      : i < 50
        ? "open"
        : i > 280
          ? "released"
          : lost
            ? "lost"
            : slip > 1e-8
              ? "slipping"
              : "holding";
    frames.push({ gap, lift, height: z, velocity, frictionForce, state });
  }
  const liftForce = fits && traction > 0 ? peak / traction : Infinity;
  return { fits, capacity, frames, liftForce };
}
