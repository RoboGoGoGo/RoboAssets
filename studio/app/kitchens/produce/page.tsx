"use client";

import { useEffect, useRef, useState } from "react";
import { ArrowLeft, Download, RotateCcw } from "lucide-react";
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { stageObject, studioLight, releaseObject } from "../../../src/lighting";
import { contactShadow } from "../../../src/ground";
import { kitchenLabel } from "../../../src/kitchen";
import { produce, produceUrl, type Specimen } from "../../../src/produce";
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
        <img src={`/produce/${choice.key}.webp`} alt={choice.label} />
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
  const [choice, select] = useState<Specimen>(produce.vine);
  const [width, setWidth] = useState(0);
  useEffect(() => {
    const key = new URLSearchParams(location.search).get("specimen");
    if (key && Object.hasOwn(produce, key)) select(produce[key]);
  }, []);
  function show(item: Specimen) {
    select(item);
    history.replaceState(history.state, "", "?specimen=" + item.key);
  }
  const family = items.filter((s) => s.food === choice.food);
  const fits = (s: Specimen) => !width || s.grip_width_mm <= width;
  return (
    <main className="produce-page">
      <a href="/kitchens/" className="back">
        <ArrowLeft size={16} /> Kitchen designer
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
            {[0, 40, 50, 60, 70, 80].map((n) => (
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
          <dl>
            <div>
              <dt>Width × height</dt>
              <dd>
                {choice.size_mm[0]} × {choice.size_mm[2]} mm
              </dd>
            </div>
            <div>
              <dt>Mass</dt>
              <dd>{choice.mass_g} g</dd>
            </div>
            <div>
              <dt>Grip height</dt>
              <dd>{Number(choice.grip_height_mm.toFixed(1))} mm</dd>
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
                    src={`/produce/${s.key}.webp`}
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
                  Ø {s.grip_width_mm} mm · {s.mass_g} g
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
