import type { WashView } from "../../browser/wash.ts";
import type { Water } from "../../browser/water.ts";
import * as T from "three";
import type { Device, Coffee } from "../../browser/devices.ts";
import type { Asset } from "./assets";
import { vector } from "./geometry.ts";

export type Feedback = {
  water?: Water;
  wash?: WashView;
  coffee?: Coffee;
  text: string;
  on: boolean;
  brightness?: number;
  tone?: string;
  turns?: number;
  down: string;
  value: number;
};
const lightColors: Record<string, number> = {
  "Cool white": 0xddeaff,
  Blue: 0x4488ff,
  Rose: 0xff6494,
  Safelight: 0xff0900,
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
  const emitters: T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>[] = [];
  let update: ((text: string) => void) | undefined;
  const caps = new Map<string, T.Vector3>();
  const model = asset.model!;
  // Visual preview only. The published fan remains a single rigid collider.
  const blades = new Set(device.rotor?.blades);
  const pivot = model.parts.find((p) => p.name === device.rotor?.hub);
  const center = pivot && vector(pivot.center);
  const spin = new T.Matrix4();
  for (const p of model.parts) {
    if (!p.visible) continue;
    if (p.name === device.emitter || device.emitters?.includes(p.name)) {
      nodes.get(p.name)?.traverse((child) => {
        if (
          child instanceof T.Mesh &&
          child.material instanceof T.MeshStandardMaterial
        ) {
          child.material = child.material.clone();
          emitters.push(child);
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
      !device.joints["press_" + p.name] &&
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
    blades,
    spin,
    apply(feedback: Feedback | undefined) {
      if (center) {
        spin.makeRotationZ((feedback?.turns ?? 0) * 2 * Math.PI);
        spin.setPosition(center.clone().sub(center.clone().applyMatrix4(spin)));
      }
      update?.(feedback?.text ?? "OFF");
      for (const { material: m } of emitters) {
        m.emissive.setHex(
          feedback?.on ? (lightColors[feedback.tone ?? ""] ?? 0xffdc9b) : 0,
        );
        m.emissiveIntensity = feedback?.on
          ? (1.8 * (feedback.brightness ?? 100)) / 100
          : 0;
      }
    },
  };
}
