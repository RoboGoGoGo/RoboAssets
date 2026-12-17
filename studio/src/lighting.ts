import * as T from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// Normalize the longest axis to two scene units for consistent shadow precision
// from a small fastener to a whole building. The original mesh units stay intact.
export function stageObject(object: T.Object3D) {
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
  return { group, scale, center, extent, base: (-extent.y * scale) / 2 };
}

export function studioLight(
  scene: T.Scene,
  renderer: T.WebGLRenderer,
  shadowSize: number,
) {
  const room = new RoomEnvironment();
  const generator = new T.PMREMGenerator(renderer);
  const environment = generator.fromScene(room, 0.04);
  room.dispose();
  generator.dispose();
  scene.environment = environment.texture;
  scene.environmentIntensity = 0.48;
  // Keep pale casings below display white under the key and rim lights.
  renderer.toneMapping = T.NeutralToneMapping;
  renderer.toneMappingExposure = 0.9;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  const key = new T.DirectionalLight(0xfff6ec, 1.85);
  key.position.set(-3, 7, 4);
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
  const rim = new T.DirectionalLight(0xe1efff, 1.1);
  rim.position.set(1, 2, -4);
  scene.add(key, new T.HemisphereLight(0xf7fbff, 0xfff3de, 0.72), rim);
  return {
    dispose() {
      key.shadow.dispose();
      environment.dispose();
    },
  };
}

export function overview(extent: T.Vector3, layout: boolean, vehicle: boolean) {
  const { x, y, z } = extent;
  const high = y < 0.42 * Math.max(x, z);
  if (layout) return new T.Vector3(0.64, high ? 1.18 : 0.9, 1.35);
  if (vehicle) return new T.Vector3(-0.92, 0.64, 1.36);
  return new T.Vector3(z > 1.5 * x ? 1.22 : 0.68, high ? 1.05 : 0.6, 1.28);
}

export function releaseObject(object: T.Object3D) {
  object.removeFromParent();
  const materials = new Set<T.Material>();
  object.traverse((node) => {
    if (node instanceof T.Mesh || node instanceof T.Line) {
      node.geometry.dispose();
      for (const m of Array.isArray(node.material)
        ? node.material
        : [node.material])
        materials.add(m);
    }
  });
  for (const material of materials) {
    for (const value of Object.values(material)) {
      if (value instanceof T.Texture) {
        value.image?.close?.();
        value.dispose();
      }
    }
    material.dispose();
  }
}
