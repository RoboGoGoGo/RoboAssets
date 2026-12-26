import type { Asset, FixtureJoint } from "./assets.ts";
import { vector } from "./geometry.ts";

// Fixed-base joints use the same Y-up conversion as the rendered links.
// Compute the gravity torque coefficients once, in the zero pose.
function fixture(asset: Asset, joint: FixtureJoint, behavior: string | null) {
  const axis = vector(joint.axis);
  const pivot = joint.pivot && vector(joint.pivot);
  let mass = 0,
    inertia = 0,
    cosine = 0,
    sine = 0;
  for (const part of asset.model!.parts) {
    if (part.link !== joint.name || !part.collision) continue;
    mass += part.mass;
    if (!pivot) continue;
    const [a, b, c] = part.size;
    // RoboPhysics fixtures bound cylinders by boxes.
    const size = c === undefined ? [2 * a, b, 2 * a] : [a, c, b];
    const central =
      b === undefined
        ? 0.4 * a * a
        : size.reduce(
            (sum, d, i) => sum + ((1 - axis.getComponent(i) ** 2) * d * d) / 12,
            0,
          );
    const lever = axis.clone().cross(vector(part.center).sub(pivot));
    inertia += part.mass * (central + lever.lengthSq());
    cosine -= 9.81 * part.mass * lever.y;
    sine -= 9.81 * part.mass * axis.clone().cross(lever).y;
  }
  const { name, travel, resistance } = joint;
  let damping = joint.damping,
    stiffness = 0,
    preload = 0;
  // Mechanical return springs from roboassets.systems and powered.
  if (joint.spring) {
    stiffness = joint.spring.stiffness;
    preload = -stiffness * joint.spring.rest;
    damping += joint.spring.damping;
  } else if (behavior === "spring_press" && name === "stamp") {
    stiffness = 10 / travel;
    preload = mass * 9.81 + resistance + 0.6;
    damping += 4;
  } else if (
    (behavior === "signal" && name === "control") ||
    (behavior === "latched" && name === "release") ||
    (behavior === "spring_water" && name === "valve")
  ) {
    stiffness = (pivot ? 1.5 : 12) / travel;
    preload = pivot ? 1.5 * 0.14 : 12 * 0.04 + mass * 9.81;
    damping += pivot ? 0.12 : 2;
  } else if (asset.name === "motorized_slider" && name === "carriage") {
    stiffness = 15;
    damping += 3;
  } else if (asset.name === "morse_key" && name === "control") {
    stiffness = 650;
    preload = 0.26;
    damping += 1;
  } else if (asset.name === "bench_screw_press" && name === "shaft") {
    stiffness = 0.002;
    preload = 0.008;
  }
  return {
    name,
    travel,
    resistance,
    damping,
    stiffness,
    inertia: pivot ? inertia : mass,
    load(q: number) {
      const gravity = pivot
        ? cosine * Math.cos(q) + sine * Math.sin(q)
        : -mass * 9.81 * axis.y;
      return gravity - preload - stiffness * q;
    },
  };
}

export const dt = 0.002;

export function mechanism(
  asset: Asset,
  behavior: string | null,
  driver: FixtureJoint,
) {
  const travel = driver.travel;
  const screw = asset.name === "bench_screw_press" && driver.name !== "control";
  const links = asset
    .model!.joints.filter(
      (j) =>
        j.name === driver.name ||
        behavior === "paired" ||
        (screw && j.name !== "control"),
    )
    .map((j) => fixture(asset, j, behavior));
  // Shared fraction of travel, with inertia and damping reflected onto the driver.
  let inertia = 0,
    damping = 0,
    resistance = 0;
  for (const j of links) {
    const ratio = j.travel / travel;
    inertia += ratio ** 2 * j.inertia;
    damping += ratio ** 2 * (j.damping + dt * j.stiffness);
    resistance += ratio * j.resistance;
  }
  function load(q: number) {
    return links.reduce(
      (sum, j) => sum + (j.load((q * j.travel) / travel) * j.travel) / travel,
      0,
    );
  }
  const suggested =
    resistance +
    Math.max(Math.abs(load(0)), Math.abs(load(travel))) +
    travel * (10 * inertia + 2 * damping);
  return {
    suggested: Number((suggested * 1.05).toPrecision(2)),
    names: links.map((j) => j.name),
    inertia,
    step(q: number, v: number, effort: number) {
      const momentum = inertia * v + dt * (effort + load(q));
      // Dry friction can arrest motion but cannot reverse it.
      const speed =
        (Math.sign(momentum) *
          Math.max(0, Math.abs(momentum) - dt * resistance)) /
        (inertia + dt * damping);
      const next = q + dt * speed;
      if (next <= 0) return { q: 0, v: 0 };
      if (next >= travel) return { q: travel, v: 0 };
      return { q: next, v: speed };
    },
  };
}
