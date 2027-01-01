import {
  useEffect,
  useMemo,
  useRef,
  useState,
  type CSSProperties,
} from "react";
import {
  ArrowLeft,
  ArrowUpRight,
  ArrowLeftRight,
  Plus,
  Ruler,
  Search,
  X,
} from "lucide-react";
import { assetBase, loadAsset, type Asset } from "./assets";
import { varieties } from "./produce";
import {
  dimensions,
  format,
  href,
  itemTitle,
  label,
  motionLabels,
  type Model,
} from "./catalog";
import {
  comparisonGroup,
  drawing,
  selectedModels,
  type Drawing,
  type Plane,
} from "./scale";
import { modelInfo } from "./modelInfo";
import { objectType } from "./objectTypes";
import { Copy, Dialog, ExportPack, Link, Save, useStudio } from "./ui";

function Choice({
  model,
  widths,
  choose,
}: {
  model: Model;
  widths?: Model[];
  choose: (model: Model) => void;
}) {
  const [selected, setSelected] = useState(model);
  const grip = modelInfo[selected.name]?.grip_width_mm;
  const spec = [
    dimensions(selected),
    grip != null && format(grip) + " mm grip",
    selected.quality?.status !== "active" && "Extended",
  ]
    .filter(Boolean)
    .join(" · ");
  const { catalog } = useStudio();
  return (
    <div className="choose-row">
      <button type="button" onClick={() => choose(selected)}>
        <img
          src={assetBase(catalog, selected) + selected.name + ".webp"}
          alt=""
          width="72"
          height="54"
          loading="lazy"
        />
        <span>
          <span className="sr-only">Choose </span>
          {itemTitle(selected)}
          <small>{spec}</small>
        </span>
        <Plus size={17} />
      </button>
      {widths && widths.length > 1 && (
        <select
          aria-label={"Width of " + label(model.line ?? model.name)}
          value={selected.name}
          onChange={(event) => setSelected(widths[event.target.selectedIndex])}
        >
          {widths.map((item) => (
            <option key={item.name} value={item.name}>
              {format(item.size[0])} mm
            </option>
          ))}
        </select>
      )}
    </div>
  );
}

function PickModel({
  models,
  replace,
  close,
  choose,
}: {
  models: Model[];
  replace: boolean;
  close: () => void;
  choose: (model: Model) => void;
}) {
  const { catalog, saved, route } = useStudio();
  const [query, setQuery] = useState("");
  const [savedOnly, setSavedOnly] = useState(false);
  const group = comparisonGroup(catalog, models, route.object, route.reuse);
  const [sameType, setSameType] = useState(true);
  const object = sameType ? group : undefined;
  const choices = useMemo(() => {
    const list = catalog
      .search(
        {
          q: query,
          object,
          reuse: route.reuse,
          section: savedOnly ? "saved" : "models",
        },
        saved,
        new Set(models.map((model) => model.name)),
      )
      .result.filter((item): item is Model => item.kind === "model");
    if (!query) {
      const rank = (m: Model) =>
        saved.has(m.name)
          ? 0
          : models.some((other) => other.family === m.family)
            ? 1
            : 2;
      list.sort((a, b) => rank(a) - rank(b));
    }
    return list.slice(0, 60);
  }, [catalog, saved, models, query, savedOnly, route.reuse, object]);
  return (
    <Dialog label={replace ? "Replace model" : "Add a model"} close={close}>
      <label className="search small">
        <Search size={17} />
        <input
          autoFocus
          aria-label="Search comparison models"
          type="search"
          placeholder={
            object ? "Search these models…" : "Search models or codes…"
          }
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </label>
      {group && (
        <label className="only-saved">
          <input
            type="checkbox"
            checked={sameType}
            onChange={(e) => setSameType(e.target.checked)}
          />
          {label(group)} models only
        </label>
      )}
      {!!saved.size && (
        <label className="only-saved">
          <input
            type="checkbox"
            checked={savedOnly}
            onChange={(e) => setSavedOnly(e.target.checked)}
          />
          Saved models only
        </label>
      )}
      <div
        className="choose-list"
        key={JSON.stringify([query, savedOnly, object])}
      >
        {choices.map((model) => (
          <Choice
            key={model.name}
            model={model}
            widths={
              savedOnly
                ? undefined
                : catalog.widths
                    .get(model.name)
                    ?.filter(
                      (m) =>
                        !models.includes(m) &&
                        (!object || objectType(m.name) === object),
                    )
            }
            choose={choose}
          />
        ))}
        {!choices.length && <p>No other models match. Try another search.</p>}
      </div>
    </Dialog>
  );
}

function ModelDrawing({ models, plane }: { models: Model[]; plane: Plane }) {
  const hasGrips = models.some((m) => modelInfo[m.name]?.grip_width_mm != null);
  const { catalog } = useStudio();
  const canvas = useRef<HTMLCanvasElement>(null);
  const [size, setSize] = useState<{ width: number; height: number }>();
  const [render, setRender] = useState<{
    draw: (projection: Drawing) => void;
  }>();
  const [failed, setFailed] = useState(false);
  const [assets, setAssets] = useState<Asset[]>([]);
  const projection = size && drawing(models, plane, size.width, size.height);
  useEffect(() => {
    const target = canvas.current!;
    const observer = new ResizeObserver(() => {
      if (target.clientWidth && target.clientHeight)
        setSize({ width: target.clientWidth, height: target.clientHeight });
    });
    observer.observe(target);
    const controller = new AbortController();
    const { signal } = controller;
    const failed = () => {
      if (!signal.aborted) setFailed(true);
    };
    target.addEventListener("webglcontextlost", failed, { signal });
    async function setup() {
      const [engine, assets] = await Promise.all([
        import("./elevations"),
        Promise.all(models.map((m) => loadAsset(catalog, m, signal))),
      ]);
      if (signal.aborted) return;
      setAssets(assets);
      const draw = await engine.elevations(target, assets, signal);
      if (!signal.aborted) setRender({ draw });
    }
    setup().catch(failed);
    return () => {
      observer.disconnect();
      controller.abort();
    };
  }, [models, catalog]);
  useEffect(() => {
    if (render && size && !failed)
      render.draw(drawing(models, plane, size.width, size.height));
  }, [render, size, plane, models, failed]);
  const vertical = plane === "top" ? "Depth" : "Height";
  const horizontal = plane === "side" ? "Depth" : "Width";
  return (
    <>
      <div
        className="drawing"
        data-status={failed ? "fallback" : render && size ? "ready" : "loading"}
        style={
          {
            "--tick": projection
              ? projection.tick * projection.pixelsPerMM + "px"
              : undefined,
            "--baseline": projection ? projection.baseline + "px" : undefined,
          } as CSSProperties
        }
      >
        <canvas
          ref={canvas}
          aria-label={`${label(plane)} view at a shared scale`}
        />
        {projection && (
          <div className="measurements">
            {projection.outlines.map(({ width, height }, index) => (
              <div key={index}>
                {failed && (
                  <span
                    className="envelope"
                    style={{
                      width: Math.max(1, width * projection.pixelsPerMM),
                      height: Math.max(1, height * projection.pixelsPerMM),
                    }}
                  />
                )}
                <span
                  className="dimension-line"
                  style={{ width: Math.max(1, width * projection.pixelsPerMM) }}
                />
                <span className="width-label">{format(width)} mm</span>
              </div>
            ))}
          </div>
        )}
        {!render && !failed && (
          <span className="loading-elevations">Loading models…</span>
        )}
      </div>
      <div className="scale-reading" aria-live="polite">
        <Ruler size={16} />
        {projection &&
          `${format(projection.tick)} mm per square · ${horizontal} × ${vertical.toLowerCase()}`}
        {failed && " · Dimension outlines"}
      </div>
      <div className="comparison-data">
        {models.map((model, i) => {
          const grip = modelInfo[model.name]?.grip_width_mm;
          const mass = assets[i]?.model?.parts.reduce(
            (sum, p) => sum + p.mass,
            0,
          );
          return (
            <dl key={model.name}>
              {["Width", "Depth", "Height"].map((name, k) => (
                <div key={name}>
                  <dt>{name}</dt>
                  <dd>{format(model.size[k])} mm</dd>
                </div>
              ))}
              <div>
                <dt>Motion</dt>
                <dd>{motionLabels[model.motion]}</dd>
              </div>
              <div>
                <dt>Moving mass (est.)</dt>
                <dd>
                  {mass
                    ? mass >= 1
                      ? format(mass) + " kg"
                      : format(mass * 1000) + " g"
                    : "—"}
                </dd>
              </div>
              {hasGrips && (
                <div>
                  <dt>Grip span</dt>
                  <dd>{grip == null ? "—" : format(grip) + " mm"}</dd>
                </div>
              )}
              <div>
                <dt>Joints</dt>
                <dd>{assets[i]?.joints.length ?? "—"}</dd>
              </div>
            </dl>
          );
        })}
      </div>
    </>
  );
}

export function Compare() {
  const { catalog, route, go } = useStudio();
  const models = useMemo(
    () => selectedModels(catalog, route.compare ?? ""),
    [catalog, route.compare],
  );
  const ids = models.map((m) => m.name);
  const [picker, setPicker] = useState<number | null>(() =>
    models.length < 2 ? models.length : null,
  );
  const plane = route.plane ?? "front";
  const back = { ...route, compare: undefined, plane: undefined };
  const name = route.id ? catalog.byName.get(route.id)?.name : undefined;
  function change(next: string[]) {
    go({ ...route, compare: next.join(",") || "new" }, "replace");
    setPicker(null);
  }
  const add = (
    <button className="btn primary" onClick={() => setPicker(models.length)}>
      <Plus size={16} />
      Add model
    </button>
  );
  return (
    <section className="compare-page">
      <div className="detail-bar">
        <Link className="back" mode="return" to={back}>
          <ArrowLeft size={17} />
          {name
            ? label(name)
            : route.section === "saved"
              ? "Saved"
              : "Asset library"}
        </Link>
        {models.length > 0 && (
          <div>
            <ExportPack name="roboassets-comparison" items={models}>
              Download ZIP
            </ExportPack>
            <Copy
              share
              title="Copy share link"
              value={href({
                compare: ids.join(","),
                plane: route.plane,
                object: route.object,
                reuse: route.object ? route.reuse : undefined,
              })}
            >
              Share
            </Copy>
          </div>
        )}
      </div>
      <div className="compare-head">
        <h1>Compare sizes</h1>
        <div className="planes" role="group" aria-label="Projection">
          {(["front", "side", "top"] as const).map((view) => (
            <button
              key={view}
              aria-pressed={plane === view}
              onClick={() =>
                go(
                  { ...route, plane: view === "front" ? undefined : view },
                  "replace",
                )
              }
            >
              {label(view)}
            </button>
          ))}
        </div>
        {models.length < 4 && add}
      </div>
      {!models.length ? (
        <div className="empty">
          <Ruler />
          <h2>Choose up to four models</h2>
          <p>Compare their dimensions at the same scale.</p>
        </div>
      ) : (
        <div className="compare-scroll">
          <div
            className="compare-board"
            style={{ "--count": models.length } as CSSProperties}
          >
            <div className="compare-titles">
              {models.map((model, index) => (
                <div key={model.name}>
                  <h2>
                    <Link
                      to={{
                        id: model.name,
                        variant: varieties(model.name).length
                          ? "base"
                          : undefined,
                      }}
                    >
                      {itemTitle(model)} <ArrowUpRight size={15} />
                    </Link>
                  </h2>
                  <div>
                    <button
                      className="replace"
                      onClick={() => setPicker(index)}
                      aria-label={"Replace " + itemTitle(model)}
                    >
                      <ArrowLeftRight size={15} />
                      Replace
                    </button>
                    <Save item={model} compact />
                    <button
                      className="icon"
                      title={"Remove " + itemTitle(model)}
                      aria-label={"Remove " + itemTitle(model)}
                      onClick={() =>
                        change(ids.filter((id) => id !== model.name))
                      }
                    >
                      <X size={16} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
            <ModelDrawing key={ids.join(",")} models={models} plane={plane} />
          </div>
        </div>
      )}
      {picker !== null && (
        <PickModel
          models={models}
          replace={picker < models.length}
          close={() => setPicker(null)}
          choose={(m) => {
            const next = [...ids];
            next[picker] = m.name;
            change(next);
          }}
        />
      )}
    </section>
  );
}
