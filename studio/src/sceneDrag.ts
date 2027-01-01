import * as T from "three";

type Gesture = {
  tap: () => void;
  drag: (dx: number, dy: number) => void;
};

// Pick the frontmost visible surface, including stationary occluders. Only
// capture a press when the surface has a gesture. OrbitControls handles the rest.
export function sceneDrag(
  canvas: HTMLCanvasElement,
  camera: T.PerspectiveCamera,
  root: T.Object3D,
  interactive: (node: T.Object3D) => boolean,
  begin: (hit: T.Intersection, rect: DOMRect) => Gesture,
  tapTarget?: (node: T.Object3D) => (() => void) | undefined,
) {
  const ray = new T.Raycaster();
  const controller = new AbortController();
  const { signal } = controller;
  let active:
    | { id: number; x: number; y: number; gesture: Gesture; moved: boolean }
    | undefined;
  // A tap on a loose item can select it. Let OrbitControls handle the same
  // press so that dragging over an item never traps the camera.
  let pending:
    { id: number; x: number; y: number; select: () => void } | undefined;
  function pick(e: PointerEvent) {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const mouse = new T.Vector2(
      (2 * (e.clientX - rect.left)) / rect.width - 1,
      1 - (2 * (e.clientY - rect.top)) / rect.height,
    );
    camera.updateMatrixWorld();
    root.updateWorldMatrix(true, true);
    ray.setFromCamera(mouse, camera);
    const meshes: T.Object3D[] = [];
    root.traverseVisible((n) => {
      if (n instanceof T.Mesh && !n.userData.guide) meshes.push(n);
    });
    const hit = ray.intersectObjects(meshes, false)[0];
    if (!hit) return;
    if (interactive(hit.object)) return { hit, rect, select: undefined };
    const select = tapTarget?.(hit.object);
    if (select) return { hit, rect, select };
  }
  function down(e: PointerEvent) {
    pending = undefined;
    if (active) {
      // A second touch cancels the pending tap.
      if (e.pointerId !== active.id) clear();
      e.stopImmediatePropagation();
      return;
    }
    if (!e.isPrimary || e.button !== 0 || e.shiftKey || e.ctrlKey || e.metaKey)
      return;
    const target = pick(e);
    if (!target) return;
    if (target.select) {
      pending = {
        id: e.pointerId,
        x: e.clientX,
        y: e.clientY,
        select: target.select,
      };
      return;
    }
    e.stopImmediatePropagation();
    canvas.setPointerCapture(e.pointerId);
    canvas.style.cursor = "grabbing";
    active = {
      id: e.pointerId,
      x: e.clientX,
      y: e.clientY,
      moved: false,
      gesture: begin(target.hit, target.rect),
    };
  }
  function move(e: PointerEvent) {
    if (
      pending?.id === e.pointerId &&
      Math.hypot(e.clientX - pending.x, e.clientY - pending.y) >= 5
    )
      pending = undefined;
    if (!active) {
      if (!e.buttons && e.pointerType === "mouse") {
        const target = pick(e);
        canvas.style.cursor = target?.select ? "pointer" : target ? "grab" : "";
      }
      return;
    }
    if (active.id !== e.pointerId) return;
    const dx = e.clientX - active.x,
      dy = e.clientY - active.y;
    if (!active.moved && Math.hypot(dx, dy) < 5) return;
    active.moved = true;
    active.gesture.drag(dx, dy);
  }
  function clear() {
    pending = undefined;
    const old = active;
    active = undefined;
    canvas.style.cursor = "";
    if (old && canvas.hasPointerCapture(old.id))
      canvas.releasePointerCapture(old.id);
  }
  function end(e: PointerEvent) {
    if (pending?.id === e.pointerId) {
      const tap = pending;
      pending = undefined;
      if (
        e.type === "pointerup" &&
        Math.hypot(e.clientX - tap.x, e.clientY - tap.y) < 5
      )
        tap.select();
      return;
    }
    if (active?.id !== e.pointerId) return;
    const old = active;
    if (e.type === "pointercancel") e.stopImmediatePropagation();
    if (e.type === "pointerup") move(e);
    clear();
    if (e.type === "pointerup" && !old.moved) old.gesture.tap();
  }
  canvas.addEventListener("pointerdown", down, { capture: true, signal });
  canvas.addEventListener("pointermove", move, { signal });
  canvas.addEventListener("pointerup", end, { signal });
  canvas.addEventListener("pointercancel", end, { capture: true, signal });
  canvas.addEventListener("lostpointercapture", end, { signal });
  return () => {
    controller.abort();
    clear();
  };
}
