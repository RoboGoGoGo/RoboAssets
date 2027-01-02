import { hasSurfaceGrasp } from "./surfaceGrasps";
import { inModelStrip } from "./objectTypes";
import { useMemo } from "react";
import { defaultWidth } from "../../browser/designs";
import checks from "../data/geometry-checks.json";
import productChecks from "../data/product-checks.json";
import { operation } from "../../browser/devices";
import records from "../data/archive-evidence.json";
import { extendedCounts, modelVariants, guidance } from "./modelGroups";
import {
  reasons,
  format,
  visualReviews,
  shapes,
  visualIssues,
  holds,
  itemTitle,
  label,
  type Item,
  type Model,
} from "./catalog";
import { Link, useStudio } from "./ui";

type Note = {
  preset?: string;
  peer?: string;
  delta?: number;
  iou?: number;
  reviewRevision?: string;
  gaps?: number[];
  currentGaps?: number[];
  recipeCount?: number;
  finding?: string;
};
const notes: Record<string, Note> = records;

export function ExtendedBar({ result }: { result: Item[] }) {
  const { catalog, route, saved } = useStudio();
  const counts = useMemo(
    () =>
      extendedCounts(
        route.reuse === "extended"
          ? result
          : catalog.search(
              { ...route, reuse: "extended", sort: "featured" },
              saved,
            ).result,
      ),
    [catalog, route, result, saved],
  );
  const current = route.reuse as keyof typeof reasons | "extended";
  return (
    <section className="extended-bar" aria-label="Extended model review">
      <nav aria-label="Extended model filters">
        {(
          ["extended", ...Object.keys(reasons)] as (
            keyof typeof reasons | "extended"
          )[]
        ).map((k) => {
          if (k !== "extended" && !counts[k] && current !== k) return null;
          return (
            <Link
              key={k}
              aria-current={current === k ? "page" : undefined}
              to={{ ...route, reuse: k, page: undefined }}
            >
              {k === "extended" ? "All extended models" : reasons[k]}{" "}
              <b>{format(counts[k] ?? 0)}</b>
            </Link>
          );
        })}
      </nav>
      <p>
        {route.feature === "electronics_review"
          ? "These devices have simulated controls. Check the review notes before use."
          : current === "extended"
            ? "Browse additional models, variants and assemblies. Choose a filter to see which details need review."
            : current === "review"
              ? "Entries that share a construction appear together. Open a card to select a variant and check its individual findings."
              : guidance[current]}
        {current === "extended" &&
          (!route.category || route.category === "kitchen") &&
          !route.feature &&
          !route.collection &&
          !route.q && (
            <>
              {" "}
              <Link to={{ reuse: "extended", equipment: "combined" }}>
                Browse all kitchen mechanisms
              </Link>
            </>
          )}
        {route.category === "electronics" && !route.feature && (
          <>
            {" "}
            <Link
              to={{ ...route, feature: "electronics_review", page: undefined }}
            >
              Review shortlisted devices
            </Link>
          </>
        )}
      </p>
    </section>
  );
}

export function ElectronicsNote({ item }: { item: Model }) {
  const { catalog } = useStudio();
  const widths = catalog.widths.get(item.name);
  const review = visualReviews[widths ? defaultWidth(widths).name : item.name];
  if (!review) return null;
  return (
    <p className="review-notice" aria-label="Electronics visual review">
      <strong>
        {review === "package" ? "Boxed product" : "Visual review"}
      </strong>
      {" · "}
      {shapes[item.name] && shapes[item.name].distinction + " "}
      {visualIssues[review]}
    </p>
  );
}

type SurfaceCheck = { gaps?: number[]; collapsed?: number; missing?: boolean };
const surfaces: Record<string, SurfaceCheck> = { ...checks, ...productChecks };
export function graspWarning(item: Model) {
  if (hasSurfaceGrasp(item.name)) return "Using mesh contacts.";
  if (notes[item.name]?.currentGaps) return "";
  const gaps = surfaces[item.name]?.gaps ?? notes[item.name]?.gaps;
  if (gaps?.some((x) => x > 1))
    return `Stock grasp point is ${Math.max(...gaps)} mm from the mesh.`;
  if (item.quality?.review === "grasp" || item.quality?.status === "grasp")
    return "Check the flagged grasp placement.";
  return "";
}
export function inspectedProduct(item: Model) {
  return Object.hasOwn(productChecks, item.name);
}

function GeometryCheck({ item }: { item: Model }) {
  const current = notes[item.name]?.currentGaps;
  const check: SurfaceCheck = current ? { gaps: current } : surfaces[item.name];
  if (hasSurfaceGrasp(item.name))
    return (
      <p>
        Grip test uses mesh contacts within 0.01 mm of the surface. Download
        Surface GGG to use them in Python. The original GGG retains the stock
        annotations.
      </p>
    );
  if (!check) return null;
  const gaps = check.gaps;
  return (
    <>
      {check.missing && <p>No paired grasp sites identified on this preset.</p>}
      {gaps && (
        <p>
          Distance to the mesh · Left {gaps[0]} mm · Right {gaps[1]} mm.
          {Math.max(...gaps) > 1 && " Check grasp placement before use."}
        </p>
      )}
      {check.collapsed && (
        <p>
          Collapsed triangles excluded from the measurement · {check.collapsed}
        </p>
      )}
    </>
  );
}

export function ReviewNote({
  item,
  reason,
}: {
  item: Model;
  reason: keyof typeof holds;
}) {
  const { catalog, route, go } = useStudio();
  const widths = catalog.widths.get(item.name);
  const variants = modelVariants(item, catalog.widths);
  const note = notes[widths ? defaultWidth(widths).name : item.name];
  const peer = note?.peer && catalog.byName.get(note.peer);
  const preset = note?.preset && catalog.byName.get(note.preset);
  const active = item.quality?.status === "active";
  const oldLayout = note?.reviewRevision && note.delta !== undefined;
  const family = { reuse: reason, family: item.family };
  return (
    <section
      className="review-note"
      aria-label={active ? "Product review" : "Extended model review"}
    >
      <h2>
        {active ? "Active" : "Extended"} ·{" "}
        {note?.currentGaps
          ? "Updated grasp sites"
          : oldLayout
            ? "Earlier geometry comparison"
            : note?.reviewRevision
              ? "Earlier preview comparison"
              : reasons[reason]}
      </h2>
      {active && (
        <p>
          Rigid object · Drop and reset checked.{" "}
          {operation(item)
            ? "Simulated controls available."
            : "No simulated device controls."}
        </p>
      )}
      {variants && (widths || !inModelStrip(item.name, variants)) && (
        <label className="field">
          {active ? "Product variant" : "Model variant"} · {variants.length}{" "}
          entries
          <select
            value={widths ? defaultWidth(widths).name : item.name}
            onChange={(event) => {
              const id = event.target.value;
              const sameSize =
                widths &&
                catalog.widths.get(id)?.find((m) => m.size[0] === item.size[0]);
              go({ ...route, id: sameSize?.name ?? id });
            }}
          >
            {variants.map((id) => {
              const m = catalog.byName.get(id);
              if (m?.kind !== "model") return null;
              return (
                <option key={id} value={id}>
                  {m.line ? label(m.line) : (m.product?.name ?? itemTitle(m))} ·{" "}
                  {id}
                </option>
              );
            })}
          </select>
        </label>
      )}
      <p>
        {note?.currentGaps
          ? "Both grip points now sit on the stock model. The earlier mesh required separate contacts."
          : oldLayout
            ? "Earlier versions shared a part layout. These images show the current models."
            : note?.reviewRevision
              ? "Earlier previews were similar. These images show the updated models."
              : note?.finding || holds[reason]}
      </p>
      {note?.recipeCount && (
        <p>{format(note.recipeCount)} models share this construction method.</p>
      )}
      {!active && note?.gaps && !note.currentGaps && (
        <p>
          Gap to mesh · Left {note.gaps[0]} mm · Right {note.gaps[1]} mm
        </p>
      )}
      {reason === "modular" && item.components.length > 0 && (
        <p>Components · {item.components.map(label).join(" · ")}</p>
      )}
      {preset && preset.name !== item.name && (
        <p>
          Finding recorded on{" "}
          <Link className="link-text" to={{ ...route, id: preset.name }}>
            {itemTitle(preset)}
          </Link>
          .
        </p>
      )}
      {peer && preset && (
        <>
          <p>
            {oldLayout
              ? "The earlier models matched after scaling to the same dimensions."
              : note.iou !== undefined
                ? (note.reviewRevision
                    ? "Original preview silhouette"
                    : reason === "preview"
                      ? "Preview silhouette"
                      : "Scan surface") +
                  " overlap " +
                  format(note.iou * 100) +
                  "%"
                : note.delta === 0
                  ? "The parts have the same layout after resizing both models to the same dimensions."
                  : "Largest difference in part layout after resizing both models to the same dimensions · " +
                    (note.delta! < 0.00005
                      ? "<0.005"
                      : format(note.delta! * 100)) +
                    "%"}
          </p>
          <div className="review-pair">
            {[preset, peer].map((model) => (
              <Link key={model.name} to={{ ...route, id: model.name }}>
                <img src={catalog.base + model.name + ".webp"} alt="" />
                {itemTitle(model)}
              </Link>
            ))}
          </div>
          <Link
            className="link-text"
            to={{ ...route, compare: preset.name + "," + peer.name }}
          >
            Compare dimensions
          </Link>
        </>
      )}
      {(active || reason === "review") && <GeometryCheck item={item} />}
      {!note?.reviewRevision && <p>{guidance[reason]}</p>}
      {reason === "props" && item.pack && (
        <a className="link-text" download href={catalog.base + item.pack}>
          Download this pack of 45 props
        </a>
      )}
      {reason === "construction" && item.pack && (
        <a className="link-text" download href={catalog.base + item.pack}>
          Download this pack of 200 parts
        </a>
      )}
      {!active && (
        <Link className="link-text" to={family}>
          Review {label(item.family)} in Extended Models
        </Link>
      )}
    </section>
  );
}
