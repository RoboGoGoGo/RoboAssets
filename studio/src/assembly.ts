import { makeCleaner, type CleanerTest } from "./cleanerTest.ts";
import { makeWheel, wheelTest } from "./wheelTest.ts";
import { makePress, pressTest } from "./pressTest.ts";
import { makeTongs, type TongsRun } from "./tongsTest.ts";
import { makeSqueeze, type SqueezeTest } from "./squeezeTest.ts";
import { makePeel, type PeelTest } from "./peelTest.ts";
import { toolTest, leverMotion } from "./toolTests.ts";
import { makeStrip, slideTest } from "./slideTest.ts";
import { editableSurfaces } from "./surfaces.ts";
import type { Edits } from "./edits.ts";
import { applianceDetails } from "./applianceDetails.ts";
import type { Device } from "../../browser/devices.ts";
import { instrument, type Feedback } from "./instrument.ts";
import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import {
  flatware,
  interactionPoints,
  type Asset,
  type Sample,
} from "./assets.ts";
import { collider, vector } from "./geometry.ts";
import { produce } from "./produce.ts";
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
  toolFrame?: number;
  toolVariety?: string;
  edits?: Edits;
  feedback?: Feedback;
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
export function createAssembly(
  asset: Asset,
  root: T.Object3D,
  device?: Device,
) {
  const { group, base, scale, center, extent, metalDetail } = stageObject(
    root,
    asset.patterns,
  );
  const native = asset.model;
  const tool = native && toolTest(native.name, native);
  const floatingBase =
    asset.rig && native?.parts.some((p) => p.link === "body");
  const restingHeight = group.position.y;
  const nodes = new Map<string, T.Object3D>();
  const names = new Map<T.Object3D, string>();
  const pieces: Piece[] = [];
  const offsets = new Map<string, T.Vector3>();
  const wireframes = new Set<T.MeshStandardMaterial>();
  const surfaces = editableSurfaces(wireframes);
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
      if (part.visible) {
        const mesh = nodes.get(part.name)!;
        bind(part.name, mesh, part.link, offset);
      }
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
        const specimen =
          native.compound && native.specimen
            ? produce[native.specimen]
            : undefined;
        const mesh = new T.Mesh(
          collider(
            part,
            part.size.length === 2 ? native.radial : undefined,
            specimen?.loft ??
              (native.compound ? flatware[native.name] : undefined),
          ),
          materials.get(part.link),
        );
        mesh.position.copy(vector(part.center));
        group.add(mesh);
        bind(part.name, mesh, part.link, offset, true);
      }
    }
    for (const mark of native.markings ?? []) {
      const part = native.parts.find((p) => p.name === mark.part)!;
      if (device?.display === part.name) {
        nodes.get("print." + mark.name)!.visible = false;
        continue;
      }
      const print = nodes.get("print." + mark.name)!;
      // At full appliance scale the 0.12 mm print gap can fall within one
      // depth-buffer step. Keep the ink visible as the key travels.
      if (part.link.startsWith("press_key_") && print instanceof T.Mesh) {
        print.material.polygonOffset = true;
        print.material.polygonOffsetUnits = -2;
      }
      bind(part.name, print, part.link, offsets.get(part.name)!);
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
  let tongs: ReturnType<typeof makeTongs> | undefined;
  let peel: ReturnType<typeof makePeel> | undefined;
  let cleaner: ReturnType<typeof makeCleaner> | undefined;
  let squeeze: ReturnType<typeof makeSqueeze> | undefined;
  const rolling = wheelTest(asset.name, native);
  const wheel = rolling && makeWheel(rolling);
  if (wheel) group.add(wheel.root);
  const pressing = pressTest(asset.name, native);
  const press = pressing && makePress(pressing);
  if (press) group.add(press.root);
  const slide = slideTest(asset.name, native);
  const strip = slide && makeStrip(slide);
  if (strip) group.add(strip.root);
  const samples = new Map(
    Object.entries(asset.rig?.samples ?? {}).map(([name, spec]) => {
      const mesh = testPiece(spec);
      group.add(mesh);
      return [name, mesh] as const;
    }),
  );
  // Machine placement is a setup transform, shared by the mesh and contact
  // envelopes. Apply it after each local stroke, including the swatch.
  const sewing = asset.name.endsWith("_sewing_desk");
  const machine = new T.Matrix4();
  const seam = sewing
    ? new T.InstancedMesh(
        new T.CylinderGeometry(0.0008, 0.0008, 1, 6),
        new T.MeshStandardMaterial({ color: 0xffca63 }),
        30,
      )
    : null;
  if (seam) {
    seam.frustumCulled = false;
    group.add(seam);
  }
  const supplement =
    device &&
    applianceDetails(
      asset.name,
      root,
      nodes,
      native?.parts.filter((p) => p.link === "door").map((p) => p.name),
    );
  const panel = device && instrument(device, asset, root, nodes, offsets, bind);
  // Capture isolated emitter materials before applying user finishes.
  for (const part of native?.parts ?? [])
    if (part.visible) surfaces.add(part.name, nodes.get(part.name)!);
  const identity = new T.Matrix4();
  const bounds = new T.Box3(),
    selectedBounds = new T.Box3();
  function apply(pose: Pose) {
    const k = pose.edits?.scale ?? 1;
    group.scale.setScalar(scale * k);
    group.position.set(
      -center.x * scale * k,
      base + (restingHeight - base) * k,
      -center.z * scale * k,
    );
    if (pose.edits) metalDetail?.(true);
    surfaces.apply(pose.edits);
    const transforms = linkTransforms(asset, pose.fractions);
    const toolMotion =
      wheel?.apply(pose.toolFrame) ??
      press?.apply(pose.toolFrame) ??
      cleaner?.apply(pose.toolFrame) ??
      peel?.apply(pose.toolFrame) ??
      squeeze?.apply(pose.toolFrame) ??
      tongs?.apply(pose.toolFrame);
    const draw = strip?.apply(pose.toolFrame);
    if (wheel?.root.visible) group.position.y += 0.018 * scale * k;
    if (draw && slide) group.position.y += slide.support[2] * scale * k;
    const lever =
      tool && pose.toolFrame !== undefined
        ? leverMotion(tool, pose.toolFrame)
        : null;
    panel?.apply(pose.feedback);
    const detailed = pose.mode === "solid" && !pose.isolate && !pose.explode;
    if (supplement) {
      supplement.details.visible = detailed;
      supplement.update(
        !!pose.feedback?.on,
        pose.feedback?.value ?? 0,
        pose.fractions,
        pose.feedback?.water,
        pose.feedback?.coffee,
        pose.feedback?.wash,
      );
    }
    const f = pose.fractions;
    if (seam) {
      machine.makeTranslation(
        (f.machine_x ?? 0) / 1000,
        0,
        (f.machine_front ?? 0) / 1000,
      );
      seam.visible =
        !!f.sewn && pose.mode === "solid" && !pose.isolate && !pose.explode;
      if (seam.visible) {
        const feed = (f.fabric_feed ?? 0) * 0.06;
        const pitch = 0.002 + 0.003 * (f.stitch_length ?? 0);
        const width = 0.004 * (f.stitch_width ?? 0);
        const gap = 0.00045 + 0.00045 * (f.tension ?? 0);
        const needle = native!.joints.find((j) => j.name === "needle")!.handle;
        const start = vector(needle).applyMatrix4(machine);
        start.y -= 0.0286;
        start.z -= feed;
        // Mark the sewn length on the moving sample. Unthreaded manual
        // feed translates the existing seam without adding stitches.
        seam.count = Math.min(30, Math.round((f.sewn * 0.06) / pitch));
        for (let i = 0; i < seam.count; i++) {
          const dir = new T.Vector3(i % 2 ? width : -width, 0, pitch);
          const pos = start.clone();
          pos.z += pitch * (i + 0.5);
          const length = dir.length();
          const rotation = new T.Quaternion().setFromUnitVectors(
            new T.Vector3(0, 1, 0),
            dir.normalize(),
          );
          seam.setMatrixAt(
            i,
            new T.Matrix4().compose(
              pos,
              rotation,
              new T.Vector3(1, length - gap, 1),
            ),
          );
        }
        seam.instanceMatrix.needsUpdate = true;
      }
    }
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
      if (detailed && supplement?.replaced.has(key)) node.visible = false;
      if (
        detailed &&
        panel &&
        device?.display === "display" &&
        /^indicator_/.test(key) &&
        !collider
      )
        node.visible = false;
      if (!node.visible) continue;
      node.matrix.copy(rest);
      if (detailed && !collider && panel?.blades.has(key))
        node.matrix.premultiply(panel.spin);
      const depth =
        pose.feedback?.down === key && !collider && panel?.caps.get(key);
      if (depth) {
        node.matrix.elements[13] += depth.y;
        node.matrix.elements[14] += depth.z;
      }
      if (pose.explode) {
        node.matrix.elements[12] += offset.x * pose.explode;
        node.matrix.elements[13] += offset.y * pose.explode;
        node.matrix.elements[14] += offset.z * pose.explode;
      }
      node.matrix.premultiply(transforms.get(link) ?? identity);
      if (toolMotion) node.matrix.premultiply(toolMotion(key));
      if (draw) node.matrix.premultiply(draw);
      if (lever && !collider && tool?.joint.members.includes(key))
        node.matrix.premultiply(lever);
      if (sewing && key.startsWith("machine_"))
        node.matrix.premultiply(machine);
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
      point.applyMatrix4(transforms.get(site.link) ?? identity);
      if (toolMotion) point.applyMatrix4(toolMotion(site.part));
      if (draw) point.applyMatrix4(draw);
      if (sewing && site.part.startsWith("machine_"))
        point.applyMatrix4(machine);
      point.applyMatrix4(group.matrixWorld);
    });
  }
  return {
    group,
    scale,
    base,
    extent,
    bounds,
    selectedBounds,
    setTongs(test: TongsRun, fruit: T.Object3D) {
      const next = makeTongs(test, fruit);
      if (tongs) {
        group.remove(tongs.root);
        releaseObject(tongs.root);
      }
      tongs = next;
      group.add(next.root);
    },
    addCleaner(test: CleanerTest, poses: DataView) {
      cleaner = makeCleaner(test, poses);
      group.add(cleaner.root);
    },
    addSqueeze(test: SqueezeTest, glass: T.Object3D, tea: DataView) {
      squeeze = makeSqueeze(test, glass, tea);
      group.add(squeeze.root);
    },
    addPeel(test: PeelTest, food: T.Object3D) {
      peel = makePeel(test, food);
      group.add(peel.root);
    },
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
      surfaces.apply();
      releaseObject(group);
    },
  };
}
