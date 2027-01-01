import tests from "../data/tool-tests.json" with { type: "json" };
import type { Asset, Joint } from "./assets";
import { motionMatrix, vector } from "./geometry.ts";
import type { Vec3 } from "./catalog";

export type ToolTest = {
  joint: Joint;
  dt: number;
  samples: number[];
  release: number;
  disc: Vec3;
  sha256: string;
};

export function toolTest(name: string, model: Asset["model"]) {
  if (!Object.hasOwn(tests, name) || model?.name !== name) return;
  const test = tests[name as keyof typeof tests] as ToolTest;
  if (
    test.joint.members.every((key) =>
      model.parts.some((p) => p.visible && p.name === key),
    )
  )
    return test;
}

export function leverMotion(test: ToolTest, frame: number) {
  return motionMatrix(test.joint, test.samples[frame] ?? 0);
}

export function plateRise(test: ToolTest, frame: number) {
  const disc = vector(test.disc);
  return (
    (disc.clone().applyMatrix4(leverMotion(test, frame)).y - disc.y) * 1000
  );
}
