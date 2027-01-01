import * as T from "three";
import { applyFinishes, type Pattern } from "./finishes.ts";

// Normalize the longest axis to two scene units for consistent shadow precision
// from a small fastener to a whole building. The original mesh units stay intact.
export function stageObject(
  object: T.Object3D,
  patterns?: Record<string, Pattern>,
) {
  const metalDetail = applyFinishes(object, patterns ?? {});
  const box = new T.Box3().setFromObject(object, true);
  const center = box.getCenter(new T.Vector3());
  const extent = box.getSize(new T.Vector3());
  const scale = 2 / Math.max(extent.x, extent.y, extent.z);
  const group = new T.Group();
  group.add(object);
  group.scale.setScalar(scale);
  group.position.copy(center).multiplyScalar(-scale);
  object.traverse((node) => {
    if (node instanceof T.Mesh) {
      node.castShadow = node.receiveShadow = true;
    }
  });
  return {
    group,
    scale,
    center,
    extent,
    metalDetail,
    base: (-extent.y * scale) / 2,
  };
}

export function studioLight(
  scene: T.Scene,
  renderer: T.WebGLRenderer,
  shadowSize: number,
) {
  // Bake broad highlights and bounce light into the existing prefiltered
  // environment. Only the shadow-casting key is evaluated as a direct light.
  const room = new T.Scene();
  room.background = new T.Color().setRGB(0.115, 0.13, 0.16);
  const panel = new T.PlaneGeometry();
  function softbox(
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    color: number,
    power: number,
  ) {
    const material = new T.MeshBasicMaterial({ color });
    material.color.multiplyScalar(power);
    const card = new T.Mesh(panel, material);
    card.position.set(x, y, z);
    card.scale.set(w, h, 1);
    card.lookAt(0, 0, 0);
    room.add(card);
  }
  softbox(-4, 5, 3, 5, 4, 0xfff5e8, 4.7);
  softbox(4, 2, -4, 2, 7, 0xdceaff, 5.2);
  softbox(-4, 1, -4, 4, 5, 0xe2edff, 2.7);
  softbox(2, 1, 5, 2, 5, 0xffffff, 2.2);
  softbox(0, -3, 0, 12, 12, 0xfff5eb, 0.44);
  const generator = new T.PMREMGenerator(renderer);
  const environment = generator.fromScene(room, 0.04);
  releaseObject(room);
  generator.dispose();
  scene.environment = environment.texture;
  renderer.toneMapping = T.NeutralToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  const key = new T.DirectionalLight(0xfff6ec, 2.3);
  key.position.set(-4, 7, 3);
  key.castShadow = true;
  key.shadow.mapSize.set(shadowSize, shadowSize);
  Object.assign(key.shadow.camera, {
    near: 0.1,
    far: 18,
    left: -2,
    right: 2,
    bottom: -2,
    top: 2,
  });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = 0.002;
  key.shadow.radius = 4;
  scene.add(key);
  return {
    dispose() {
      key.shadow.dispose();
      environment.dispose();
    },
  };
}

export function overview(
  extent: T.Vector3,
  layout: boolean,
  vehicle: boolean,
  ladle = false,
) {
  const { x, y, z } = extent;
  const high = y < 0.42 * Math.max(x, z);
  if (layout) return new T.Vector3(0.64, high ? 1.18 : 0.9, 1.35);
  if (vehicle) return new T.Vector3(-0.92, 0.64, 1.36);
  // The lip faces the handle when resting. Look into the bowl from that side.
  if (ladle) return new T.Vector3(-1.22, 1.15, -1.28);
  return new T.Vector3(z > 1.5 * x ? 1.22 : 0.68, high ? 1.05 : 0.6, 1.28);
}

export function releaseObject(object: T.Object3D) {
  object.removeFromParent();
  const materials = new Set<T.Material>();
  const textures = new Set<T.Texture>();
  object.traverse((node) => {
    if (node instanceof T.Mesh || node instanceof T.Line) {
      if (node instanceof T.InstancedMesh) node.dispose();
      node.geometry.dispose();
      for (const m of Array.isArray(node.material)
        ? node.material
        : [node.material])
        materials.add(m);
    }
  });
  for (const material of materials) {
    for (const value of Object.values(material)) {
      if (value instanceof T.Texture && !textures.has(value)) {
        textures.add(value);
        value.image?.close?.();
        value.dispose();
      }
    }
    material.dispose();
  }
}
