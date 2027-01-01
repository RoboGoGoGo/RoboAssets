"use client";

import { useEffect, useRef, useState } from "react";
import { ArrowLeft, Download, LocateFixed, RotateCcw } from "lucide-react";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { stageObject, studioLight, releaseObject } from "../../../src/lighting";
import { contactShadow } from "../../../src/ground";
import { kitchenLabel } from "../../../src/kitchen";
import {
  produce,
  produceUrl,
  specimenModel,
  varietyPreview,
  type Specimen,
} from "../../../src/produce";
import { kitchenLink, originRoom } from "../../../src/produceLinks";
import "./produce.css";

const items = Object.values(produce);
const foods = Array.from(new Set(items.map((s) => s.food)));

function viewer(canvas: HTMLCanvasElement) {
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const scene = new T.Scene();
  const lighting = studioLight(scene, renderer, 1024);
  const shadow = contactShadow(renderer, scene);
  const camera = new T.PerspectiveCamera(34, 1, 0.1, 60);
  camera.position.set(1.45, 1.72, 4.6);
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.minDistance = 2.6;
  controls.maxDistance = 12;
  controls.update();
  controls.saveState();
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);
  const resize = new ResizeObserver(() => {
    const { clientWidth, clientHeight } = canvas;
    if (!clientHeight || !clientWidth) return;
    renderer.setSize(clientWidth, clientHeight, false);
    camera.aspect = clientWidth / clientHeight;
    camera.updateProjectionMatrix();
    draw();
  });
  resize.observe(canvas);
  let group: T.Group | undefined;
  let serial = 0;
  return {
    async show(key: string) {
      const request = ++serial;
      const gltf = await new GLTFLoader().loadAsync(produceUrl(key, "glb"));
      if (serial !== request) return releaseObject(gltf.scene);
      if (group) releaseObject(group);
      const staged = stageObject(gltf.scene);
      group = staged.group;
      scene.add(group);
      shadow.update(staged.base);
      draw();
    },
    reset() {
      controls.reset();
      draw();
    },
    dispose() {
      serial++;
      resize.disconnect();
      controls.dispose();
      shadow.dispose();
      lighting.dispose();
      if (group) releaseObject(group);
      renderer.dispose();
    },
  };
}

function SpecimenStage({ choice }: { choice: Specimen }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const view = useRef<ReturnType<typeof viewer> | null>(null);
  const [state, setState] = useState("Loading");
  useEffect(() => {
    try {
      view.current = viewer(canvas.current!);
    } catch {
      setState("Still preview");
    }
    return () => {
      view.current?.dispose();
      view.current = null;
    };
  }, []);
  useEffect(() => {
    if (!view.current) return;
    let active = true;
    setState("Loading");
    view.current.show(choice.key).then(
      () => {
        if (active) setState("Drag to rotate · Scroll to zoom");
      },
      () => {
        if (active) setState("Still preview");
      },
    );
    return () => {
      active = false;
    };
  }, [choice]);
  return (
    <div className="produce-stage">
      <canvas ref={canvas} aria-label={choice.label + " in 3D"} />
      {state === "Still preview" && (
        <img src={varietyPreview(choice)} alt={choice.label} />
      )}
      <div>
        <span role="status">{state}</span>
        <button
          type="button"
          className="btn"
          onClick={() => view.current?.reset()}
          disabled={state === "Still preview"}
        >
          <RotateCcw size={14} /> Reset view
        </button>
      </div>
    </div>
  );
}

export default function Page() {
  const [choice, select] = useState<Specimen | null>(null);
  const [width, setWidth] = useState(0);
  const [from, setFrom] = useState<ReturnType<typeof originRoom>>(null);
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    setFrom(originRoom(params));
    const key = params.get("specimen");
    select(key && Object.hasOwn(produce, key) ? produce[key] : produce.vine);
  }, []);
  function show(item: Specimen) {
    select(item);
    const params = new URLSearchParams(location.search);
    params.set("specimen", item.key);
    history.replaceState(history.state, "", "?" + params);
  }
  // Read the URL before exposing an actionable card or kitchen link.
  if (!choice)
    return (
      <main className="produce-page">
        <h1>Fresh produce</h1>
        <p role="status">Loading produce…</p>
      </main>
    );
  const placement = kitchenLink(choice, from);
  const family = items.filter((s) => s.food === choice.food);
  const fits = (s: Specimen) => !width || s.grip_width_mm <= width;
  return (
    <main className="produce-page">
      <a
        href={
          from
            ? "/kitchens/?" + from.query
            : "/?id=" + specimenModel(choice) + "&variant=" + choice.key
        }
        className="back"
      >
        <ArrowLeft size={16} />{" "}
        {from ? "Kitchen designer" : "Inspect in Models"}
      </a>
      <header>
        <h1>Fresh produce</h1>
        <label>
          Ingredient
          <select
            value={choice.food}
            onChange={(e) =>
              show(items.find((s) => s.food === e.target.value)!)
            }
          >
            {foods.map((food) => (
              <option value={food} key={food}>
                {kitchenLabel(food)}
              </option>
            ))}
          </select>
        </label>
        <label>
          Maximum grip width
          <select
            value={width}
            onChange={(e) => setWidth(Number(e.target.value))}
          >
            {[0, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120].map((n) => (
              <option key={n} value={n}>
                {n ? n + " mm" : "Any width"}
              </option>
            ))}
          </select>
        </label>
      </header>
      <div className="produce-compare">
        <section>
          <SpecimenStage choice={choice} />
          <header>
            <h2>{choice.label}</h2>
            <a className="btn" download href={produceUrl(choice.key, "glb")}>
              <Download size={15} /> GLB
            </a>
            <a className="btn" download href={produceUrl(choice.key, "ggg")}>
              <Download size={15} /> GGG
            </a>
          </header>
          <div className="place-produce">
            {placement ? (
              <a className="btn" href={placement.href}>
                <LocateFixed size={15} />{" "}
                {placement.current
                  ? "Use in this kitchen"
                  : "View in sample kitchen"}
              </a>
            ) : (
              <span>No kitchen position fits this size.</span>
            )}
            {from && placement && (
              <span>
                {placement.current ? "Placement " : "Unavailable at "}
                <code>{from.slot}</code>
              </span>
            )}
          </div>
          <dl>
            <div>
              <dt>Width × depth × height</dt>
              <dd>{choice.size_mm.join(" × ")} mm</dd>
            </div>
            <div>
              <dt>Mass</dt>
              <dd>{choice.mass_g} g</dd>
            </div>
            <div>
              <dt>Grip span × height</dt>
              <dd>
                {choice.grip_width_mm} ×{" "}
                {Number(choice.grip_height_mm.toFixed(1))} mm
              </dd>
            </div>
          </dl>
          <p>
            {kitchenLabel(choice.shape)} · {choice.color} · Whole ·{" "}
            <code>{choice.key}</code>
          </p>
          <p>
            Dimensions and mass are estimates. Grip height is measured from the
            support. Allow extra jaw clearance when planning a grasp.
          </p>
        </section>
        <section>
          <h2>
            {kitchenLabel(choice.food)} ·{" "}
            {width ? family.filter(fits).length + " of " : ""}
            {family.length}
            {width ? " within width" : " options"}
          </h2>
          <p>
            Compare at the same scale. Select any specimen for a closer look.
          </p>
          <div className="produce-cards">
            {family.map((s) => (
              <button
                type="button"
                key={s.key}
                onClick={() => show(s)}
                aria-pressed={choice.key === s.key}
              >
                <div>
                  <img
                    alt=""
                    src={varietyPreview(s)}
                    style={{
                      width:
                        (100 * Math.max(...s.size_mm)) /
                          Math.max(...family.flatMap((item) => item.size_mm)) +
                        "%",
                    }}
                  />
                </div>
                <strong>{s.label}</strong>
                <span>
                  {s.grip_width_mm} mm grip · {s.mass_g} g
                </span>
                {!fits(s) && <em>Too wide</em>}
              </button>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
