import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { interactionPoints, type Asset, type Sample } from "./assets.ts";
import { collider, vector } from "./geometry.ts";
import { releaseObject, stageObject } from "./lighting.ts";
import { linkTransforms, sampleAt } from "./pose.ts";

function testPiece(sample: Sample) {
  const [a, b, c] = sample.size;
  const shape = sample.profile
    ? new T.LatheGeometry(
        sample.profile.map(([r, z]) => new T.Vector2(r, z)),
        64,
      )
    : c !== undefined
      ? new RoundedBoxGeometry(a, c, b, 3, Math.min(a, b, c, 0.009) * 0.15)
      : b !== undefined
        ? new T.CylinderGeometry(a, a, b, 64)
        : new T.SphereGeometry(a, 48, 32);
  const [r, g, blue] = sample.rgb;
  const color = new T.Color().setRGB(
    r / 255,
    g / 255,
    blue / 255,
    T.SRGBColorSpace,
  );
  const piece = new T.Mesh(
    shape,
    new T.MeshStandardMaterial({ color, roughness: 0.38 }),
  );
  piece.name = sample.name;
  piece.castShadow = piece.receiveShadow = true;
  piece.position.copy(vector(sample.center));
  piece.visible = false;
  return piece;
}

export type Pose = {
  roomView?: string;
  hideSample?: boolean;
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
  const { group, base, scale, center, extent, metalDetail } = stageObject(
    root,
    asset.patterns,
  );
  const native = asset.model;
  const floatingBase =
    asset.rig && native?.parts.some((p) => p.link === "body");
  const restingHeight = group.position.y;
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

  // Room GLBs nest member meshes under their own instance. The instance
  // root is already bound above. Keep an immutable local rest matrix for
  // each additional articulated member, even when several views share it.
  const neutral = new Map<T.Object3D, T.Matrix4>();
  const views = new Map(
    (asset.roomViews ?? []).map((view) => {
      const moves = view.moves.flatMap(({ matrix, nodes: ids }) => {
        const transform = new T.Matrix4().fromArray(matrix);
        return ids.map((id) => {
          const node = nodes.get(id);
          if (!node) throw new Error("Missing pose member " + id);
          if (node.matrixAutoUpdate) {
            node.updateMatrix();
            node.matrixAutoUpdate = false;
            neutral.set(node, node.matrix.clone());
          }
          return { node, transform };
        });
      });
      return [view.title, moves] as const;
    }),
  );
  // Test pieces stay outside the selectable and downloadable model tree.
  const samples = new Map(
    Object.entries(asset.rig?.samples ?? {}).map(([name, spec]) => {
      const mesh = testPiece(spec);
      group.add(mesh);
      return [name, mesh] as const;
    }),
  );
  const identity = new T.Matrix4();
  const bounds = new T.Box3(),
    selectedBounds = new T.Box3();
  function apply(pose: Pose) {
    group.position.y = restingHeight;
    const transforms = linkTransforms(asset, pose.fractions);
    const currentSample =
      !pose.hideSample &&
      !pose.explode &&
      !pose.isolate &&
      pose.mode === "solid" &&
      sampleAt(asset, pose.fractions);
    for (const [name, mesh] of samples) mesh.visible = currentSample === name;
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
    for (const [node, rest] of neutral) {
      node.matrix.copy(rest);
      node.matrixWorldNeedsUpdate = true;
    }
    for (const { node, transform } of views.get(pose.roomView ?? "") ?? []) {
      node.matrix.premultiply(transform);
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
    // Floating-base robot poses are authored relative to the torso. Keep
    // their lowest visible support on the ground while bending the legs.
    if (floatingBase && !pose.explode && !pose.isolate && !bounds.isEmpty()) {
      const lift = new T.Vector3(0, base - bounds.min.y, 0);
      group.position.add(lift);
      group.updateMatrixWorld(true);
      bounds.translate(lift);
      selectedBounds.translate(lift);
    }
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
    get sample() {
      return Array.from(samples.values()).find((m) => m.visible);
    },
    names,
    markers,
    apply,
    metalDetail,
    dispose() {
      // Reattach any suspended roughness map so releaseObject disposes it.
      metalDetail?.(true);
      releaseObject(group);
    },
  };
}
