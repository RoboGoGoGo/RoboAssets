// This module runs in the local browser controlled by render-previews.mjs.
import { contactShadow } from "./ground.js";
import { motionMatrix } from "./geometry.js";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import {
  stageObject,
  studioLight,
  releaseObject,
  overview,
} from "./lighting.js";

const renderer = new T.WebGLRenderer({
  alpha: true,
  antialias: true,
  preserveDrawingBuffer: true,
});
const loader = new GLTFLoader();
const scene = new T.Scene();
studioLight(scene, renderer, 1024);
const shadow = contactShadow(renderer, scene);
const backdrop = new T.Color(0xf3f5f7);
const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.1, 20);
const vertex = new T.Vector3();
const matrix = new T.Matrix4();
const bounds = new T.Box3();

window.preview = async (
  glb,
  layout,
  vehicle,
  lids,
  adapter,
  patterns,
  travel = false,
  rear = false,
  ladle = false,
  direction,
) => {
  const bytes = Uint8Array.fromBase64(glb);
  const { scene: object } = await loader.parseAsync(bytes.buffer, "");
  // An open lid exposes the actual compartment design. Poses in the
  // published files are untouched, and every motion stays in joint limits.
  const nodes = new Map();
  if (lids.length)
    object.traverse((node) => nodes.set(node.userData.name ?? node.name, node));
  for (const joint of lids) {
    const pose = motionMatrix(
      joint,
      joint.fraction ??
        (travel
          ? ["presser_foot", "load_bed"].includes(joint.name)
            ? 0
            : joint.pivot && joint.travel > 6
              ? 0.31
              : 1
          : 0.98),
    );
    for (const member of joint.members) nodes.get(member).applyMatrix4(pose);
  }
  const { group, extent, base } = stageObject(object, patterns);
  scene.add(group);
  shadow.update(base);
  const width = layout ? 864 : 480,
    height = layout ? 576 : 360;
  if (renderer.domElement.width !== width) renderer.setSize(width, height);
  const eye = overview(extent, layout, vehicle, ladle);
  if (lids.length && !travel) eye.set(0.62, 2.8, 1.4);
  if (adapter) eye.set(0.32, 0.235, 1.28);
  if (rear) eye.set(-eye.x, Math.max(eye.y, 1.15), -eye.z);
  if (direction) eye.set(...direction);
  camera.position.copy(eye).setLength(6);
  camera.lookAt(0, 0, 0);
  camera.updateMatrixWorld();
  group.updateMatrixWorld();
  bounds.makeEmpty();
  // Fit projected vertices rather than padding every model to a sphere.
  group.traverse((node) => {
    if (!node.isMesh) return;
    const attr = node.geometry.getAttribute("position");
    matrix.multiplyMatrices(camera.matrixWorldInverse, node.matrixWorld);
    for (let i = 0; i < attr.count; i++) {
      bounds.expandByPoint(
        vertex.fromBufferAttribute(attr, i).applyMatrix4(matrix),
      );
    }
  });
  const size = bounds.getSize(new T.Vector3());
  const center = bounds.getCenter(new T.Vector3());
  const aspect = width / height;
  const half = Math.max(size.y / (layout ? 1.6 : 1.49), size.x / aspect / 1.62);
  camera.left = center.x - half * aspect;
  camera.right = center.x + half * aspect;
  camera.bottom = center.y - half * 1.04;
  camera.top = center.y + half * 0.96;
  camera.updateProjectionMatrix();
  scene.background = backdrop;
  renderer.render(scene, camera);
  scene.background = null;
  const image = renderer.domElement.toDataURL("image/webp", 0.88);
  if (
    renderer.getContext().isContextLost() ||
    !image.startsWith("data:image/webp;")
  )
    throw new Error("Preview renderer failed");
  releaseObject(group);
  return image.split(",")[1];
};
