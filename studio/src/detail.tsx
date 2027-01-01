import { ObjectPicker } from "./objectPicker";
import { inModelStrip } from "./objectTypes";
import { capacity, modelInfo } from "./modelInfo";
import { PackageSummary } from "./PackageSummary";
import { modelKitchen } from "./modelLinks";
import { freshSlots, produce, specimenModel, varieties } from "./produce";
import { VarietyDetail } from "./varietyDetail";
import { omitted, roomParts } from "./roomSetup";
import { FloorPlan } from "./floorPlan";
import { equipmentMeasurement } from "./measureEquipment";
import { EquipmentControls } from "./equipment";
import { quince, sliceThickness } from "./prototypes";
import { StrikePanel } from "./strikePanel";
import { ReviewNote, ElectronicsNote, inspectedProduct } from "./reviewPanel";
import { isExtended } from "./modelGroups";
import { EditPanel } from "./editPanel";
import { useFurniture } from "./useFurniture";
import { useEffect, useMemo, useState, useRef } from "react";
import {
  ArrowLeft,
  ArrowUpRight,
  ChevronRight,
  LocateFixed,
  RefreshCw,
  Ruler,
} from "lucide-react";
import { loadAsset, roomTarget, type Asset } from "./assets";
import {
  collections,
  format,
  holds,
  inScope,
  href,
  kindLabels,
  itemTitle,
  originLabel,
  label,
  motionLabels,
  modelVariety,
  sectionFor,
  reuseLabels,
  type Item,
  type Route,
} from "./catalog";
import {
  Configure,
  Contents,
  FileButtons,
  JointPanel,
  ModelInfo,
  Usage,
} from "./inspector";
import { Card } from "./library";
import { Copy, Link, Save, useStudio } from "./ui";
import { DevicePanel, useDevice, CapturePanel } from "./devicePanel";
import { Viewport } from "./viewport";
import type { Settings, Viewer } from "./viewer";

function More({ item }: { item: Item }) {
  const { catalog, route } = useStudio();
  if (item.kind !== "model") return null;
  const layouts = catalog.items.filter(
    (i) => i.kind !== "model" && i.parts.includes(item.name),
  );
  const other = catalog.designs.filter(
    (m) =>
      inScope(m, route.reuse) &&
      !inspectedProduct(item) &&
      item.family !== "mallets" &&
      m.family === item.family &&
      m.name !== item.name &&
      (!item.line || m.line !== item.line),
  );
  if (!layouts.length && !other.length) return null;
  return (
    <section className="more">
      {layouts.length > 0 && (
        <>
          <h2>Used in</h2>
          <div className="cards grid">
            {layouts.map((i) => (
              <Card
                item={i}
                key={i.name}
                to={{ section: sectionFor(i), id: i.name }}
              />
            ))}
          </div>
        </>
      )}
      {other.length > 0 && (
        <>
          <div className="section-head">
            <h2>More in {label(item.family)}</h2>
            <Link
              className="link-text"
              to={{ family: item.family, reuse: route.reuse }}
            >
              View family <ChevronRight size={15} />
            </Link>
          </div>
          <div className="cards grid">
            {other.slice(0, 4).map((i) => (
              <Card
                item={i}
                key={i.name}
                to={{ id: i.name, family: i.family, reuse: route.reuse }}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export function Detail({ item }: { item: Item }) {
  const { route } = useStudio();
  const available = item.kind === "environment" ? item.robots : undefined;
  let robot: string | undefined;
  if (available && route.robot === "preset")
    robot = available.length === 1 ? available[0] : "preset";
  else if (route.robot && available?.includes(route.robot)) robot = route.robot;
  const configured = useMemo(
    () => (robot ? { ...item, robot } : item),
    [item, robot],
  );
  if (item.kind === "model") {
    const choice = modelVariety(item.name, route);
    if (choice)
      return <VarietyDetail key={choice.key} model={item} choice={choice} />;
    if (route.variant && route.variant !== "base")
      return (
        <div className="empty">
          <h1>Variety unavailable</h1>
          <p>
            There is no {label(item.name).toLowerCase()} variety with that key.
          </p>
          <Link className="btn primary" to={{ id: item.name }}>
            See available varieties
          </Link>
        </div>
      );
  }
  return <ConfiguredDetail key={robot ?? "room"} item={configured} />;
}

function ConfiguredDetail({ item }: { item: Item }) {
  const { route, go, catalog } = useStudio();
  const [attempt, setAttempt] = useState(0);
  const [asset, setAsset] = useState<Asset>();
  const [failed, setFailed] = useState(false);
  const [viewer, setViewer] = useState<Viewer>();
  const [staticOnly, setStaticOnly] = useState(false);
  const [settings, setSettings] = useState<Settings>({
    fractions: {},
    explode: 0,
    mode: "solid",
    selected: "",
    isolate: false,
    grid: false,
    points: false,
    rotate: false,
    follow: false,
  });
  useEffect(() => {
    const controller = new AbortController();
    loadAsset(catalog, item, controller.signal)
      .then((result) => {
        if (!controller.signal.aborted) setAsset(result);
      })
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, [catalog, item, attempt]);
  useEffect(() => {
    if (asset?.instances.some((i) => i.name === route.instance)) {
      setSettings((s) =>
        s.selected === route.instance
          ? s
          : { ...s, selected: route.instance!, isolate: false, follow: false },
      );
    }
  }, [asset, route.instance]);

  const layout = item.kind !== "model";
  const adjustable = !layout && !!item.line;
  const reuse = isExtended(route) ? route.reuse : undefined;
  const equipment = !layout && item.equipment;
  const usage = !equipment && asset && (
    <Usage key={route.instance} item={item} asset={asset} />
  );
  const target = asset && roomTarget(item, asset);
  const origin = route.from ? catalog.byName.get(route.from) : null;
  const parent = origin && origin.kind !== "model" ? origin : null;
  const back: Route = {
    ...route,
    section: route.section ?? sectionFor(parent ?? item),
    id: parent?.name,
    variant: undefined,
    instance: parent ? route.instance : undefined,
    robot: parent ? route.robot : undefined,
    from: undefined,
  };
  const share = href({
    id: item.name,
    variant: varieties(item.name).length ? "base" : undefined,
    reuse,
    robot: item.kind === "environment" ? item.robot : undefined,
    instance: layout && settings.selected ? settings.selected : undefined,
  });
  const subtitle = back.equipment
    ? "Kitchen equipment"
    : parent
      ? label(parent.name)
      : back.section === "saved"
        ? "Saved"
        : layout
          ? item.kind === "set"
            ? "Sets"
            : "Environments"
          : isExtended(route)
            ? reuseLabels.extended
            : "Asset library";
  const actions = useRef<((action: object) => void) | undefined>(undefined);
  function update(patch: Partial<Settings>) {
    const q = patch.fractions;
    if (
      item.name === "dishwasher" &&
      q &&
      ((q.lower_rack ?? 0) > 0 || (q.upper_rack ?? 0) > 0) &&
      q.door !== 1
    ) {
      // The horizontal door supports the extended baskets.
      patch = {
        ...patch,
        fractions:
          q.door !== settings.fractions.door
            ? { ...q, lower_rack: 0, upper_rack: 0 }
            : { ...q, door: 1 },
      };
    }
    if ("edits" in patch)
      actions.current?.({ kind: "customize", edits: patch.edits ?? null });
    if (patch.fractions)
      actions.current?.({ kind: "pose", fractions: patch.fractions });
    if ("roomView" in patch)
      actions.current?.({ kind: "view", roomView: patch.roomView ?? null });
    const exitGrip =
      patch.points ||
      patch.selected !== undefined ||
      patch.mode ||
      patch.explode ||
      "edits" in patch;
    setSettings((s) => ({
      ...s,
      ...(patch.points ? { driving: false, dropping: false } : {}),
      ...(exitGrip ? { gripping: false, toolFrame: undefined } : {}),
      ...(patch.selected !== undefined || patch.isolate || patch.explode
        ? { follow: false }
        : {}),
      ...patch,
    }));
    if (
      layout &&
      patch.selected !== undefined &&
      patch.selected !== route.instance
    )
      go({ ...route, instance: patch.selected }, "replace");
  }
  const session = useDevice(item, asset, settings.fractions, actions);
  const displayed = session
    ? { ...settings, fractions: session.fractions, feedback: session.feedback }
    : settings;
  const measurement =
    equipment &&
    asset &&
    equipmentMeasurement(asset, displayed.fractions, settings.edits?.scale);
  const furniture = useFurniture(
    item,
    asset,
    item.name === "sink" ? displayed : settings,
    (patch) => {
      if (item.name === "sink" && patch.fractions)
        session?.manual(patch.fractions);
      update(patch);
    },
  );
  function select(name: string) {
    if (furniture?.select(name)) return;
    const key = session?.device.bindings[name];
    if (
      session &&
      key &&
      settings.mode === "solid" &&
      !settings.isolate &&
      !settings.explode
    ) {
      session.run(
        key === session.device.start && session.state.running ? "Stop" : key,
        name,
      );
      return;
    }
    update({ selected: name, isolate: false });
  }
  function focusInstance(instance: string) {
    if (!viewer) return;
    if (settings.selected === instance) {
      select("");
      viewer.frame();
      return;
    }
    const patch = { selected: instance, isolate: false, follow: false };
    update(patch);
    viewer.apply({ ...settings, ...patch });
    viewer.focus();
  }
  const ready = !!viewer && !staticOnly;
  const kitchen = !layout && !settings.edits && modelKitchen(item.name);
  const volume =
    !layout && capacity(modelInfo[item.name], settings.edits?.scale);
  return (
    <article className="detail">
      <div className={kitchen ? "detail-bar with-kitchen" : "detail-bar"}>
        <Link className="back" to={back} mode="return">
          <ArrowLeft size={17} />
          {subtitle}
        </Link>
        <div>
          {kitchen && (
            <a className="btn" href={kitchen}>
              View in kitchen <ArrowUpRight size={15} />
            </a>
          )}
          {!layout && !equipment && (
            <Link
              className="btn to-compare"
              aria-label="Compare sizes"
              title="Compare sizes"
              to={{ ...route, compare: item.name }}
            >
              <Ruler size={17} />
              <span>Compare</span>
            </Link>
          )}
          {!equipment && <Save item={item} />}
          <Copy share title="Copy share link" value={share}>
            Share
          </Copy>
        </div>
      </div>
      <div className="workspace">
        <Viewport
          item={item}
          asset={asset}
          settings={displayed}
          update={update}
          select={select}
          viewer={viewer}
          onReady={setViewer}
          failed={staticOnly || failed}
          onFailure={() => setStaticOnly(true)}
        />
        <div className="inspector">
          <div className="descriptor">
            <div className="meta">
              <span className="tag">
                <span className={"dot " + (layout ? item.kind : item.motion)} />
                {layout ? kindLabels[item.kind] : motionLabels[item.motion]}
              </span>
              {layout ? (
                <span>{new Set(roomParts(item)).size} distinct models</span>
              ) : (
                <Link
                  to={{
                    family: item.family,
                    reuse:
                      item.quality?.status !== "active" && !isExtended(route)
                        ? "all"
                        : route.reuse,
                  }}
                >
                  {label(item.family)}
                </Link>
              )}
              {!layout && item.handle && <span>{item.handle}</span>}
              {!layout && item.codes.map((c) => <code key={c}>{c}</code>)}
            </div>
            <h1>
              {route.collection === "products" &&
              item.kind === "model" &&
              item.product
                ? item.product.name
                : itemTitle(item)}
            </h1>
            <div className="asset-id">
              <code>{item.name}</code>
              <Copy title="Copy asset ID" value={item.name} />
            </div>
            {equipment && (
              <div className="room-summary">
                <p>
                  <strong>
                    {equipment.active
                      ? "Active equipment"
                      : "Equipment preview"}
                  </strong>{" "}
                  · {equipment.notes}
                </p>
                <p>{equipment.finding}</p>
                {measurement && (
                  <p>
                    {measurement.label}{" "}
                    <output>{measurement.mm.toFixed(1)} mm</output>
                  </p>
                )}
                {item.name === quince.name && (
                  <p>
                    Slice thickness{" "}
                    <output>
                      {sliceThickness(
                        displayed.fractions.fence ?? 0,
                        settings.edits?.scale,
                      ).toFixed(1)}{" "}
                      mm
                    </output>
                  </p>
                )}
                {asset && ready && (
                  <EquipmentControls
                    asset={asset}
                    fractions={displayed.fractions}
                    setPose={(fractions) => update({ fractions })}
                  />
                )}
                <p>
                  Dimensions and masses are estimates. Download the GGG or use{" "}
                  <code>equipment.load("{item.name}")</code> in Python.
                </p>
              </div>
            )}
            {item.kind === "model" && item.quality && (
              <div className="room-summary">
                {item.quality.status && item.quality.status !== "active" ? (
                  <ReviewNote item={item} reason={item.quality.status} />
                ) : item.quality.review && inspectedProduct(item) ? (
                  <ReviewNote item={item} reason={item.quality.review} />
                ) : (
                  item.quality.review && (
                    <p className="review-notice">
                      <strong>Active · Review note</strong> ·{" "}
                      {item.family === "mallets"
                        ? "Dimensions and mass are estimates. Test either face below."
                        : holds[item.quality.review]}
                    </p>
                  )
                )}
                <ElectronicsNote item={item} />
                {item.quality.origin && (
                  <p className="model-credit">
                    <Link to={{ reuse, origin: item.quality.origin.kind }}>
                      {originLabel(item.quality.origin, item.sources)}
                    </Link>
                    {" · "}
                    <a
                      className="link-text"
                      href={item.quality.origin.source}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Source
                    </a>
                    {" · "}
                    {item.sources?.includes("robocasa") ? (
                      <>
                        <Link to={{ source: "robocasa" }}>RoboCasa365</Link> ·{" "}
                        {item.quality.origin.license === "CC BY 4.0" ? (
                          <a
                            href="https://creativecommons.org/licenses/by/4.0/"
                            className="link-text"
                          >
                            CC BY 4.0
                          </a>
                        ) : (
                          item.quality.origin.license
                        )}
                      </>
                    ) : (
                      item.quality.origin.license
                    )}
                    {item.quality.origin.note && (
                      <>
                        <br />
                        {item.quality.origin.note}
                      </>
                    )}
                  </p>
                )}
                <p>
                  <Link to={{ reuse, collection: item.quality.collection }}>
                    {collections[item.quality.collection]}
                  </Link>
                  {" · "}
                  <Link to={{ reuse, q: item.quality.grade }}>
                    {item.quality.grade}
                  </Link>
                  {" · "}
                  {item.product ? (
                    <>
                      {item.supplement || route.collection === "products"
                        ? ""
                        : item.product.name + " · "}
                      <a
                        className="link-text"
                        href={item.product.source}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {item.quality.definition === "data/captures.json"
                          ? "source scan"
                          : "reference product"}
                      </a>
                    </>
                  ) : (
                    "No direct product match"
                  )}
                </p>
                {item.quality.definition === "data/captures.json" && (
                  <p>
                    {item.product && "Some scans show retail packaging. "}
                    The GLB contains the textured mesh. Physics uses a rigid box
                    with estimated mass and grasp sites.
                  </p>
                )}
                {!item.product &&
                  item.quality.definition !== "data/captures.json" &&
                  item.quality.references.map((ref) => (
                    <p key={ref.scope}>
                      {label(ref.scope)} comparison ·{" "}
                      <a
                        className="link-text"
                        href={ref.source}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {ref.name}
                      </a>
                    </p>
                  ))}
                {Object.hasOwn(freshSlots, item.name) &&
                  freshSlots[item.name].length > 0 && (
                    <p>
                      <a
                        className="link-text"
                        href={href({
                          id: specimenModel(produce[freshSlots[item.name][0]]),
                          variant: freshSlots[item.name][0],
                        })}
                      >
                        Inspect whole varieties in 3D <ArrowUpRight size={15} />
                      </a>
                    </p>
                  )}
                {item.quality.product_variants.length > 1 &&
                  !inModelStrip(item.name, item.quality.product_variants) && (
                    <p>
                      Other models of this product{" · "}
                      {item.quality.product_variants
                        .filter((id) => id !== item.name)
                        .map((id) => (
                          <Link
                            className="link-text"
                            key={id}
                            to={{ ...route, id }}
                          >
                            {label(id)}
                          </Link>
                        ))}
                    </p>
                  )}
                {item.quality.specification ? (
                  <p>
                    {item.quality.specification.material} ·{" "}
                    {item.quality.specification.capacity_ml} mL ·{" "}
                    {item.quality.specification.closure_mm} mm closure ·{" "}
                    {item.quality.specification.bore_mm} mm bore. Diameter and
                    closed height follow the supplier catalog. Empty mass and
                    thread behavior are estimates.
                  </p>
                ) : (
                  <p>
                    Dimensions and mass are estimates. Appearance and behavior
                    have no physical validation.
                  </p>
                )}
              </div>
            )}
            {item.kind === "environment" && item.description && (
              <div className="room-summary">
                <label className="field">
                  Add robot
                  <select
                    value={item.robot ?? ""}
                    onChange={(e) =>
                      go({
                        ...route,
                        robot: e.target.value || undefined,
                        instance: undefined,
                      })
                    }
                  >
                    <option value="">No robot</option>
                    {item.robots?.map((id) => (
                      <option key={id} value={id}>
                        {id === "mobile_panda" ? "Mobile Panda" : label(id)}
                      </option>
                    ))}
                    {(item.robots?.length ?? 0) > 1 && (
                      <option value="preset">Both robots</option>
                    )}
                  </select>
                </label>
                {item.robot && (
                  <button
                    className="btn"
                    onClick={() =>
                      go({ ...route, robot: undefined, instance: undefined })
                    }
                  >
                    Remove robot
                  </button>
                )}
                {item.robot &&
                  (item.robots?.length === 1 || item.robot === "preset") && (
                    <p>{item.description}</p>
                  )}
                {item.name.endsWith("_kitchen") && (
                  <a className="link-text" href="/kitchens/">
                    Design a kitchen
                  </a>
                )}
                <FloorPlan
                  key={item.name}
                  room={item}
                  selected={settings.selected}
                  focus={ready ? focusInstance : undefined}
                />
                {item.robots
                  ?.filter((id) => !omitted(item).has(id))
                  .map((id) => {
                    const instance =
                      asset?.instances.find((p) => (p.asset ?? p.name) === id)
                        ?.name ?? id;
                    const selected = settings.selected === instance;
                    return (
                      <div key={id} className="room-unit">
                        <Link
                          to={{ ...route, id, instance, from: item.name }}
                          aria-label={"Open model " + label(id)}
                        >
                          <img
                            src={catalog.base + id + ".webp"}
                            alt=""
                            width={54}
                            height={41}
                          />
                          <span>{label(id)}</span>
                          <ArrowUpRight size={15} />
                        </Link>
                        {ready && (
                          <button
                            className="icon"
                            type="button"
                            title={
                              selected
                                ? "Show whole environment"
                                : "Focus robot in room"
                            }
                            aria-label={
                              selected
                                ? "Show whole environment"
                                : "Focus " + label(id) + " in room"
                            }
                            aria-pressed={selected}
                            onClick={() => focusInstance(instance)}
                          >
                            <LocateFixed size={17} />
                          </button>
                        )}
                      </div>
                    );
                  })}
                {ready && target && (
                  <button
                    className="btn follow-object"
                    aria-pressed={!!settings.follow}
                    onClick={() =>
                      update({
                        follow: !settings.follow,
                        selected: settings.follow ? "" : target.name,
                        isolate: false,
                        explode: 0,
                      })
                    }
                  >
                    <LocateFixed size={15} />
                    Follow {label(target.asset ?? target.name).toLowerCase()}
                  </button>
                )}
                {ready && asset?.roomViews?.length ? (
                  <div
                    className="robot-poses"
                    role="group"
                    aria-label="Room preview"
                  >
                    <button
                      className="btn"
                      aria-pressed={!settings.roomView}
                      onClick={() => update({ roomView: undefined })}
                    >
                      Start
                    </button>
                    {asset.roomViews.map(({ title }) => (
                      <button
                        key={title}
                        className="btn"
                        aria-pressed={settings.roomView === title}
                        onClick={() => update({ roomView: title })}
                      >
                        {title}
                      </button>
                    ))}
                  </div>
                ) : null}
              </div>
            )}
            <dl className="sizes">
              {["Width", "Depth", "Height"].map((n, i) => (
                <div key={n}>
                  <dt>{n}</dt>
                  <dd>
                    {format(item.size[i] * (settings.edits?.scale ?? 1))}
                    <span> mm</span>
                  </dd>
                </div>
              ))}
            </dl>
            {volume && <p className="model-capacity">{volume}</p>}
            {!layout && !settings.edits && (
              <PackageSummary info={modelInfo[item.name]} physical />
            )}
          </div>
          {!layout && <ObjectPicker model={item} />}
          {!layout && <Configure model={item} />}
          {failed ? (
            <div className="error-box" role="alert">
              <p>Couldn’t load the asset files.</p>
              <button
                className="btn"
                onClick={() => {
                  setFailed(false);
                  setAttempt(attempt + 1);
                }}
              >
                <RefreshCw size={15} />
                Retry
              </button>
            </div>
          ) : (
            asset && (
              <>
                {!layout && item.family === "mallets" && asset.model && (
                  <StrikePanel key={asset.name} model={asset.model} />
                )}
                {!layout && (
                  <EditPanel
                    asset={asset}
                    settings={settings}
                    update={update}
                    ready={ready}
                  />
                )}
                {session && ready && (
                  <DevicePanel
                    moveRack={(key) => furniture?.toggle(key)}
                    moveTank={() => furniture?.toggle("water_tank")}
                    session={session}
                    reset={() => {
                      furniture?.stop();
                      session.reset();
                      update({ fractions: {} });
                    }}
                  />
                )}
                {adjustable && usage}
                {!layout && ready && (
                  <JointPanel
                    furniture={furniture}
                    key={`joints:${asset.name}`}
                    onInspect={() => viewer?.focusSample()}
                    sewingView={(scope) => viewer?.sewingView(scope)}
                    model={item}
                    asset={asset}
                    settings={displayed}
                    manualFractions={
                      ["microwave", "dishwasher"].includes(item.name)
                        ? settings.fractions
                        : undefined
                    }
                    update={(patch) => {
                      if (patch.fractions) furniture?.stop();
                      if (session && patch.fractions)
                        session.manual(patch.fractions);
                      update(patch);
                    }}
                  />
                )}
                {layout && (
                  <Contents
                    asset={asset}
                    settings={displayed}
                    select={select}
                  />
                )}
                {ready && (
                  <CapturePanel
                    actions={actions}
                    item={item}
                    session={session}
                    settings={displayed}
                    viewer={viewer}
                  />
                )}
                <FileButtons item={item} asset={asset} />
                {!layout && (
                  <ModelInfo
                    model={item}
                    asset={asset}
                    settings={displayed}
                    update={update}
                    ready={ready}
                  />
                )}
                {!adjustable && usage}
              </>
            )
          )}
        </div>
      </div>
      <More item={item} />
    </article>
  );
}
