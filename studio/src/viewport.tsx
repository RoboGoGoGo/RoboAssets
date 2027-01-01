import { surfaceModel } from "./surfaceGrasps";
import { CameraPanel } from "./CameraPanel";
import { physicalChanges } from "./edits";
import { gripTarget } from "./grip";
import { tongsTest } from "./tongsTest";
import { pressTest } from "./pressTest";
import { squeezeTest } from "./squeezeTest";
import { peelTest } from "./peelTest";
import { toolTest } from "./toolTests";
import { slideTest } from "./slideTest";
import { ToolPanel } from "./ToolPanel";
import { GripPanel } from "./gripPanel";
import { graspWarning } from "./reviewPanel";
import { useEffect, useRef, useState, useMemo } from "react";
import {
  Car,
  ArrowDownToLine,
  Box,
  Boxes,
  ChevronDown,
  Focus,
  Grid2X2,
  LoaderCircle,
  LocateFixed,
  Maximize,
  Minimize,
  Minus,
  MousePointer2,
  Orbit,
  Pause,
  Play,
  Plus,
  RotateCcw,
  Scan,
  ScanLine,
  SquareDashed,
  X,
} from "lucide-react";
import { WaterButton } from "./WaterButton";
import { DropPanel } from "./dropPanel";
import { DrivePad } from "./drivePad";
import { assetBase, interactionPoints, type Asset } from "./assets";
import { itemTitle, label, type Item } from "./catalog";
import { useStudio } from "./ui";
import type { CameraView, Settings, Viewer } from "./viewer";

const views: Record<CameraView, string> = {
  overview: "Perspective",
  front: "Front",
  back: "Back",
  left: "Left",
  right: "Right",
  top: "Top",
  bottom: "Bottom",
};
type ViewProps = {
  item: Item;
  preview?: string;
  asset?: Asset;
  settings: Settings;
  update: (patch: Partial<Settings>) => void;
  select: (name: string) => void;
  viewer?: Viewer;
  onReady: (value: Viewer) => void;
  failed: boolean;
  onFailure: () => void;
};
export function Viewport({
  item,
  preview,
  asset,
  settings,
  update,
  select,
  viewer,
  onReady,
  failed,
  onFailure,
}: ViewProps) {
  const { catalog } = useStudio();
  const tool =
    item.kind === "model" &&
    (toolTest(item.name, asset?.model) ??
      slideTest(item.name, asset?.model) ??
      peelTest(item.name, asset?.model) ??
      pressTest(item.name, asset?.model) ??
      squeezeTest(item.name, asset?.model) ??
      tongsTest(item.name, asset?.model));
  const grip = useMemo(
    () =>
      asset?.model && viewer?.proxy
        ? gripTarget(surfaceModel(asset.model), viewer.proxy, settings.edits)
        : undefined,
    [asset, viewer, settings.edits],
  );
  const stockOnly =
    physicalChanges(settings.edits) && (viewer?.proxy || viewer?.drive);
  const canvas = useRef<HTMLCanvasElement>(null);
  const markers = useRef<HTMLDivElement>(null);
  const ruler = useRef<HTMLDivElement>(null);
  const [loadingTool, setLoadingTool] = useState(false);
  const [retryTool, setRetryTool] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [point, setPoint] = useState<number>();
  const [angle, setAngle] = useState<CameraView>("overview");
  const handlers = useRef({ select, onReady, onFailure });
  useEffect(() => {
    handlers.current = { select, onReady, onFailure };
  }, [select, onReady, onFailure]);

  useEffect(() => {
    if (!asset || failed) return;
    const controller = new AbortController();
    const { signal } = controller;
    const target = canvas.current!;
    const lost = () => {
      if (!signal.aborted) handlers.current.onFailure();
    };
    target.addEventListener("webglcontextlost", lost, { signal });
    import("./viewer")
      .then(({ createViewer }) => {
        if (signal.aborted) return;
        return createViewer(
          target,
          markers.current!,
          ruler.current!,
          item,
          asset,
          (name) => handlers.current.select(name),
          signal,
        );
      })
      .then((engine) => {
        if (!signal.aborted && engine) handlers.current.onReady(engine);
      })
      .catch(lost);
    return () => controller.abort();
  }, [asset, item, failed]);
  useEffect(() => {
    if (!failed) viewer?.apply(settings);
  }, [viewer, settings, failed]);
  useEffect(() => {
    if (!expanded) return;
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") setExpanded(false);
    }
    window.addEventListener("keydown", escape);
    canvas.current?.focus({ preventScroll: true });
    return () => window.removeEventListener("keydown", escape);
  }, [expanded]);
  const points = asset?.model ? interactionPoints(asset.model) : [];
  const canExplode = asset?.model
    ? asset.model.parts.filter((p) => p.visible).length > 1
    : !!asset?.instances.length;
  const ready = !!viewer && !failed;
  const inspecting =
    ready && !settings.driving && !settings.dropping && !settings.gripping;
  const showPoints =
    ready &&
    settings.points &&
    settings.mode !== "collision" &&
    !settings.isolate;
  function view(name: CameraView) {
    setAngle(name);
    if (settings.follow) update({ follow: false, selected: "" });
    viewer?.view(name);
  }

  return (
    <div
      className={"viewport" + (expanded && ready ? " expanded" : "")}
      data-status={failed ? "fallback" : ready ? "ready" : "loading"}
    >
      <div className="stage">
        <canvas
          ref={canvas}
          aria-label={"Interactive 3D view of " + itemTitle(item)}
          tabIndex={ready ? 0 : -1}
          aria-describedby="view-help"
        />
        {!ready && (
          <div className="preview">
            <img
              src={
                preview ??
                (item.kind === "environment" && !item.robot
                  ? "/room-previews/"
                  : assetBase(catalog, item)) +
                  item.name +
                  ".webp"
              }
              alt={itemTitle(item)}
            />
            <span role="status">
              {failed ? (
                "3D unavailable · Static preview"
              ) : (
                <>
                  <LoaderCircle size={16} className="spin" />
                  Loading 3D…
                </>
              )}
            </span>
          </div>
        )}
        <div className="markers" ref={markers} hidden={!showPoints}>
          {points.map((site, i) => (
            <button
              key={i}
              onClick={() => setPoint(i === point ? undefined : i)}
              aria-label={`${i + 1} ${label(site.name)} · ${site.actions.map(label).join(", ")}`}
              aria-pressed={i === point}
            >
              <span>{i + 1}</span>
              <span>
                {label(site.name)} · {site.actions.map(label).join(", ")}
              </span>
            </button>
          ))}
        </div>
        {ready && settings.driving && viewer.drive && (
          <DrivePad viewer={viewer} exit={() => update({ driving: false })} />
        )}
        {inspecting && (
          <>
            <div className="stage-actions">
              <label className="view-picker glass">
                <Box size={17} />
                <span>{views[angle]}</span>
                <ChevronDown size={14} />
                <select
                  aria-label="Camera view"
                  value={angle}
                  onChange={(e) => view(e.target.value as CameraView)}
                >
                  {Object.entries(views).map(([key, name]) => (
                    <option key={key} value={key}>
                      {name}
                    </option>
                  ))}
                </select>
              </label>
              <div className="glass">
                <button
                  type="button"
                  className="icon"
                  title="Show ground grid"
                  aria-label="Ground grid"
                  aria-pressed={settings.grid}
                  onClick={() => update({ grid: !settings.grid })}
                >
                  <Grid2X2 size={17} />
                </button>
                <button
                  type="button"
                  className="icon"
                  title="Show wireframe"
                  aria-label="Wireframe"
                  aria-pressed={settings.mode === "wire"}
                  onClick={() =>
                    update({
                      mode: settings.mode === "wire" ? "solid" : "wire",
                      selected: "",
                      isolate: false,
                    })
                  }
                >
                  <Boxes size={19} />
                </button>
                {asset?.model && (
                  <button
                    type="button"
                    className="icon"
                    title="Show collision shapes"
                    aria-label="Collision shapes"
                    aria-pressed={settings.mode === "collision"}
                    onClick={() =>
                      update({
                        mode:
                          settings.mode === "collision" ? "solid" : "collision",
                        selected: "",
                        isolate: false,
                        explode: 0,
                      })
                    }
                  >
                    <SquareDashed size={18} />
                  </button>
                )}
                {!!points.length && (
                  <button
                    className="icon"
                    type="button"
                    title="Show interaction points"
                    aria-label="Interaction points"
                    aria-pressed={showPoints}
                    onClick={() =>
                      update({
                        points: !showPoints,
                        mode: "solid",
                        isolate: false,
                        explode: 0,
                      })
                    }
                  >
                    <LocateFixed size={18} />
                  </button>
                )}
                <span className="divider" />
                <button
                  type="button"
                  className="icon"
                  title={expanded ? "Exit expanded view" : "Expand viewer"}
                  aria-label={expanded ? "Exit expanded view" : "Expand viewer"}
                  onClick={() => setExpanded(!expanded)}
                >
                  {expanded ? <Minimize size={17} /> : <Maximize size={17} />}
                </button>
              </div>
            </div>
            <div className="orbit-controls glass">
              <button
                type="button"
                className="icon"
                aria-label="Zoom out"
                title="Zoom out"
                onClick={() => viewer.zoom(1.25)}
              >
                <Minus size={18} />
              </button>
              <button
                type="button"
                className="icon"
                aria-label="Zoom in"
                title="Zoom in"
                onClick={() => viewer.zoom(0.8)}
              >
                <Plus size={18} />
              </button>
              <button
                type="button"
                className="icon"
                aria-label="Fit view"
                title="Fit view"
                onClick={() => {
                  if (settings.follow) update({ follow: false, selected: "" });
                  viewer.frame();
                }}
              >
                <Scan size={18} />
              </button>
              <span className="divider" />
              <button
                type="button"
                className="icon"
                aria-label="Reset camera"
                title="Reset camera (R)"
                onClick={() => {
                  view("overview");
                  update({ rotate: false });
                }}
              >
                <RotateCcw size={17} />
              </button>
              <button
                type="button"
                className="icon"
                aria-label="Auto rotate"
                title={settings.rotate ? "Pause rotation" : "Rotate model"}
                aria-pressed={settings.rotate}
                onClick={() => update({ rotate: !settings.rotate })}
              >
                {settings.rotate ? <Pause size={17} /> : <Play size={17} />}
              </button>
            </div>
            {settings.selected && !settings.follow && (
              <div className="selection glass">
                <span>{label(settings.selected)}</span>
                <button
                  type="button"
                  aria-label="Focus selection"
                  title="Focus selection"
                  className="icon"
                  onClick={() => viewer.focus()}
                >
                  <Focus size={16} />
                </button>
                <button
                  type="button"
                  aria-label="Isolate selection"
                  title="Isolate selection"
                  aria-pressed={settings.isolate}
                  className="icon"
                  onClick={() => update({ isolate: !settings.isolate })}
                >
                  <ScanLine size={16} />
                </button>
                <button
                  type="button"
                  aria-label="Clear selection"
                  title="Clear selection"
                  className="icon"
                  onClick={() => select("")}
                >
                  <X size={16} />
                </button>
              </div>
            )}
          </>
        )}
        <div
          className="ruler"
          ref={ruler}
          hidden={!ready || settings.driving}
          title="Approximate scale at orbit centre"
        />
      </div>
      <div className="stage-foot" id="view-help">
        {ready &&
        tool &&
        settings.toolFrame !== undefined &&
        (!("trials" in tool) || viewer.tongsRun) ? (
          <ToolPanel
            test={"trials" in tool ? viewer.tongsRun! : tool}
            selectTomato={async (key) => {
              if (await viewer.prepareTool(key))
                update({ toolFrame: 0, toolVariety: key });
            }}
            frame={settings.toolFrame}
            show={(frame) => update({ toolFrame: frame })}
          />
        ) : ready && settings.gripping && grip && item.kind === "model" ? (
          <GripPanel
            viewer={viewer}
            target={grip}
            warning={asset?.model?.specimen ? "" : graspWarning(item)}
            exit={() => update({ gripping: false })}
          />
        ) : ready && settings.dropping && viewer.proxy ? (
          <DropPanel viewer={viewer} exit={() => update({ dropping: false })} />
        ) : ready && settings.driving ? (
          <span>Hold W/S to drive · A/D to steer · Space to brake</span>
        ) : ready ? (
          <>
            {tool && !stockOnly && (
              <button
                className="btn"
                disabled={loadingTool}
                onClick={async () => {
                  if (
                    "specimen" in tool ||
                    "glass" in tool ||
                    "trials" in tool
                  ) {
                    setLoadingTool(true);
                    setRetryTool(false);
                    try {
                      if (!(await viewer.prepareTool())) return;
                    } catch {
                      setRetryTool(true);
                      return;
                    } finally {
                      setLoadingTool(false);
                    }
                  }
                  setAngle("overview");
                  update({
                    toolFrame: 0,
                    toolVariety: viewer.tongsRun?.key,
                    mode: "solid",
                    isolate: false,
                    selected: "",
                    explode: 0,
                    points: false,
                    rotate: false,
                  });
                }}
              >
                {"paste" in tool
                  ? "Press test"
                  : "trials" in tool
                    ? loadingTool
                      ? "Loading tomato…"
                      : retryTool
                        ? "Retry tongs test"
                        : "Tongs test"
                    : "specimen" in tool
                      ? loadingTool
                        ? `Loading ${tool.produce.replaceAll("_", " ")}…`
                        : retryTool
                          ? "Retry peel test"
                          : "Peel test"
                      : "glass" in tool
                        ? loadingTool
                          ? "Loading glass…"
                          : retryTool
                            ? "Retry squeeze test"
                            : "Squeeze test"
                        : "joint" in tool
                          ? "Lever test"
                          : "Slide test"}
              </button>
            )}
            {grip && (
              <button
                className="btn grip-button"
                onClick={() => {
                  setAngle("overview");
                  update({
                    gripping: true,
                    mode: "solid",
                    isolate: false,
                    selected: "",
                    explode: 0,
                    points: false,
                    rotate: false,
                  });
                }}
              >
                Grip test
              </button>
            )}
            {asset &&
              item.kind === "model" &&
              !stockOnly &&
              !Object.keys(settings.edits?.surfaces ?? {}).length && (
                <WaterButton
                  key={item.name}
                  name={item.name}
                  title={itemTitle(item)}
                  mesh={asset.glb}
                />
              )}
            {stockOnly ? (
              <span className="hints">
                Reset edits for the original {viewer.proxy ? "drop" : "drive"}{" "}
                test
              </span>
            ) : viewer.proxy ? (
              <button
                className="btn primary"
                onClick={() => {
                  setAngle("overview");
                  update({
                    dropping: true,
                    mode: "solid",
                    isolate: false,
                    selected: "",
                    explode: 0,
                    points: false,
                    rotate: false,
                  });
                }}
              >
                <ArrowDownToLine size={17} /> Drop test
              </button>
            ) : null}
            {stockOnly ? null : viewer.drive ? (
              <button
                className="btn primary"
                onClick={() => {
                  setAngle("overview");
                  update({
                    driving: true,
                    mode: "solid",
                    isolate: false,
                    selected: "",
                    explode: 0,
                    points: false,
                    rotate: false,
                  });
                }}
              >
                <Car size={17} />
                Drive
              </button>
            ) : !viewer.proxy ? (
              <span className="hints">
                {item.kind === "model" ? (
                  <Orbit size={16} />
                ) : (
                  <MousePointer2 size={16} />
                )}
                {settings.mode === "collision"
                  ? "Contact shapes · Select to inspect"
                  : item.kind === "model"
                    ? "Drag to orbit · Scroll to zoom"
                    : "Select an object · Drag to orbit"}
              </span>
            ) : null}
            <span className="sr-only">
              Use arrow keys to orbit, plus and minus to zoom, and R to reset
              the camera.
            </span>
            {canExplode && settings.mode !== "collision" && (
              <label className="explode">
                Explode
                <input
                  aria-label="Explode"
                  type="range"
                  min={0}
                  max={100}
                  value={Math.round(settings.explode * 50)}
                  onChange={(e) =>
                    update({
                      explode: Number(e.target.value) / 50,
                      points: false,
                    })
                  }
                />
                <output>{Math.round(settings.explode * 50)}%</output>
              </label>
            )}
          </>
        ) : (
          <span>
            {failed
              ? "Interactive preview requires WebGL 2. Downloads are separate."
              : "Preparing the scene"}
          </span>
        )}
      </div>
      {ready && viewer.observer && (
        <CameraPanel
          observer={viewer.observer}
          revision={settings}
          context={{
            name: item.name,
            robot: item.kind === "environment" ? item.robot : undefined,
            pose: settings.roomView,
          }}
        />
      )}
    </div>
  );
}
