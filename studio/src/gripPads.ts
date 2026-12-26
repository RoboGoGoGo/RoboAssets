import * as T from "three";
import { vector } from "./geometry.ts";
import { padHeight, type GripFrame, type GripTarget } from "./grip.ts";

// Mark the two contact patches, without implying a collision-free finger path.
export function gripPads() {
  const group = new T.Group();
  const pad = new T.BoxGeometry(0.004, padHeight, 0.012);
  const rubber = new T.MeshStandardMaterial({
    color: 0x193543,
    roughness: 0.88,
  });
  const back = new T.BoxGeometry(0.006, padHeight, 0.012);
  const finish = new T.MeshStandardMaterial({
    color: 0xef682c,
    metalness: 0.22,
    roughness: 0.42,
  });
  const jaws = [-1, 1].map((sign) => {
    const jaw = new T.Group();
    const contact = new T.Mesh(pad, rubber),
      support = new T.Mesh(back, finish);
    contact.position.x = sign * 0.002;
    support.position.x = sign * 0.007;
    jaw.add(contact, support);
    group.add(jaw);
    return jaw;
  });
  function place(target: GripTarget, frame: GripFrame) {
    const a = vector(target.left),
      b = vector(target.right);
    group.position.lerpVectors(a, b, 0.5);
    group.position.y += frame.lift;
    const axis = b.sub(a).normalize();
    group.rotation.y = Math.atan2(-axis.z, axis.x);
    jaws[0].position.x = -frame.gap / 2;
    jaws[1].position.x = frame.gap / 2;
    group.visible = frame.state !== "blocked";
  }
  return {
    group,
    place,
    dispose() {
      group.removeFromParent();
      for (const x of [pad, back, rubber, finish]) x.dispose();
    },
  };
}
