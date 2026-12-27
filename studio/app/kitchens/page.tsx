"use client";
import { useEffect, useRef, useState } from "react";
import { ArrowLeft, Download, RotateCcw, Shuffle } from "lucide-react";
import {
  decodeKitchen,
  recipeFor,
  readKitchen,
  type Library,
  type Recipe,
} from "../../src/kitchen";
import { kitchenView } from "../../src/kitchenView";
import "./kitchens.css";

const names: Record<string, string> = {
  fronts: "Base cabinets",
  uppers: "Wall cabinets",
  tile: "Backsplash",
  counter: "Countertop",
  hardware: "Pulls",
  appliances: "Range and dishwasher",
  l_shape: "L-shaped",
  u_shape: "U-shaped",
  l_island: "L-shaped with island",
  wet_island: "Sink island",
};
const label = (s: string) =>
  names[s] ?? s.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());

function Designer({ lib }: { lib: Library }) {
  const [recipe, change] = useState(() =>
    readKitchen(lib, new URLSearchParams(location.search)),
  );
  const { seed, template, size, finishes } = recipe;
  const plan = lib.plans.find(
    (p) => p.template === template && p.size === size,
  )!;
  const canvas = useRef<HTMLCanvasElement>(null);
  const view = useRef<ReturnType<typeof kitchenView> | null>(null);
  const [actions, setActions] = useState<string[]>([]);
  const [action, select] = useState("");
  const [amount, setAmount] = useState(0);
  const [notice, message] = useState("Loading 3D preview…");
  useEffect(() => {
    try {
      view.current = kitchenView(canvas.current!);
    } catch {
      message(
        "WebGL 2 is unavailable. You can still save and build this kitchen in Python.",
      );
    }
    return () => {
      view.current?.dispose();
      view.current = null;
    };
  }, []);
  useEffect(() => {
    const query = new URLSearchParams({
      seed: String(seed),
      template,
      size,
      ...finishes,
    });
    history.replaceState(history.state, "", "?" + query);
    if (!view.current) return;
    let done = false;
    setActions([]);
    setAmount(0);
    message("Loading 3D preview…");
    view.current
      .show(lib, plan, finishes)
      .then((keys) => {
        if (done || !keys) return;
        setActions(keys);
        select(keys.find((k) => k.startsWith("refrigerator")) ?? keys[0]);
        message("");
      })
      .catch(() => {
        if (!done) message("Could not load the 3D preview.");
      });
    return () => {
      done = true;
    };
  }, [lib, recipe, plan, seed, template, size, finishes]);
  useEffect(() => view.current?.pose(action, amount), [action, amount]);
  function randomize() {
    const palette = Math.floor(Math.random() * (lib.count / lib.plans.length));
    change(
      recipeFor(lib, palette * lib.plans.length + lib.plans.indexOf(plan)),
    );
  }
  function save(value: Recipe) {
    const link = document.createElement("a");
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
    );
    link.href = url;
    link.download = "kitchen_" + value.seed + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return (
    <main className="kitchen-designer">
      <a className="back" href="/?section=environments">
        <ArrowLeft size={16} />
        Environments
      </a>
      <header>
        <h1>Kitchen designer</h1>
        <button
          className="btn"
          onClick={() =>
            change(recipeFor(lib, Math.floor(Math.random() * lib.count)))
          }
        >
          <Shuffle size={16} /> Random kitchen
        </button>
        <button className="btn primary" onClick={() => save(recipe)}>
          <Download size={16} />
          Save recipe
        </button>
      </header>
      <div className="kitchen-work">
        <section aria-label="Kitchen preview">
          <div className="kitchen-stage">
            <canvas
              ref={canvas}
              aria-label="3D kitchen. Drag to orbit and scroll to zoom."
            />
            <button className="btn" onClick={() => view.current?.fit()}>
              <RotateCcw size={15} />
              Fit view
            </button>
            {notice && <span role="status">{notice}</span>}
          </div>
          <div className="kitchen-info">
            <strong>
              {label(template)} · {label(size)}
            </strong>{" "}
            {plan.rows.length} objects · {Math.round(plan.aisle * 1000)} mm
            nominal work aisle
          </div>
          {actions.length > 0 && (
            <div className="kitchen-fields">
              <label>
                Fixture
                <select
                  value={action}
                  onChange={(e) => {
                    select(e.target.value);
                    setAmount(0);
                  }}
                >
                  {actions.map((k) => (
                    <option key={k} value={k}>
                      {label(k)}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Travel · {Math.round(amount * 100)}%
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.01}
                  value={amount}
                  onChange={(e) => setAmount(Number(e.target.value))}
                />
              </label>
              <button className="btn" onClick={() => setAmount(0)}>
                Reset fixture
              </button>
            </div>
          )}
        </section>
        <aside>
          <form
            key={seed}
            onSubmit={(e) => {
              e.preventDefault();
              change(
                recipeFor(
                  lib,
                  Number(new FormData(e.currentTarget).get("seed")),
                ),
              );
            }}
          >
            <label>
              Seed · 0–{lib.count - 1}
              <input
                name="seed"
                type="number"
                required
                min="0"
                max={lib.count - 1}
                defaultValue={seed}
              />
            </label>
            <button className="btn">Load seed</button>
          </form>
          <div className="kitchen-fields">
            {(["template", "size"] as const).map((field) => (
              <label key={field}>
                {label(field)}
                <select
                  value={recipe[field]}
                  onChange={(e) =>
                    change({ ...recipe, [field]: e.target.value })
                  }
                >
                  {Array.from(new Set(lib.plans.map((p) => p[field]))).map(
                    (k) => (
                      <option key={k} value={k}>
                        {label(k)}
                      </option>
                    ),
                  )}
                </select>
              </label>
            ))}
          </div>
          <header>
            <h2>Materials</h2>
            <button className="btn" onClick={randomize}>
              <Shuffle size={15} />
              Shuffle finishes
            </button>
          </header>
          {Object.entries(lib.finishes).map(([role, options]) => (
            <label key={role} className="kitchen-choice">
              <span>{label(role)}</span>
              <span
                style={{
                  backgroundColor:
                    "rgb(" + options[finishes[role]].rgb.join(",") + ")",
                }}
              />
              <select
                value={finishes[role]}
                onChange={(e) =>
                  change({
                    ...recipe,
                    finishes: { ...finishes, [role]: e.target.value },
                  })
                }
              >
                {Object.keys(options).map((k) => (
                  <option key={k} value={k}>
                    {label(k)}
                  </option>
                ))}
              </select>
            </label>
          ))}
          <details>
            <summary>Build in Python</summary>
            <p>
              Save the recipe first. This creates a native layout with the
              fixtures at rest.
            </p>
            <pre>
              {'import json, roboassets as ra\nwith open("kitchen_' +
                seed +
                '.json") as f:\n    room = ra.kitchen(**json.load(f))\nra.save_layout("room.zip", "kitchen", room.places)'}
            </pre>
          </details>
        </aside>
      </div>
    </main>
  );
}
export default function Page() {
  const [lib, load] = useState<Library>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    const cancel = new AbortController();
    fetch("/kitchens.zip", { signal: cancel.signal })
      .then((response) => response.arrayBuffer())
      .then((bytes) => load(decodeKitchen(new Uint8Array(bytes))))
      .catch(() => {
        if (!cancel.signal.aborted) fail(true);
      });
    return () => cancel.abort();
  }, []);
  return lib ? (
    <Designer lib={lib} />
  ) : (
    <main className="kitchen-designer" role="status">
      {failed
        ? "Could not load kitchen layouts. Refresh to try again."
        : "Loading kitchen layouts…"}
    </main>
  );
}
