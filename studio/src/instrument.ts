import * as T from "three";
import type { Device } from "../../browser/devices.ts";
import type { Asset } from "./assets";
import { vector } from "./geometry.ts";

export type Feedback = {
  text: string;
  on: boolean;
  down: string;
  value: number;
};
type Attach = (
  key: string,
  node: T.Object3D,
  link: string,
  offset: T.Vector3,
) => void;

// The GLB uses absolute neutral coordinates. Attach print and readout planes
// to the same link as the face so hinges and exploded views stay aligned.
export function instrument(
  device: Device,
  asset: Asset,
  root: T.Object3D,
  nodes: Map<string, T.Object3D>,
  offsets: Map<string, T.Vector3>,
  bind: Attach,
) {
  const emitters: T.MeshStandardMaterial[] = [];
  let update: ((text: string) => void) | undefined;
  const caps = new Map<string, T.Vector3>();
  const model = asset.model!;
  for (const p of model.parts) {
    if (!p.visible) continue;
    if (p.name === device.emitter) {
      nodes.get(p.name)?.traverse((child) => {
        if (
          child instanceof T.Mesh &&
          child.material instanceof T.MeshStandardMaterial
        ) {
          child.material = child.material.clone();
          emitters.push(child.material);
        }
      });
    }
    const action = device.bindings[p.name];
    const display = p.name === device.display;
    if (!display && !action) continue;
    const [w, d, h] = p.size;
    if (!h) continue;
    const top = h < d;
    if (
      action &&
      (/^(key_|button_|sculpt_)/.test(p.name) || p.name === "space")
    ) {
      const distance = Math.min(0.001, (top ? h : d) * 0.24);
      caps.set(
        p.name,
        top ? new T.Vector3(0, -distance, 0) : new T.Vector3(0, 0, -distance),
      );
    }
    if (
      !display &&
      !(
        p.name === "switch" ||
        asset.name === "microwave" ||
        asset.name === "keyboard"
      )
    )
      continue;
    if (model.markings?.some((m) => m.part === p.name) && !display) continue;
    const height = top ? d : h;
    const canvas = document.createElement("canvas");
    canvas.height = display ? 128 : 64;
    canvas.width = Math.max(
      32,
      Math.min(1024, Math.round((canvas.height * w) / height)),
    );
    const ctx = canvas.getContext("2d")!;
    const texture = new T.CanvasTexture(canvas);
    texture.colorSpace = T.SRGBColorSpace;
    texture.anisotropy = 4;
    const lcd = p.name === "lcd";
    const material = new T.MeshStandardMaterial({
      map: texture,
      roughness: display ? 0.23 : 0.5,
      metalness: 0,
      transparent: !display,
      depthWrite: display,
      emissiveMap: display && !lcd ? texture : null,
      emissive: display && !lcd ? 0x808080 : 0,
    });
    const plane = new T.Mesh(
      new T.PlaneGeometry(w * 0.93, height * 0.86),
      material,
    );
    plane.position.copy(vector(p.center));
    if (top) {
      plane.rotation.x = -Math.PI / 2;
      plane.position.y += h / 2 + 0.00015;
    } else plane.position.z += d / 2 + 0.00015;
    root.add(plane);
    bind(p.name, plane, p.link, offsets.get(p.name)!);
    let previous: string | undefined;
    function paint(text: string) {
      if (previous === text) return;
      previous = text;
      const { width, height } = canvas;
      ctx.clearRect(0, 0, width, height);
      if (display) {
        ctx.fillStyle = lcd ? "#b7c4aa" : "#061519";
        ctx.fillRect(0, 0, width, height);
      }
      ctx.fillStyle = lcd ? "#18291c" : display ? "#99f5e1" : "#f2f3ef";
      ctx.font =
        "bold " + Math.round(height * (display ? 0.68 : 0.57)) + "px monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, width / 2, height * 0.54, width * 0.88);
      texture.needsUpdate = true;
    }
    if (display) update = paint;
    else
      paint(
        p.name === "switch"
          ? "I / O"
          : action === "Start"
            ? "GO"
            : action === "Clear"
              ? "C"
              : action,
      );
  }
  return {
    caps,
    apply(feedback: Feedback | undefined) {
      update?.(feedback?.text ?? "OFF");
      for (const m of emitters) {
        m.emissive.setHex(feedback?.on ? 0xffdc9b : 0);
        m.emissiveIntensity = feedback?.on ? 1.8 : 0;
      }
    },
  };
}
