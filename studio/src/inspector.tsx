import { tongsTest } from "./tongsTest";
import { pressTest } from "./pressTest";
import { squeezeTest } from "./squeezeTest";
import { peelTest } from "./peelTest";
import { toolTest } from "./toolTests";
import { hasSurfaceGrasp, surfaceGGG } from "./surfaceGrasps";
import { physicalChanges } from "./edits";
import type { useFurniture } from "./useFurniture";
import { motionLabel } from "./furniture";
import { useEffect, useMemo, useRef, useState } from "react";
import { widthRequest } from "../../browser/designs.ts";
import {
  ArrowUpRight,
  ChevronDown,
  Download,
  LocateFixed,
  RotateCcw,
  ScanSearch,
  Search,
  SlidersHorizontal,
} from "lucide-react";
import {
  download,
  fractionAt,
  pythonCode,
  scenarioCode,
  type Asset,
  type Control,
} from "./assets";
import { OperationPanel } from "./operationPanel";
import { JointTest } from "./jointTest";
import { controls } from "./delta";
import { controlGroups, noteName } from "./controlGroups";
import { matchesPose, posedPoints, preset, sampleAt } from "./pose";
import { format, label, variants, type Item, type Model } from "./catalog";
import { Copy, ExportPack, Link, repository, useStudio } from "./ui";
import type { Settings } from "./viewer";

export function Configure({ model }: { model: Model }) {
  const { route, go, catalog } = useStudio();
  const groups = useMemo(
    () => variants(model, catalog.models, catalog.mounts),
    [model, catalog],
  );
  if (!groups.length) return null;
  return (
    <section className="inspector-section config">
      <h2>
        <SlidersHorizontal size={16} />
        Configure
      </h2>
      <div className={model.mount ? "fields wrist" : "fields"}>
        {groups.map(({ name, choices }) => (
          <label className="field" key={name}>
            {name}
            <select
              aria-label={name}
              value={model.name}
              onChange={(event) =>
                go({ ...route, id: event.target.value }, "replace")
              }
            >
              {choices.map(({ title, name }) => (
                <option key={name} value={name}>
                  {title}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
    </section>
  );
}
type Panel = {
  asset: Asset;
  settings: Settings;
  update: (patch: Partial<Settings>) => void;
};
function amount(joint: Control, fraction: number) {
  const travel = (joint.lower ?? 0) + joint.travel * fraction;
  return joint.pivot
    ? format(Math.round((travel * 1800) / Math.PI) / 10) + "°"
    : format(travel * 1000) + " mm";
}
export function JointPanel({
  commanded,
  furniture,
  onInspect,
  sewingView,
  model,
  asset,
  settings,
  update,
}: {
  model: Model;
  commanded: Settings["fractions"];
  furniture: ReturnType<typeof useFurniture>;
  onInspect: () => void;
  sewingView: (scope: "machine" | "needle" | "all") => void;
} & Panel) {
  const { catalog, route } = useStudio();
  const piano = model.name === "stage_piano";
  const [group, setGroup] = useState(piano ? "4" : "");
  if (!asset.joints.length) return null;
  const paired = model.behavior === "paired";
  const controller = asset.rig?.controller;
  const fields = controls(asset).filter(
    (j) =>
      !["dishwasher", "microwave"].includes(model.name) ||
      !j.name.startsWith("press_key_"),
  );
  // Keep spring-loaded keys and automatic rotors out of manual commands.
  const manualFractions = ["microwave", "dishwasher"].includes(model.name)
    ? commanded
    : settings.fractions;
  const lengthFactor = settings.edits?.scale ?? 1;
  const measure = (j: Control, f: number) =>
    amount(
      j.pivot
        ? j
        : {
            ...j,
            travel: j.travel * lengthFactor,
            lower: (j.lower ?? 0) * lengthFactor,
          },
      f,
    );
  const groups = controlGroups(model.name, fields);
  const selected = groups.find((g) => g.id === group);
  const shown = paired ? fields.slice(0, 1) : (selected?.fields ?? fields);
  const digits = !!model.mount || model.family === "robot_hands";
  const hand = selected?.hand ?? (digits ? "" : undefined);
  const contacts =
    hand !== undefined ? posedPoints(asset, settings.fractions) : [];
  const thumb = contacts.find((p) => p.name === hand + "thumb_contact");
  const index = contacts.find((p) => p.name === hand + "index_contact");
  const sounding = piano
    ? fields
        .filter((j) => settings.fractions[j.name] > 0)
        .map((j) => noteName(j.name))
    : [];
  const key = sampleAt(asset, settings.fractions);
  const sample = key && asset.rig?.samples?.[key];
  const part = sample && catalog.byName.get(sample.name);
  const sampleVisible =
    settings.mode === "solid" && !settings.isolate && !settings.explode;
  return (
    <section className="inspector-section joints">
      <div className="section-head">
        <h2>
          {controller
            ? "Tool position"
            : asset.rig
              ? "Robot joints"
              : "Motion preview"}
        </h2>
        <button className="reset" onClick={() => update({ fractions: {} })}>
          <RotateCcw size={13} />
          Reset
        </button>
      </div>
      {furniture && (
        <div className="furniture">
          <label>
            <input
              type="checkbox"
              checked={furniture.click}
              onChange={(e) => furniture.setClick(e.target.checked)}
            />{" "}
            Click moving parts to operate
          </label>
          <div className="robot-poses">
            <button
              className="btn"
              disabled={!furniture.running}
              onClick={furniture.stop}
            >
              Stop motion
            </button>
            {furniture.controls.map(({ name }) => (
              <button
                key={name}
                className="btn"
                onClick={() => furniture.toggle(name)}
              >
                {motionLabel(name, furniture.closing(name))}{" "}
                {name === "open"
                  ? "Lid"
                  : name === "pull"
                    ? "Tray"
                    : label(name)}
              </button>
            ))}
          </div>
        </div>
      )}
      {(model.family === "sewing_desks" ||
        model.quality?.definition === "collection/operate.py") && (
        <OperationPanel
          sewingView={sewingView}
          asset={asset}
          fractions={settings.fractions}
          move={(fractions) => update({ fractions })}
        />
      )}
      {asset.rig && (
        <div className="robot-poses" role="group" aria-label="Example poses">
          {Object.keys(asset.rig.poses).map((name) => {
            const fractions = preset(asset, name);
            const active = matchesPose(asset, settings.fractions, fractions);
            return (
              <button
                type="button"
                className="btn"
                key={name}
                aria-pressed={active}
                onClick={() => update({ fractions })}
              >
                {label(name)}
              </button>
            );
          })}
        </div>
      )}
      {sample && sampleVisible && (
        <label className="sample-toggle">
          <input
            type="checkbox"
            checked={!settings.hideSample}
            onChange={(event) => update({ hideSample: !event.target.checked })}
          />
          <span>Show {label(sample.name).toLowerCase()}</span>
          <span className="sample-size">
            {sample.size.length < 3 && "Ø"}
            {sample.size
              .map((v, i) =>
                format(
                  v *
                    lengthFactor *
                    (sample.size.length < 3 && i === 0 ? 2000 : 1000),
                ),
              )
              .join(" × ")}{" "}
            mm
          </span>
        </label>
      )}
      {sample && sampleVisible && !settings.hideSample && (
        <button type="button" className="btn inspect-grasp" onClick={onInspect}>
          <ScanSearch size={15} />
          Inspect grasp
        </button>
      )}
      {part && sample && sampleVisible && (
        <Link to={{ ...route, id: part.name }} className="part-link">
          Open {label(part.name).toLowerCase()}
          {sample.profile && (
            <span>
              Ø{format(2000 * Math.min(...sample.profile.map(([r]) => r)))} mm
              bore
            </span>
          )}
          <ArrowUpRight size={13} />
        </Link>
      )}
      {groups.length > 0 && (
        <div className="finger-controls">
          <select
            aria-label={
              piano
                ? "Keyboard range"
                : digits
                  ? "Finger controls"
                  : "Joint group"
            }
            value={group}
            onChange={(e) => setGroup(e.target.value)}
          >
            {!piano && (
              <option value="">
                {digits ? "All fingers" : "All joints"} ({fields.length})
              </option>
            )}
            {groups.map(({ id, name }) => (
              <option key={id} value={id}>
                {name}
              </option>
            ))}
          </select>
          {thumb && index ? (
            <span>
              Thumb to index{" "}
              <output>
                {format(
                  Math.hypot(
                    ...thumb.position.map((x, i) => x - index.position[i]),
                  ) *
                    lengthFactor *
                    1000,
                )}{" "}
                mm
              </output>
            </span>
          ) : piano ? (
            <span>
              {sounding.length
                ? `${sounding.length} pressed`
                : "Tap to press a key"}
            </span>
          ) : (
            <span>{shown.length} joints</span>
          )}
        </div>
      )}
      {piano && (
        <>
          <div
            className="piano-keys"
            role="group"
            aria-label="Piano keys"
            style={{
              gridTemplateColumns: `repeat(${shown.length === 13 ? 16 : 14},1fr)`,
            }}
          >
            {shown.map(({ name }, i) => {
              const note = noteName(name);
              const sharp = note.includes("♯");
              const down = settings.fractions[name] > 0;
              const col = [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15][i];
              return (
                <button
                  type="button"
                  key={name}
                  className={sharp ? "sharp" : ""}
                  aria-label={note}
                  aria-pressed={down}
                  style={{ gridColumn: `${col} / span 2` }}
                  onClick={() =>
                    update({
                      fractions: {
                        ...settings.fractions,
                        [name]: down ? 0 : 1,
                      },
                    })
                  }
                >
                  {note}
                </button>
              );
            })}
          </div>
          {sounding.length > 0 && (
            <output className="pressed-keys">
              Pressed {sounding.join(", ")}
            </output>
          )}
        </>
      )}
      {!physicalChanges(settings.edits) &&
        !asset.rig &&
        !!asset.model?.joints.length && (
          <JointTest
            asset={asset}
            behavior={model.behavior}
            fractions={manualFractions}
            commanded={commanded}
            move={(fractions) => update({ fractions })}
          />
        )}
      <div className="sliders" key={group}>
        {shown.map((j) => {
          const fraction = settings.fractions[j.name] ?? fractionAt(j);
          const labels =
            model.name === "morrow_wall_calendar"
              ? asset.model?.markings
                  ?.filter((m) => m.part.startsWith(j.name + "_tile_"))
                  .map((m) => m.text)
              : model.name === "atlas_aperture_wheel"
                ? [8, 14, 20, 26, 32, 40, 8].map(
                    (mm) => Number((mm * lengthFactor).toFixed(2)) + " mm",
                  )
                : undefined;
          const limit = labels && labels.length > 1 ? labels.length - 1 : 100;
          const stepIndex = fraction * limit;
          const reading =
            Math.abs(stepIndex - Math.round(stepIndex)) < 0.001
              ? labels?.[Math.round(stepIndex)]
              : undefined;
          const name = paired
            ? model.name === "arden_countertop_pasta_roller"
              ? "Roller crank"
              : "Paired jaws"
            : piano
              ? noteName(j.name)
              : j.name.startsWith("supply_spool_")
                ? "Supply spool " +
                  (fields
                    .filter((k) => k.name.startsWith("supply_spool_"))
                    .indexOf(j) +
                    1)
                : model.supplement === "imported"
                  ? label(
                      j.name
                        .replace(/^j_/, "")
                        .replace(/^microjoint$/, "door")
                        .replace(/_joint$/, ""),
                    )
                  : label(j.name);
          return (
            <label key={j.name} className="joint">
              <span>
                {name}{" "}
                <small>
                  {controller ? "Offset" : j.pivot ? "Hinge" : "Slide"}
                </small>
              </span>
              <output>
                {reading && reading + " · "}
                {measure(j, fraction)}
                <span>
                  {asset.rig ? " · " + measure(j, 0) + " to " : " / "}
                  {measure(j, 1)}
                </span>
              </output>
              <input
                type="range"
                min={0}
                max={limit}
                step={asset.rig ? 0.1 : 1}
                value={
                  asset.rig ? fraction * limit : Math.round(fraction * limit)
                }
                aria-label={name}
                aria-valuetext={reading ?? measure(j, fraction)}
                onChange={(event) => {
                  const q = Number(event.target.value) / limit;
                  const fractions = {
                    ...manualFractions,
                    [j.name]: q,
                  };
                  if (paired) fractions[asset.joints[1].name] = q;
                  update({ fractions });
                }}
              />
            </label>
          );
        })}
      </div>
    </section>
  );
}

export function Contents({
  asset,
  settings,
  select,
}: {
  asset: Asset;
  settings: Settings;
  select: (id: string) => void;
}) {
  const { route, catalog } = useStudio();
  const [query, setQuery] = useState("");
  const { instances } = asset;
  const list = useRef<HTMLDivElement>(null);
  const selected = instances.find((i) => i.name === settings.selected);
  useEffect(() => {
    if (!selected) return;
    const container = list.current;
    if (!container) return;
    const active = container.querySelector<HTMLElement>(
      "button[aria-pressed=true]",
    );
    if (!active) return;
    container.scrollTop =
      active.offsetTop - container.clientHeight / 2 + active.clientHeight / 2;
  }, [selected]);
  const shown = instances.filter((i) =>
    label([i.name, i.asset ?? "", ...i.actions].join(" "))
      .toLowerCase()
      .includes(query.toLowerCase().trim().replaceAll("_", " ")),
  );
  return (
    <section className="inspector-section contents">
      <div className="section-head">
        <h2>Objects</h2>
        <span>{instances.length} placed</span>
      </div>
      {selected && (
        <div className="instance-info">
          <div>
            <h3>{label(selected.name)}</h3>
            <Link
              to={{
                ...route,
                id: selected.asset ?? selected.name,
                instance: selected.name,
                from: asset.name,
              }}
            >
              Open model <ArrowUpRight size={15} />
            </Link>
          </div>
          <p>
            XYZ{" "}
            <code>
              {selected.center.map((p) => Number(p.toFixed(4))).join(", ")} m
            </code>
          </p>
          <p>
            Yaw <code>{format((selected.yaw * 180) / Math.PI)}°</code>
            {selected.actions.length > 0 && " · " + selected.actions.join(", ")}
          </p>
        </div>
      )}
      {instances.length > 6 && (
        <label className="search small">
          <Search size={16} />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            aria-label="Find an object"
            placeholder="Find an object or action…"
          />
        </label>
      )}
      <div
        role="group"
        aria-label="Placed objects"
        className="instance-list"
        ref={list}
      >
        {shown.map((i) => (
          <button
            key={i.name}
            type="button"
            aria-pressed={selected === i}
            onClick={() => select(selected === i ? "" : i.name)}
          >
            <img
              src={catalog.base + (i.asset ?? i.name) + ".webp"}
              alt=""
              width="45"
              height="34"
              loading="lazy"
            />
            <span>{label(i.name)}</span>
            <LocateFixed size={16} />
          </button>
        ))}
        {!shown.length && <p>No matching objects.</p>}
      </div>
    </section>
  );
}

export function FileButtons({ asset, item }: { asset: Asset; item: Item }) {
  const tool =
    item.kind === "model" &&
    (toolTest(item.name, asset.model) ??
      peelTest(item.name, asset.model) ??
      pressTest(item.name, asset.model) ??
      squeezeTest(item.name, asset.model) ??
      tongsTest(item.name, asset.model));
  return (
    <section className="inspector-section file-buttons">
      <div>
        <button
          className="btn primary"
          onClick={() => download(asset.glb, item.name + ".glb")}
        >
          <Download size={17} />
          Download GLB
        </button>
        <button
          className="btn"
          aria-label={
            item.kind === "model" ? "Download GGG" : "Download layout JSON"
          }
          onClick={() =>
            download(
              asset.native,
              item.name + (item.kind === "model" ? ".ggg" : ".json"),
            )
          }
        >
          <Download size={16} />
          {item.kind === "model" ? "GGG" : "Layout JSON"}
        </button>
      </div>
      {tool && (
        <div>
          <a
            className="btn"
            href={"/tools/" + item.name + ".ggg?v=" + tool.sha256.slice(0, 12)}
            download={
              item.name +
              ("paste" in tool
                ? ".press.ggg"
                : "trials" in tool
                  ? ".tongs.ggg"
                  : "glass" in tool
                    ? ".squeeze.ggg"
                    : "specimen" in tool
                      ? ".swivel.ggg"
                      : ".lever.ggg")
            }
          >
            <Download size={16} />
            {"paste" in tool
              ? "Press GGG · Fixed handle"
              : "trials" in tool
                ? "Tongs GGG · Fixed pivot"
                : "glass" in tool
                  ? "Squeeze GGG · Fixed pivot"
                  : ("specimen" in tool ? "Swivel" : "Lever") +
                    " GGG · Fixed handle"}
          </a>
        </div>
      )}
      {asset.model && hasSurfaceGrasp(asset.model.name) && (
        <div>
          <button
            className="btn"
            onClick={() =>
              download(surfaceGGG(asset.native), item.name + ".surface.ggg")
            }
          >
            <Download size={16} />
            Surface GGG · Grip test contacts
          </button>
        </div>
      )}
      {asset.rig && asset.urdf ? (
        <>
          <div>
            <button
              className="btn"
              onClick={() => download(asset.urdf!, item.name + ".urdf")}
            >
              <Download size={16} />
              Robot URDF
            </button>
            <button
              className="btn"
              onClick={() =>
                download(
                  new TextEncoder().encode(JSON.stringify(asset.rig, null, 2)),
                  item.name + ".rig.json",
                )
              }
            >
              <Download size={16} />
              Joint tree
            </button>
          </div>
          <p>
            URDF includes the articulated links. GLB and GGG contain the neutral
            assembly.
          </p>
        </>
      ) : item.kind === "model" ? (
        <p>GLB for visuals · GGG for physics and joints</p>
      ) : (
        <ExportPack name={item.name} items={[item]}>
          ZIP with all objects
        </ExportPack>
      )}
      <p>
        {item.kind === "model"
          ? "Files use the original rest pose."
          : "Layout coordinates use metres and radians with Z up."}
      </p>
    </section>
  );
}

export function ModelInfo({
  model,
  asset,
  settings,
  update,
  ready,
}: { model: Model; ready: boolean } & Panel) {
  const native = asset.model!;
  const massFactor = (settings.edits?.scale ?? 1) ** 3;
  const mass =
    massFactor *
    (asset.rig
      ? asset.rig.joints.reduce(
          (total, j) => total + j.mass,
          asset.rig.base_mass,
        )
      : native.parts.reduce((total, part) => total + part.mass, 0));
  const selected = native.parts.find((p) => p.name === settings.selected);
  const points = posedPoints(asset, settings.fractions);
  const pointMode =
    settings.points && !settings.isolate && settings.mode !== "collision";
  return (
    <>
      {selected && (
        <section className="inspector-section">
          <div className="instance-info selected-part">
            <h3>{label(selected.name)}</h3>
            <p>
              {selected.collision ? "Contact shape" : "Visual only"} ·{" "}
              {selected.size.length === 3
                ? "Box"
                : selected.size.length === 2
                  ? "Cylinder"
                  : "Sphere"}
            </p>
            {selected.collision && (
              <p>
                {selected.material ? label(selected.material.name) + " · " : ""}
                Friction{" "}
                {format(
                  settings.edits?.friction[selected.name] ?? selected.friction,
                )}
                {selected.mass > 0 &&
                  " · " + format(selected.mass * massFactor * 1000) + " g"}
              </p>
            )}
            <p>
              Link <code>{selected.link}</code>
            </p>
          </div>
        </section>
      )}
      <details className="inspector-section properties">
        <summary>
          Model details <ChevronDown size={17} />
        </summary>
        <dl>
          <dt>Family</dt>
          <dd>
            <Link className="link-text" to={{ family: model.family }}>
              {label(model.family)}
            </Link>
          </dd>
          {mass > 0 && (
            <>
              <dt>Moving mass (est.)</dt>
              <dd>
                {mass >= 1 ? format(mass) + " kg" : format(mass * 1000) + " g"}
              </dd>
            </>
          )}
          <dt>Visible parts</dt>
          <dd>{native.parts.filter((p) => p.visible).length}</dd>
          <dt>Contact shapes</dt>
          <dd>{native.parts.filter((p) => p.collision).length}</dd>
          {model.quality && (
            <>
              <dt>Catalog group</dt>
              <dd>{model.quality.group}</dd>
              <dt>Definition</dt>
              <dd>
                <a
                  className="link-text"
                  href={`${repository}/blob/main/src/roboassets/${model.quality.definition}`}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {model.quality.definition}
                </a>
              </dd>
              {model.quality.annotation && (
                <>
                  <dt>Annotated points ({model.quality.sites})</dt>
                  <dd>
                    <code>ra.reference("{model.quality.annotation}")</code>
                  </dd>
                </>
              )}
            </>
          )}
          {model.environment && (
            <>
              <dt>Setting</dt>
              <dd>{label(model.environment)}</dd>
            </>
          )}
          {model.behavior && (
            <>
              <dt>Behavior</dt>
              <dd>{label(model.behavior)}</dd>
            </>
          )}
          {!!model.materials.length && (
            <>
              <dt>Materials</dt>
              <dd>{model.materials.map(label).join(", ")}</dd>
            </>
          )}
          {!!model.interactions.length && (
            <>
              <dt>Actions</dt>
              <dd>{model.interactions.map(label).join(", ")}</dd>
            </>
          )}
          {!!model.codes.length && (
            <>
              <dt>Code 128</dt>
              <dd>{model.codes.join(", ")}</dd>
            </>
          )}
        </dl>
      </details>
      {!!points.length && (
        <details className="inspector-section properties">
          <summary>
            Interaction points ({points.length}) <ChevronDown size={17} />
          </summary>
          {ready && (
            <button
              type="button"
              className="link-text"
              onClick={() =>
                update({
                  points: !pointMode,
                  isolate: false,
                  mode: "solid",
                  explode: 0,
                })
              }
            >
              {pointMode ? "Hide markers" : "Show markers"}
            </button>
          )}
          <p>
            XYZ in millimetres, Z up
            {asset.joints.length ? " · Current pose" : ""}
          </p>
          {points.map((point, i) => (
            <div key={i} className="point-row">
              <span>
                {i + 1}. {label(point.name)} · {point.actions.join(", ")}
              </span>
              <code>
                {point.position
                  .map((n) => format(n * (settings.edits?.scale ?? 1) * 1000))
                  .join(" / ")}
              </code>
            </div>
          ))}
        </details>
      )}
    </>
  );
}

export function Usage({ item, asset }: { item: Item; asset: Asset }) {
  const { catalog, route } = useStudio();
  const instance =
    item.kind === "environment"
      ? asset.instances.find((entry) => entry.name === route.instance)
      : undefined;
  const target = instance?.asset ?? instance?.name ?? item.name;
  const sizes = catalog.widths.get(target);
  const preset = sizes?.find((model) => model.name === target) ?? item;
  const request =
    route.section === "saved" ? undefined : widthRequest(sizes, route.q);
  const requested = request?.preview === item ? request.mm : undefined;
  const [width, setWidth] = useState(String(requested ?? preset.size[0]));
  const min = sizes?.[0].size[0];
  const max = sizes?.at(-1)?.size[0];
  const adjustable = min !== undefined && max !== undefined;
  const valid =
    !adjustable ||
    (Number.isInteger(Number(width)) &&
      Number(width) >= min &&
      Number(width) <= max);
  const code =
    valid && item.kind === "model" && item.family === "mallets" && item.line
      ? `from roboassets.stock.striking import striking_tool

model = striking_tool(
    head="${item.line}",
    width_mm=${Number(width)},
    grip_material=None,  # ash, walnut, rubber or leather
)`
      : pythonCode(
          item,
          asset.rig,
          Number(width),
          adjustable ? instance?.name : undefined,
        );
  return (
    <>
      <details
        className="inspector-section properties usage"
        open={requested ? true : undefined}
      >
        <summary>
          Use in Python
          {adjustable && (
            <span className="python-range">
              {min}–{max} mm
            </span>
          )}
          <ChevronDown size={17} />
        </summary>
        {adjustable && (
          <>
            <label className="field">
              {instance
                ? `Width for ${instance.name} (mm)`
                : item.kind === "model" && item.family === "mallets"
                  ? "Tool length in Python (mm)"
                  : "Width in Python (mm)"}
              <input
                type="number"
                min={min}
                max={max}
                step={1}
                required
                value={width}
                onChange={(event) => setWidth(event.target.value)}
                aria-invalid={!valid}
                aria-describedby="width-hint"
              />
            </label>
            <p id="width-hint" aria-live="polite">
              {valid
                ? `Preview and downloads stay at ${preset.size[0]} mm.${instance ? " Check nearby clearances after resizing." : ""}`
                : `Enter a whole number from ${min} to ${max}.`}
            </p>
          </>
        )}
        {valid && (
          <div>
            <pre>
              <code>{code}</code>
            </pre>
            <Copy title="Copy Python code" value={code} />
          </div>
        )}
      </details>
      {item.kind === "environment" && (
        <details className="inspector-section properties usage">
          <summary>
            Use in RoboScenario <ChevronDown size={17} />
          </summary>
          <p>
            Download the ZIP with all objects. Run this from its folder to list
            tasks for the room with a 0.5 kg payload limit.
          </p>
          <div>
            <pre>
              <code>{scenarioCode(item)}</code>
            </pre>
            <Copy title="Copy RoboScenario code" value={scenarioCode(item)} />
          </div>
        </details>
      )}
    </>
  );
}
