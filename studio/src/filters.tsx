import { groupModels, isExtended } from "./modelGroups";
import { useMemo, useState } from "react";
import {
  Armchair,
  Blocks,
  Bot,
  Boxes,
  CarFront,
  Cog,
  Dumbbell,
  Hammer,
  Hand,
  House,
  Layers3,
  Microscope,
  MonitorSpeaker,
  PackageOpen,
  ShoppingBasket,
  Spline,
  Utensils,
  Warehouse,
  X,
} from "lucide-react";
import {
  categories,
  features,
  format,
  label,
  hasFit,
  modelFilters,
  motionLabels,
  originLabels,
  sourceLabels,
  reuseLabels,
  type Category,
  type Filters,
  type Route,
  type Filter,
} from "./catalog";
import { Dialog, Link, useStudio } from "./ui";
import { typeChoices } from "./typeChoices";

const icons = {
  robots: Bot,
  hands: Hand,
  vehicles: CarFront,
  furniture: Armchair,
  electronics: MonitorSpeaker,
  kitchen: Utensils,
  groceries: ShoppingBasket,
  tools: Hammer,
  machinery: Cog,
  hardware: Blocks,
  storage: Warehouse,
  architecture: House,
  household: PackageOpen,
  leisure: Dumbbell,
  care: Microscope,
};
const categoryKeys = Object.keys(categories) as Category[];
const names: Record<Filter, string> = {
  origin: "Model origin",
  source: "Model source",
  reuse: "Catalog status",
  object: "Object type",
  family: "Family",
  motion: "Motion",
  mechanism: "Mechanism",
  material: "Material",
  action: "Interaction",
  environment: "Setting",
  min: "Min. width (mm)",
  max: "Max. width (mm)",
  side: "Max. side length (mm)",
  grip: "Max. grip span (mm)",
  mass: "Max. mass (g)",
  feature: "Feature",
};
function optionName(filter: Filter, id: string) {
  if (filter === "reuse" && Object.hasOwn(reuseLabels, id))
    return reuseLabels[id as keyof typeof reuseLabels];
  if (filter === "source" && Object.hasOwn(sourceLabels, id))
    return sourceLabels[id as keyof typeof sourceLabels];
  if (filter === "origin" && Object.hasOwn(originLabels, id))
    return originLabels[id as keyof typeof originLabels];
  if (filter === "feature" && Object.hasOwn(features, id))
    return features[id as keyof typeof features];
  if (filter === "motion" && Object.hasOwn(motionLabels, id))
    return motionLabels[id as keyof typeof motionLabels];
  if (filter === "min" || filter === "max")
    return (filter === "min" ? "≥ " : "≤ ") + id + " mm";
  if (filter === "side") return "Longest side ≤ " + id + " mm";
  if (filter === "grip") return "Grip span ≤ " + id + " mm";
  if (filter === "mass") return "Mass ≤ " + id + " g";
  return label(id);
}
export function Categories({
  counts,
  armCount,
  total,
}: {
  counts: Partial<Record<Category, number>>;
  armCount: number;
  total: number;
}) {
  const { route, go } = useStudio();
  const arms =
    route.family === "robot_arms" &&
    (!route.category || route.category === "robots");
  const active = arms ? "robot_arms" : route.category;
  const select = (category?: string): Route => ({
    ...route,
    object:
      category &&
      !(category === "robot_arms" ? armCount : counts[category as Category])
        ? undefined
        : route.object,
    category: category === "robot_arms" ? "robots" : category,
    family:
      category === "robot_arms"
        ? "robot_arms"
        : arms
          ? undefined
          : route.family,
    page: undefined,
  });
  return (
    <>
      <aside className="sidebar" aria-label="Browse models">
        <h2>Categories</h2>
        <nav aria-label="Categories">
          <Link to={select()} aria-current={!active ? "true" : undefined}>
            <Boxes size={18} />
            All models<span>{format(total)}</span>
          </Link>
          <Link
            to={select("robot_arms")}
            aria-current={arms ? "true" : undefined}
          >
            <Spline size={18} />
            Robot arms<span>{format(armCount)}</span>
          </Link>
          {categoryKeys.map((key) => {
            const Icon = icons[key];
            return (
              <Link
                to={select(key)}
                key={key}
                aria-current={active === key ? "true" : undefined}
              >
                <Icon size={18} />
                {categories[key]}
                <span>{format(counts[key] ?? 0)}</span>
              </Link>
            );
          })}
        </nav>
        <div className="motion-side">
          <h2>Motion</h2>
          {Object.entries(motionLabels).map(([key, title]) => (
            <button
              type="button"
              key={key}
              aria-pressed={route.motion === key}
              onClick={() =>
                go(
                  {
                    ...route,
                    page: undefined,
                    motion: route.motion === key ? undefined : key,
                  },
                  "replace",
                )
              }
            >
              <span className={`dot ${key}`} />
              {title}
            </button>
          ))}
        </div>
      </aside>
      <label className="mobile-category btn">
        <Layers3 size={16} />
        <span>
          {arms
            ? "Robot arms"
            : (categories[route.category as Category] ?? "All models")}
        </span>
        <select
          aria-label="Category"
          value={active ?? ""}
          onChange={(event) => go(select(event.target.value))}
        >
          <option value="">All models ({format(total)})</option>
          <option value="robot_arms">Robot arms ({format(armCount)})</option>
          {categoryKeys.map((key) => (
            <option value={key} key={key}>
              {categories[key]} ({counts[key] ?? 0})
            </option>
          ))}
        </select>
      </label>
    </>
  );
}

export function clearFilters(route: Route): Route {
  return {
    section: route.section,
    reuse: isExtended(route) ? route.reuse : undefined,
    collection: route.collection,
    view: route.view,
    sort: route.sort,
    q: route.q,
    category: route.category,
  };
}

export function AppliedFilters() {
  const { route, go } = useStudio();
  const active = modelFilters.filter(
    (key) => route[key] && !(key === "reuse" && isExtended(route)),
  );
  if (!active.length) return null;
  return (
    <div className="applied">
      {active.map((key) => (
        <button
          type="button"
          key={key}
          onClick={() =>
            go({ ...route, page: undefined, [key]: undefined }, "replace")
          }
          aria-label={"Remove " + names[key]}
        >
          {optionName(key, route[key]!)}
          <X size={13} />
        </button>
      ))}
      <button
        type="button"
        className="link-text"
        onClick={() => go(clearFilters(route), "replace")}
      >
        Clear filters
      </button>
    </div>
  );
}

export function SourceFilter() {
  const { catalog, go, route } = useStudio();
  return (
    <label className="source-filter">
      Source
      <select
        aria-label="Model source"
        value={route.source ?? ""}
        onChange={(event) =>
          go(
            {
              ...route,
              source: event.target.value || undefined,
              page: undefined,
            },
            "replace",
          )
        }
      >
        <option value="">All sources</option>
        {catalog.sources.map((id) => (
          <option key={id} value={id}>
            {sourceLabels[id]}
          </option>
        ))}
      </select>
    </label>
  );
}

export function FilterDialog({ close }: { close: () => void }) {
  const { catalog, go, route, saved } = useStudio();
  const [values, setValues] = useState<Filters>(() =>
    Object.fromEntries(modelFilters.map((k) => [k, route[k]])),
  );
  const next = { ...clearFilters(route), ...values };
  const matches = catalog.search({ ...next, sort: "featured" }, saved);
  const available = next.object
    ? catalog.search({ ...next, object: undefined, sort: "featured" }, saved)
    : matches;
  const options = {
    ...useMemo(
      () =>
        catalog.filterOptions(
          values.reuse || (values.source ? "all" : undefined),
        ),
      [catalog, values.reuse, values.source],
    ),
    object: typeChoices(available.typeItems).map((t) => t.key),
    origin: Object.keys(originLabels),
    source: catalog.sources as string[],
    reuse: Object.keys(reuseLabels),
    motion: Object.keys(motionLabels),
    feature: Object.keys(features),
    mechanism: ["slide", "hinge"],
  };
  const count =
    isExtended(next) || !next.reuse
      ? groupModels(matches.result, catalog.widths).cards.length
      : matches.result.length;
  const invalid = !!(
    values.min &&
    values.max &&
    Number(values.max) < Number(values.min)
  );
  return (
    <Dialog label="Filter models" close={close}>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (!invalid) {
            go(next, "replace");
            close();
          }
        }}
      >
        <div className="fields model-fields">
          {modelFilters.map((key) => {
            const props = {
              value: values[key] ?? "",
              onChange: (
                e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
              ) => setValues({ ...values, [key]: e.target.value }),
            };
            return (
              <label className="field" key={key}>
                {names[key]}
                {key === "min" ||
                key === "max" ||
                key === "side" ||
                key === "grip" ||
                key === "mass" ? (
                  <input
                    type="number"
                    min="0"
                    step="any"
                    placeholder="Any"
                    {...props}
                  />
                ) : (
                  <select {...props}>
                    <option value="">
                      {key === "reuse"
                        ? values.source
                          ? "All statuses"
                          : "Active library"
                        : "All"}
                    </option>
                    {values[key] && !options[key].includes(values[key]!) && (
                      <option value={values[key]}>
                        {optionName(key, values[key]!)}
                      </option>
                    )}
                    {options[key].map((id) => (
                      <option value={id} key={id}>
                        {optionName(key, id)}
                      </option>
                    ))}
                  </select>
                )}
              </label>
            );
          })}
        </div>
        {hasFit(values) && (
          <p>
            {values.feature === "pad_path"
              ? "On the stock mesh, 12 mm square pads can descend from above and close at the marked contacts within 1 mm. Cards show the widest checked opening up to 85 mm."
              : "Stock models only. Grip span measures the distance between marked contacts. Check finger clearance before lifting."}
          </p>
        )}
        {invalid && (
          <p role="alert">Minimum width cannot exceed maximum width.</p>
        )}
        <div className="dialog-actions">
          <button
            type="button"
            className="link-text"
            onClick={() =>
              setValues(isExtended(route) ? { reuse: route.reuse } : {})
            }
          >
            Reset filters
          </button>
          <button type="submit" className="btn primary" disabled={invalid}>
            Show {format(count)} {count === 1 ? "design" : "designs"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}
