import { ChevronDown } from "lucide-react";
import { useState } from "react";
import { label } from "./catalog";
import { download, type Asset } from "./assets";
import type { Settings } from "./viewer";
import {
  editedGGG,
  finishes,
  stock,
  surfaceFor,
  type Edits,
  type Surface,
} from "./edits";

export function EditPanel({
  asset,
  settings,
  update,
  ready,
}: {
  asset: Asset;
  settings: Settings;
  update: (patch: Partial<Settings>) => void;
  ready: boolean;
}) {
  const parts = asset.model!.parts;
  const [target, setTarget] = useState("");
  const [contact, setContact] = useState("");
  const visible = parts.filter((p) => p.visible);
  const collisions = parts.filter((p) => p.collision);
  const collider = collisions.find((p) => p.name === contact) ?? collisions[0];
  const edits = settings.edits ?? stock;
  const { surfaces, friction, scale } = edits;
  const surface = surfaceFor(edits, target);
  const selected = visible.find((p) => p.name === settings.selected);
  function change(patch: Partial<Edits>) {
    const next = { ...edits, ...patch };
    update({
      edits:
        next.scale === 1 &&
        !Object.keys(next.friction).length &&
        !Object.keys(next.surfaces).length
          ? undefined
          : next,
    });
  }
  function paint(patch: Surface) {
    const next = { ...surfaces };
    const value = { ...next[target], ...patch };
    if (!value.color) delete value.color;
    if (!value.finish) delete value.finish;
    if (!value.color && !value.finish) delete next[target];
    else next[target] = value;
    change({ surfaces: next });
  }
  function reset() {
    setTarget("");
    setContact("");
    update({ edits: undefined });
  }
  return (
    <details className="inspector-section properties edit-panel">
      <summary>
        Customize size &amp; materials <ChevronDown size={17} />
      </summary>
      <fieldset
        disabled={settings.dropping || settings.driving || settings.gripping}
      >
        <label className="joint">
          <span>Uniform size</span>
          <output>{Math.round(scale * 100)}%</output>
          <input
            aria-label="Uniform size"
            type="range"
            min="50"
            max="150"
            step="1"
            value={Math.round(scale * 100)}
            onChange={(e) => change({ scale: Number(e.target.value) / 100 })}
          />
        </label>
        <label className="field">
          Apply appearance to
          <select value={target} onChange={(e) => setTarget(e.target.value)}>
            <option value="">All visible parts</option>
            {visible.map((p) => (
              <option value={p.name} key={p.name}>
                {label(p.name)}
                {surfaces[p.name] ? " •" : ""}
              </option>
            ))}
          </select>
        </label>
        {selected && selected.name !== target && (
          <button className="reset" onClick={() => setTarget(selected.name)}>
            Edit selected part
          </button>
        )}
        <label className="field">
          Surface finish
          <select
            value={surfaces[target]?.finish ?? ""}
            onChange={(e) =>
              paint({
                finish: (e.target.value || undefined) as Surface["finish"],
              })
            }
          >
            <option value="">
              {target && surfaces[""]?.finish
                ? "Use overall finish"
                : "Original finish"}
            </option>
            {Object.keys(finishes).map((k) => (
              <option key={k} value={k}>
                {label(k)}
              </option>
            ))}
          </select>
        </label>
        <div className="section-head">
          <label>
            <input
              type="color"
              value={surface.color ?? "#ffffff"}
              onChange={(e) => paint({ color: e.target.value })}
            />{" "}
            Base color {surface.color}
          </label>
          <button
            className="reset"
            disabled={!surfaces[target]?.color}
            onClick={() => paint({ color: undefined })}
          >
            Clear color
          </button>
        </div>
        {surface.color && (
          <p>
            Base color tints existing textures. Scanned patterns and markings
            may still show through.
          </p>
        )}
        {collider && (
          <details>
            <summary>
              Contact friction <ChevronDown size={16} />
            </summary>
            <label className="field">
              Collision part
              <select
                value={collider.name}
                onChange={(e) => setContact(e.target.value)}
              >
                {collisions.map((p) => (
                  <option value={p.name} key={p.name}>
                    {label(p.name)}
                    {Object.hasOwn(friction, p.name) ? " •" : ""}
                  </option>
                ))}
              </select>
            </label>
            <label className="joint">
              <span>Friction</span>
              <output>{friction[collider.name] ?? collider.friction}</output>
              <input
                type="range"
                aria-label="Friction"
                min="0"
                max={Math.max(2, collider.friction)}
                step=".01"
                value={friction[collider.name] ?? collider.friction}
                onChange={(e) =>
                  change({
                    friction: {
                      ...friction,
                      [collider.name]: Number(e.target.value),
                    },
                  })
                }
              />
            </label>
            {Object.hasOwn(friction, collider.name) && (
              <button
                className="reset"
                onClick={() => {
                  const values = { ...friction };
                  delete values[collider.name];
                  change({ friction: values });
                }}
              >
                Restore original friction
              </button>
            )}
            <p>
              Edited friction is an estimate saved in the GGG file. Surface
              finishes affect appearance only.
            </p>
          </details>
        )}
        <div className="section-head">
          <button
            className="btn primary"
            disabled={!settings.edits}
            onClick={() =>
              download(
                editedGGG(asset.native, edits),
                asset.name + "-edited.ggg",
              )
            }
          >
            Save edited GGG
          </button>
          <button className="reset" disabled={!settings.edits} onClick={reset}>
            Reset edits
          </button>
        </div>
      </fieldset>
      <p>
        Edits last until you leave this model. GGG saves native parts and joints
        at rest.{" "}
        {ready
          ? "Save posed GLB under Scene capture for the current visual."
          : "The static image shows the original."}{" "}
        Original downloads keep catalog values. Size and friction changes pause
        the original physics tests.
      </p>
      {asset.rig && (
        <p>Separate rig and URDF files keep their original size.</p>
      )}
    </details>
  );
}
