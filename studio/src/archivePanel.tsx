import { useMemo } from "react";
import { defaultWidth } from "../../browser/designs";
import checks from "../data/geometry-checks.json";
import records from "../data/archive-evidence.json";
import { archiveCounts, archiveVariants, guidance, reasons } from "./archive";
import {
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
  gaps?: number[];
  recipeCount?: number;
  finding?: string;
};
const notes: Record<string, Note> = records;

export function ArchiveBar({ result }: { result: Item[] }) {
  const { catalog, route, saved } = useStudio();
  const counts = useMemo(
    () =>
      archiveCounts(
        route.reuse === "archive"
          ? result
          : catalog.search(
              { ...route, reuse: "archive", sort: "featured" },
              saved,
            ).result,
      ),
    [catalog, route, result, saved],
  );
  const current = route.reuse as keyof typeof reasons | "archive";
  return (
    <section className="archive-bar" aria-label="Archive review">
      <nav aria-label="Archive reason">
        {(
          ["archive", ...Object.keys(reasons)] as (
            keyof typeof reasons | "archive"
          )[]
        ).map((k) => {
          if (k !== "archive" && !counts[k] && current !== k) return null;
          return (
            <Link
              key={k}
              aria-current={current === k ? "page" : undefined}
              to={{ ...route, reuse: k, page: undefined }}
            >
              {k === "archive" ? "All archived" : reasons[k]}{" "}
              <b>{format(counts[k] ?? 0)}</b>
            </Link>
          );
        })}
      </nav>
      <p>
        {route.feature === "electronics_review"
          ? "These devices have simulated controls and promising previews. Open each design to check the remaining issue before activation."
          : current === "archive"
            ? "Choose a reason to see what needs work. Open a design for details and bookmark it to build a review list in Saved."
            : current === "review"
              ? "Entries that share a construction appear together. Open a card to select a variant and check its individual findings."
              : guidance[current]}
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
    <p className="archive-notice" aria-label="Electronics visual review">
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
const surfaces: Record<string, SurfaceCheck> = checks;

function GeometryCheck({ item }: { item: Model }) {
  const check = surfaces[item.name];
  if (!check) return null;
  const gaps = check.gaps;
  return (
    <>
      {check.missing && <p>No paired grasp sites identified on this preset.</p>}
      {gaps && (
        <p>
          Distance to the archived mesh · Left {gaps[0]} mm · Right {gaps[1]}{" "}
          mm.
          {Math.max(...gaps) > 1 && " Check grasp placement before use."}
        </p>
      )}
      {check.collapsed && (
        <p>
          Collapsed triangles excluded from the measurement · {check.collapsed}
        </p>
      )}
      {item.family === "mallets" && (
        <>
          <p>
            <strong>Proposed repair</strong> · The separate review pack adds two
            grip points and two striking faces. The viewer still shows the
            archived tool.
          </p>
          <p>
            <a
              className="link-text"
              href="/reviews/striking-tools.jpg"
              target="_blank"
              rel="noopener noreferrer"
            >
              Before and after
            </a>
            {" · "}
            <a
              className="link-text"
              href="/reviews/striking-widths.jpg"
              target="_blank"
              rel="noopener noreferrer"
            >
              Stock sizes
            </a>
            {" · "}
            <a
              className="link-text"
              href="/reviews/striking-studies.zip"
              download
            >
              Download striking tool variants
            </a>
          </p>
        </>
      )}
    </>
  );
}

export function ArchiveNote({
  item,
  reason,
}: {
  item: Model;
  reason: keyof typeof holds;
}) {
  const { catalog, route, go } = useStudio();
  const widths = catalog.widths.get(item.name);
  const variants = archiveVariants(item, catalog.widths);
  const note = notes[widths ? defaultWidth(widths).name : item.name];
  const peer = note?.peer && catalog.byName.get(note.peer);
  const preset = note?.preset && catalog.byName.get(note.preset);
  const family = { reuse: reason, family: item.family };
  return (
    <section className="archive-note" aria-label="Archive review">
      <h2>Archived · {reasons[reason]}</h2>
      {variants && (
        <label className="field">
          Archived variant · {variants.length} entries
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
      <p>{note?.finding || holds[reason]}</p>
      {note?.recipeCount && (
        <p>{format(note.recipeCount)} models share this construction method.</p>
      )}
      {note?.gaps && (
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
            {note.iou !== undefined
              ? (reason === "preview" ? "Preview silhouette" : "Scan surface") +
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
          <div className="archive-pair">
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
      {reason === "review" && <GeometryCheck item={item} />}
      <p>{guidance[reason]}</p>
      <Link className="link-text" to={family}>
        Review {label(item.family)} in Archive
      </Link>
    </section>
  );
}
