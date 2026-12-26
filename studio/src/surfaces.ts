import * as T from "three";
import { finishes, surfaceFor, type Edits } from "./edits.ts";

// Several parts can share one glTF material. Keep originals intact so
// changing a single panel never paints its neighbours or the printed labels.
export function editableSurfaces(wireframes: Set<T.MeshStandardMaterial>) {
  const meshes = new Map<
    T.Mesh,
    { name: string; original: T.MeshStandardMaterial }
  >();
  const copies = new Map<string, T.MeshStandardMaterial>();
  let previous: Edits["surfaces"] | undefined;
  function add(name: string, object: T.Object3D) {
    object.traverse((mesh) => {
      if (
        mesh instanceof T.Mesh &&
        mesh.material instanceof T.MeshStandardMaterial
      )
        meshes.set(mesh, { name, original: mesh.material });
    });
  }
  function apply(edits?: Edits) {
    if (previous === edits?.surfaces) return;
    previous = edits?.surfaces;
    for (const [mesh, { original }] of meshes) mesh.material = original;
    for (const m of copies.values()) {
      wireframes.delete(m);
      m.dispose();
    }
    copies.clear();
    if (!edits) return;
    for (const [mesh, { name, original }] of meshes) {
      const { finish, color } = surfaceFor(edits, name);
      if (!finish && !color) continue;
      const key = [original.uuid, color, finish].join("/");
      let m = copies.get(key);
      if (!m) {
        m = original.clone();
        if (color) m.color.set(color);
        if (finish) {
          m.roughness = finishes[finish].roughness;
          m.metalness = finishes[finish].metal;
          m.roughnessMap = m.metalnessMap = null;
        }
        wireframes.add(m);
        copies.set(key, m);
      }
      mesh.material = m;
    }
  }
  return { add, apply };
}
