import * as T from "three";
import { interactionPoints, type Asset } from "./assets.ts";
import { collider, motionMatrix, vector } from "./geometry.ts";
import { releaseObject, stageObject } from "./lighting.ts";

export type Pose = {
  fractions: Record<string, number>;
  explode: number;
  mode: "solid" | "wire" | "collision";
  selected: string;
  isolate: boolean;
};
type Piece = {
  node: T.Object3D;
  rest: T.Matrix4;
  link: string;
  offset: T.Vector3;
  collider: boolean;
  key: string;
};
export function createAssembly(asset: Asset, root: T.Object3D) {
  const { group, base, scale, center, extent } = stageObject(root);
  const native = asset.model;
  const nodes = new Map<string, T.Object3D>();
  const names = new Map<T.Object3D, string>();
  const pieces: Piece[] = [];
  const offsets = new Map<string, T.Vector3>();
  const wireframes = new Set<T.MeshStandardMaterial>();
  const materials = new Map<string, T.MeshStandardMaterial>();
  const points = native ? interactionPoints(native) : [];
  const markers = points.map(() => new T.Vector3());
  root.traverse((o) => {
    // GLTFLoader sanitizes names containing a period, but retains the source
    // names on userData. This matters for print.front and nested placements.
    nodes.set(o.userData.name ?? o.name, o);
    if (o instanceof T.Mesh) {
      for (const m of Array.isArray(o.material) ? o.material : [o.material])
        wireframes.add(m);
    }
  });
  function bind(
    key: string,
    node: T.Object3D,
    link: string,
    offset: T.Vector3,
    physical = false,
  ) {
    node.traverse((child) => {
      if (child instanceof T.Mesh) names.set(child, key);
    });
    node.updateMatrix();
    node.matrixAutoUpdate = false;
    pieces.push({
      node,
      link,
      rest: node.matrix.clone(),
      offset,
      collider: physical,
      key,
    });
    offsets.set(key, offset);
  }
  if (native) {
    // Contact envelopes are not necessarily visible meshes. Keep the two
    // graphs separate and attach colliders to the same moving links.
    for (const part of native.parts) {
      const offset = vector(part.center).sub(center);
      if (part.visible)
        bind(part.name, nodes.get(part.name)!, part.link, offset);
      if (part.collision) {
        if (!materials.has(part.link)) {
          const color =
            part.link === "fixed"
              ? 0x7c94aa
              : part.link === "body"
                ? 0x429687
                : 0xff753a;
          materials.set(
            part.link,
            new T.MeshStandardMaterial({
              color,
              roughness: 0.68,
              flatShading: true,
            }),
          );
        }
        const mesh = new T.Mesh(collider(part), materials.get(part.link));
        mesh.position.copy(vector(part.center));
        group.add(mesh);
        bind(part.name, mesh, part.link, offset, true);
      }
    }
    for (const mark of native.markings ?? []) {
      const part = native.parts.find((p) => p.name === mark.part)!;
      bind(
        part.name,
        nodes.get("print." + mark.name)!,
        part.link,
        offsets.get(part.name)!,
      );
    }
  } else {
    // Group transforms are relative to glTF's identity world node. Measure
    // their centres after normalization, then return to model-local units.
    group.updateMatrixWorld(true);
    for (const instance of asset.instances) {
      const node = nodes.get(instance.name)!;
      const offset = new T.Box3()
        .setFromObject(node, true)
        .getCenter(new T.Vector3())
        .divideScalar(scale);
      bind(instance.name, node, "", offset);
    }
  }

  const identity = new T.Matrix4();
  const bounds = new T.Box3(),
    selectedBounds = new T.Box3();
  function apply(pose: Pose) {
    const transforms = new Map(
      asset.joints.map((j) => [
        j.name,
        motionMatrix(j, pose.fractions[j.name] ?? 0),
      ]),
    );
    const physical = pose.mode === "collision";
    for (const material of wireframes)
      material.wireframe = pose.mode === "wire";
    for (const { node, link, rest, key, collider, offset } of pieces) {
      node.visible =
        collider === physical &&
        (!pose.isolate || !pose.selected || pose.selected === key);
      if (!node.visible) continue;
      node.matrix.copy(rest);
      if (pose.explode) {
        node.matrix.elements[12] += offset.x * pose.explode;
        node.matrix.elements[13] += offset.y * pose.explode;
        node.matrix.elements[14] += offset.z * pose.explode;
      }
      node.matrix.premultiply(transforms.get(link) ?? identity);
      node.matrixWorldNeedsUpdate = true;
    }
    group.updateMatrixWorld(true);
    bounds.makeEmpty();
    selectedBounds.makeEmpty();
    group.traverseVisible((node) => {
      if (!(node instanceof T.Mesh)) return;
      bounds.expandByObject(node, true);
      if (names.get(node) === pose.selected)
        selectedBounds.expandByObject(node, true);
    });
    points.forEach((site, i) => {
      const point = markers[i].copy(vector(site.position));
      const offset = offsets.get(site.part);
      if (offset) point.addScaledVector(offset, pose.explode);
      point
        .applyMatrix4(transforms.get(site.link) ?? identity)
        .applyMatrix4(group.matrixWorld);
    });
  }
  return {
    group,
    scale,
    base,
    extent,
    bounds,
    selectedBounds,
    names,
    markers,
    apply,
    dispose() {
      releaseObject(group);
    },
  };
}
