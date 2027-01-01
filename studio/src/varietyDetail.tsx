import { useEffect, useMemo, useState } from "react";
import { ArrowLeft, ArrowUpRight, Download, RefreshCw } from "lucide-react";
import { download, loadSpecimen, type Asset } from "./assets";
import { dimensions, href, label, type Model, type Vec3 } from "./catalog";
import { kitchenLink } from "./produceLinks";
import { varietyPreview, varietyTitle, type Specimen } from "./produce";
import { Copy, Link, repository, useStudio } from "./ui";
import { VarietyPicker } from "./varietyPicker";
import { Viewport } from "./viewport";
import type { Settings, Viewer } from "./viewer";

export function VarietyDetail({
  model,
  choice,
}: {
  model: Model;
  choice: Specimen;
}) {
  const { route } = useStudio();
  const [viewer, setViewer] = useState<Viewer>();
  const [asset, setAsset] = useState<Asset>();
  const [failed, setFailed] = useState(false);
  const [staticOnly, setStaticOnly] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [settings, setSettings] = useState<Settings>({
    fractions: {},
    explode: 0,
    mode: "solid",
    selected: "",
    isolate: false,
    grid: false,
    points: false,
    rotate: false,
  });
  const item = useMemo<Model>(
    () => ({
      ...model,
      title: varietyTitle(choice),
      size: choice.size_mm as Vec3,
      interactions: ["grasp"],
      motion: "free",
      quality: undefined,
      product: undefined,
    }),
    [model, choice],
  );
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    loadSpecimen(choice, signal)
      .then((value) => {
        if (!signal.aborted) setAsset(value);
      })
      .catch(() => {
        if (!signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, [choice, attempt]);
  function update(patch: Partial<Settings>) {
    setSettings((s) => ({
      ...s,
      ...(patch.points ? { dropping: false } : {}),
      ...(patch.points ||
      patch.selected !== undefined ||
      patch.mode ||
      patch.explode
        ? { gripping: false }
        : {}),
      ...patch,
    }));
  }
  const kitchen = kitchenLink(choice, null);
  const code = `import roboassets as ra\nmodel = ra.load_variant("${choice.food}", "${choice.key}")`;
  const back = { ...route, id: undefined, variant: undefined };
  return (
    <article className="detail variety-detail">
      <div className="detail-bar">
        <Link className="back" to={back} mode="return">
          <ArrowLeft size={17} />{" "}
          {route.section === "saved" ? "Saved" : "Models"}
        </Link>
        <div>
          {kitchen && (
            <a className="btn" href={kitchen.href}>
              View in kitchen <ArrowUpRight size={15} />
            </a>
          )}
          <Copy
            share
            title="Copy share link"
            value={href({ id: model.name, variant: choice.key })}
          >
            Share
          </Copy>
        </div>
      </div>
      <div className="workspace">
        <Viewport
          item={item}
          asset={asset}
          preview={varietyPreview(choice)}
          settings={settings}
          update={update}
          select={(selected) => update({ selected, isolate: false })}
          viewer={viewer}
          onReady={setViewer}
          failed={staticOnly || failed}
          onFailure={() => setStaticOnly(true)}
        />
        <div className="inspector">
          <div className="descriptor">
            <div className="meta">
              <span className="tag">
                <span className="dot free" />
                Whole produce
              </span>
              <Link to={{ object: choice.food, reuse: "all" }}>
                {label(choice.food)}
              </Link>
              <code>{choice.key}</code>
            </div>
            <h1>{item.title}</h1>
            <dl className="sizes">
              <div>
                <dt>Grip span</dt>
                <dd>
                  {choice.grip_width_mm}
                  <span> mm</span>
                </dd>
              </div>
              <div>
                <dt>Height</dt>
                <dd>
                  {choice.size_mm[2]}
                  <span> mm</span>
                </dd>
              </div>
              <div>
                <dt>Mass</dt>
                <dd>
                  {choice.mass_g}
                  <span> g</span>
                </dd>
              </div>
            </dl>
          </div>
          <VarietyPicker food={choice.food} selected={choice} />
          <div className="inspector-section file-buttons">
            {failed ? (
              <div role="alert" className="error-box">
                <p>Couldn’t verify the files for {choice.label}.</p>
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
              <div>
                {(["ggg", "glb"] as const).map((format) => (
                  <button
                    key={format}
                    className={"btn" + (format === "ggg" ? " primary" : "")}
                    disabled={!asset}
                    onClick={() =>
                      asset &&
                      download(
                        format === "ggg" ? asset.native : asset.glb,
                        choice.key + "." + format,
                      )
                    }
                  >
                    <Download size={15} />{" "}
                    {format === "ggg" ? "Native GGG" : "3D model GLB"}
                  </button>
                ))}
              </div>
            )}
            <p>
              {dimensions(item)} · {choice.color} ·{" "}
              {choice.shape.replaceAll("_", " ")}
            </p>
            <p>
              Grip points sit {+choice.grip_height_mm.toFixed(2)} mm above the
              support. The guided lift uses two contact points. The drop test
              uses a rigid proxy.
            </p>
            {!kitchen && <p>No compatible sample kitchen placement.</p>}
            <p>
              Estimated dimensions and mass.{" "}
              <a
                className="link-text"
                href={repository + "/blob/main/docs/fresh.md"}
              >
                Geometry and sources <ArrowUpRight size={13} />
              </a>
            </p>
          </div>
          <div className="inspector-section usage">
            <div>
              <pre>{code}</pre>
              <Copy title="Copy Python code" value={code} />
            </div>
          </div>
          <div className="inspector-section">
            <Link className="link-text" to={{ ...route, variant: "base" }}>
              Original {label(choice.food).toLowerCase()} model ·{" "}
              {dimensions(model)}
            </Link>
          </div>
        </div>
      </div>
    </article>
  );
}
