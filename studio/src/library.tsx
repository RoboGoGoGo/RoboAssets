import { TypePicker } from "./TypePicker";
import {
  designerLink,
  environmentCards,
  type KitchenCard,
} from "./kitchenGallery";
import { assetBase } from "./assets";
import { padPath } from "./padPaths";
import { varieties, varietyPreview } from "./produce";
import { VarietyPicker } from "./varietyPicker";
import { searchEquipment } from "./prototypes";
import { searchLabs } from "./labs";
import { ExtendedBar } from "./reviewPanel";
import { groupModels, isExtended } from "./modelGroups";
import { useEffect, useMemo, useRef, useState } from "react";
import { widthRequest } from "../../browser/designs.ts";
import {
  ArrowDownWideNarrow,
  Bookmark,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  LayoutGrid,
  List,
  Search,
  SearchX,
  SlidersHorizontal,
  Ruler,
  X,
} from "lucide-react";
import {
  collections,
  type Collection,
  dimensions,
  reasons,
  format,
  kindLabels,
  itemTitle,
  creatorLabel,
  originLabel,
  searchesImports,
  label,
  hasFit,
  modelFilters,
  modelVariety,
  motionLabels,
  pageSize,
  sorts,
  subtitle,
  reuseLabels,
  type Item,
  type Route,
  type Sort,
} from "./catalog";
import {
  AppliedFilters,
  Categories,
  FilterDialog,
  SourceFilter,
} from "./filters";
import { ExportPack, Link, Save, useStudio } from "./ui";

const titles = {
  models: "Asset library",
  environments: "Environments",
  sets: "Object sets",
  saved: "Saved assets",
  downloads: "Downloads",
};
const hints = {
  models: "Search models, materials, actions or codes",
  environments: "Search rooms, robots or objects",
  sets: "Search sets or objects",
  saved: "Search saved assets",
  downloads: "",
};
export function SearchBox() {
  const { go, route } = useStudio();
  const input = useRef<HTMLInputElement>(null);
  const [narrow, setNarrow] = useState(false);
  useEffect(() => {
    const width = matchMedia("(max-width: 700px)");
    const resize = () => setNarrow(width.matches);
    resize();
    width.addEventListener("change", resize);
    return () => width.removeEventListener("change", resize);
  }, []);
  useEffect(() => {
    const focus = (e: KeyboardEvent) => {
      if (
        document.querySelector("dialog[open]") ||
        e.target instanceof HTMLInputElement ||
        e.target instanceof HTMLSelectElement
      )
        return;
      if (
        (e.key === "/" && !e.ctrlKey && !e.metaKey) ||
        ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k")
      ) {
        e.preventDefault();
        input.current?.focus();
        input.current?.select();
      }
    };
    window.addEventListener("keydown", focus);
    return () => window.removeEventListener("keydown", focus);
  }, []);
  const change = (q: string) => go({ ...route, q, page: undefined }, "replace");
  const hint = route.lab
    ? "Search laboratory models and tasks"
    : route.equipment
      ? "Search equipment and actions"
      : hints[route.section ?? "models"];
  return (
    <div className="search" role="search">
      <Search size={20} />
      <input
        aria-label={hint}
        type="search"
        ref={input}
        autoComplete="off"
        placeholder={narrow ? "Search…" : hint + "…"}
        value={route.q ?? ""}
        onChange={(e) => change(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Escape") {
            e.preventDefault();
            if (route.q) change("");
            else e.currentTarget.blur();
          }
        }}
      />
      {route.q ? (
        <button
          className="icon"
          type="button"
          aria-label="Clear search"
          onClick={() => {
            change("");
            input.current?.focus();
          }}
        >
          <X size={17} />
        </button>
      ) : (
        <kbd>/</kbd>
      )}
    </div>
  );
}
export function Card({
  item,
  eager = false,
  variants,
  to,
}: {
  item: Item;
  eager?: boolean;
  variants?: number;
  to?: Route;
}) {
  const { catalog, route } = useStudio();
  const model = item.kind === "model";
  const sizes = catalog.widths.get(item.name);
  const request =
    !to && route.section !== "saved" && widthRequest(sizes, route.q);
  const exact =
    !to &&
    !request &&
    (route.section === "saved" ||
      route.min ||
      route.max ||
      hasFit(route) ||
      route.sort === "small" ||
      route.sort === "large" ||
      /\d/.test(route.q ?? ""));
  const fit = model && !to && hasFit(route) && item.quality?.fit;
  const product = route.collection === "products" && model && item.product;
  const choice = model && modelVariety(item.name, to ?? route);
  const title = product
    ? product.name
    : model && item.line && !exact
      ? label(item.line)
      : itemTitle(item);
  const robots = item.kind === "environment" ? item.robots : undefined;
  return (
    <article className="card">
      <div className="card-link" data-kind={item.kind}>
        <div className="poster">
          <img
            loading={eager ? "eager" : "lazy"}
            width={model ? 480 : 864}
            height={model ? 360 : 576}
            src={
              choice
                ? varietyPreview(choice)
                : (item.kind === "environment"
                    ? "/room-previews/"
                    : assetBase(catalog, item)) +
                  item.name +
                  ".webp"
            }
            alt=""
          />
        </div>
        <div className="card-title">
          {item.kind === "model" && item.quality?.origin && (
            <small className={"origin-label " + item.quality.origin.kind}>
              {item.sources?.includes("robocasa") ? (
                <>
                  RoboCasa365 ·{" "}
                  {creatorLabel(item.quality.origin, item.sources)}
                  <br />
                  {item.quality.origin.license}
                </>
              ) : (
                <>
                  {item.quality.status !== "active"
                    ? (isExtended(route)
                        ? reasons[item.quality.status]
                        : "Extended · " + reasons[item.quality.status]) + " · "
                    : ""}
                  {originLabel(item.quality.origin)}
                </>
              )}
            </small>
          )}
          <h3>
            <Link
              to={
                choice
                  ? { ...(to ?? route), id: item.name, variant: choice.key }
                  : (to ?? { ...route, id: item.name })
              }
              aria-label={`Open ${title}`}
            >
              {title}
            </Link>
          </h3>
          {robots?.length ? (
            <span className="card-robot">
              {item.kind === "environment" &&
                item.access &&
                `${item.access.width.toFixed(2)} m clear · `}
              {subtitle(item)}
            </span>
          ) : fit ? (
            <span className="card-fit">
              {route.feature === "pad_path" && (
                <span>{padPath(item.name)} mm opening</span>
              )}
              {route.grip && fit.grip != null && (
                <span>{fit.grip} mm grip</span>
              )}
              {route.mass && fit.mass != null && <span>{fit.mass} g</span>}
              {route.side && <span>{fit.side} mm longest side</span>}
            </span>
          ) : (
            <span>
              {sizes && !exact && !product && (
                <span
                  className="width-count"
                  title={`Whole millimetres in Python · ${sizes.length} preset downloads`}
                >
                  {request
                    ? `${request.mm} mm in Python`
                    : `${sizes[0].size[0]}–${sizes[sizes.length - 1].size[0]} mm`}
                </span>
              )}
              {choice
                ? `${varieties(item.name).length} varieties · ${choice.label}`
                : variants
                  ? `${variants} matching variants`
                  : product
                    ? label(item.name)
                    : subtitle(item)}
            </span>
          )}
        </div>
        <span className="card-size">
          {request && "Preview "}
          {choice ? choice.size_mm.join(" × ") + " mm" : dimensions(item)}
        </span>
        <span className={"tag " + (model ? item.motion : item.kind)}>
          <span className={"dot " + (model ? item.motion : item.kind)} />
          {model ? motionLabels[item.motion] : kindLabels[item.kind]}
        </span>
      </div>
      <Save item={item} compact />
    </article>
  );
}
function KitchenPreview({
  plan,
  eager,
}: {
  plan: KitchenCard;
  eager: boolean;
}) {
  const { route } = useStudio();
  return (
    <article className="card">
      <div className="card-link" data-kind="kitchen">
        <div className="poster">
          <img
            loading={eager ? "eager" : "lazy"}
            width={864}
            height={576}
            src={"/kitchen-previews/" + plan.preview + ".webp"}
            alt=""
          />
        </div>
        <div className="card-title">
          <h3>
            <a
              href={designerLink(route, plan.seed)}
              aria-label={`Open ${plan.title} · ${label(plan.size)} in Kitchen designer`}
            >
              {plan.title}
            </a>
          </h3>
          <span>Kitchen designer</span>
        </div>
        <span className="card-size">
          {format(plan.width)} × {format(plan.depth)} mm
        </span>
        <span className="tag">
          <span className="dot environment" />
          {label(plan.size)}
        </span>
      </div>
    </article>
  );
}

function Tools({ selected }: { selected: Item[] }) {
  const { route, go } = useStudio();
  return (
    <div className="tools">
      {(!route.section ||
        route.section === "models" ||
        (route.section === "saved" && selected.length > 0)) && (
        <Link
          className="compare-link"
          aria-label="Compare sizes"
          title="Compare sizes"
          to={{
            ...route,
            compare: selected.length
              ? selected.map((m) => m.name).join(",")
              : "new",
          }}
        >
          <Ruler size={17} />
          <span>Compare</span>
        </Link>
      )}
      <label className="sort">
        <ArrowDownWideNarrow size={17} />
        <span>{sorts[route.sort ?? "featured"]}</span>
        <ChevronDown size={14} />
        <select
          aria-label="Sort by"
          value={route.sort ?? "featured"}
          onChange={(event) =>
            go(
              { ...route, page: undefined, sort: event.target.value as Sort },
              "replace",
            )
          }
        >
          {Object.entries(sorts)
            .filter(
              ([id]) =>
                id !== "latest" || !route.section || route.section === "models",
            )
            .map(([id, title]) => (
              <option key={id} value={id}>
                {title}
              </option>
            ))}
        </select>
      </label>
      <div className="view-switch">
        <button
          type="button"
          className="icon"
          aria-label="Grid view"
          title="Grid view"
          aria-pressed={!route.view}
          onClick={() => go({ ...route, view: undefined }, "replace")}
        >
          <LayoutGrid size={17} />
        </button>
        <button
          type="button"
          className="icon"
          aria-label="List view"
          title="List view"
          aria-pressed={route.view === "list"}
          onClick={() => go({ ...route, view: "list" }, "replace")}
        >
          <List size={18} />
        </button>
      </div>
    </div>
  );
}
function Pagination({ page, pages }: { page: number; pages: number }) {
  const { route } = useStudio();
  if (pages <= 1) return null;
  const to = (page: number) => ({ ...route, page });
  const first = Math.max(1, Math.min(page - 1, pages - 2));
  const numbers = Array.from(
    new Set([1, first, first + 1, first + 2, pages]),
  ).filter((n) => n <= pages);
  return (
    <nav aria-label="Pages" className="pagination">
      {page > 1 ? (
        <Link to={to(page - 1)} aria-label="Previous page">
          <ChevronLeft size={18} />
        </Link>
      ) : (
        <span>
          <ChevronLeft size={18} />
        </span>
      )}
      {numbers.map((n, i) => (
        <span key={n}>
          {n > numbers[i - 1] + 1 && <em>…</em>}
          <Link
            aria-label={`Page ${n}`}
            aria-current={page === n ? "page" : undefined}
            to={to(n)}
          >
            {n}
          </Link>
        </span>
      ))}
      {page < pages ? (
        <Link to={to(page + 1)} aria-label="Next page">
          <ChevronRight size={18} />
        </Link>
      ) : (
        <span>
          <ChevronRight size={18} />
        </span>
      )}
    </nav>
  );
}

function Empty() {
  const { saved, route } = useStudio();
  const favorites = route.section === "saved" && !saved.size;
  return (
    <section className="empty">
      {favorites ? <Bookmark /> : <SearchX />}
      <h2>{favorites ? "Save your first asset" : "No matches"}</h2>
      <p>
        {favorites
          ? "Use the bookmark on any model, set or environment to keep it here on this device."
          : "Try a shorter search or clear the current filters."}
      </p>
      <Link
        className="btn"
        to={
          favorites
            ? {}
            : {
                section: route.section,
                view: route.view,
                reuse: isExtended(route) ? "extended" : undefined,
              }
        }
      >
        {favorites ? "Browse models" : "Clear search and filters"}
      </Link>
      {!favorites && route.q && (
        <div className="cross-links">
          {(!route.section || route.section === "models") && !route.reuse && (
            <Link
              className="link-text"
              to={{ ...route, reuse: "extended", page: undefined }}
            >
              Search Extended Models
            </Link>
          )}
          {(["models", "sets", "environments"] as const)
            .filter((s) => s !== (route.section ?? "models"))
            .map((section) => (
              <Link
                className="link-text"
                key={section}
                to={{ section, q: route.q }}
              >
                Search {section}
              </Link>
            ))}
        </div>
      )}
    </section>
  );
}

export function Library() {
  const { catalog, route, saved } = useStudio();
  const [filtering, setFiltering] = useState(false);
  const section = route.section ?? "models";
  const models = section === "models";
  const extended = isExtended(route);
  const { result, counts, total, armCount, typeItems } = useMemo(
    () => catalog.search(route, saved),
    [catalog, route, saved],
  );
  const activeOnly =
    !route.reuse && !route.source && !searchesImports(route.q ?? "");
  const grouped = useMemo(
    () =>
      extended || (models && !route.reuse)
        ? groupModels(result, catalog.widths)
        : undefined,
    [extended, models, route.reuse, result, catalog.widths],
  );
  const cards =
    section === "environments"
      ? environmentCards(result, route)
      : (grouped?.cards ?? result);
  const planCount =
    section === "environments" ? cards.length - result.length : 0;
  const pages = Math.ceil(cards.length / pageSize);
  const page = Math.max(1, Math.min(route.page ?? 1, pages));
  const shown = cards.slice((page - 1) * pageSize, page * pageSize);
  const filters = modelFilters.filter(
    (key) => route[key] && (!extended || key !== "reuse"),
  ).length;
  const noun =
    route.collection === "products"
      ? "products"
      : section === "saved"
        ? "assets"
        : models
          ? "designs"
          : section;
  return (
    <div
      className={"library " + (section === "saved" ? "library-saved" : section)}
    >
      <div className="library-head">
        <h1>{extended ? reuseLabels.extended : titles[section]}</h1>
        <SearchBox />
        {models && (
          <TypePicker
            items={typeItems}
            grouped={!!grouped}
            count={cards.length}
          />
        )}
        {section === "environments" && (
          <a className="btn" href={designerLink(route)}>
            Kitchen designer
          </a>
        )}
        {models && (
          <button
            type="button"
            className="btn filter-btn"
            onClick={() => setFiltering(true)}
          >
            <SlidersHorizontal size={17} />
            Filters{filters > 0 && <b>{filters}</b>}
          </button>
        )}
        {section === "saved" && saved.size > 0 && (
          <ExportPack
            name="roboassets-saved"
            items={Array.from(catalog.byName.values()).filter((i) =>
              saved.has(i.name),
            )}
          >
            Download all ({saved.size})
          </ExportPack>
        )}
      </div>
      {models && (
        <div className="library-facets">
          <CollectionTabs />
          <SourceFilter />
        </div>
      )}
      {extended && <ExtendedBar result={result} />}
      <div className="browse">
        {models && (
          <Categories counts={counts} total={total} armCount={armCount} />
        )}
        <div className="results">
          <h2 className="sr-only">Results</h2>
          <div className="result-head">
            <p role="status">
              {grouped && cards.length !== result.length ? (
                <>
                  <strong>{format(cards.length)}</strong>{" "}
                  {cards.length === 1 ? "group" : "groups"} ·{" "}
                  {format(result.length)}{" "}
                  {extended ? "extended" : activeOnly ? "active" : ""} entries
                </>
              ) : (
                <>
                  <strong>{format(cards.length)}</strong>{" "}
                  {models && activeOnly && "active "}
                  {extended && "extended "}
                  {cards.length === 1 ? noun.slice(0, -1) : noun}
                </>
              )}
              {planCount > 0 && !route.q && (
                <>
                  {" "}
                  ·{" "}
                  <Link
                    className="link-text"
                    to={{ section, q: "kitchen plans", view: route.view }}
                  >
                    {planCount} kitchen plans
                  </Link>
                  {" · "}
                  <a className="link-text" href="/homes/">
                    18 residential plans
                  </a>
                </>
              )}
              {models &&
                !route.reuse &&
                !route.collection &&
                !filters &&
                !route.q &&
                !route.category && (
                  <span className="families">
                    {" "}
                    in {catalog.filters.family.length} families
                  </span>
                )}
              {section === "saved" && (
                <span className="families"> on this device</span>
              )}
            </p>
            <Tools
              selected={
                section === "saved"
                  ? result.filter((r) => r.kind === "model").slice(0, 4)
                  : []
              }
            />
          </div>
          {models && <AppliedFilters />}
          {models &&
            route.object &&
            !hasFit(route) &&
            page === 1 &&
            shown.some(
              (item) => item.kind === "model" && item.name === route.object,
            ) && <VarietyPicker food={route.object} />}
          {cards.length ? (
            <div
              className={route.view === "list" ? "cards rows" : "cards grid"}
            >
              {shown.map((item, index) =>
                item.kind === "kitchen" ? (
                  <KitchenPreview
                    key={item.seed}
                    plan={item}
                    eager={index < 8}
                  />
                ) : (
                  <Card
                    key={item.name}
                    item={item}
                    eager={index < 8}
                    variants={grouped?.counts.get(item.name)}
                  />
                ),
              )}
            </div>
          ) : (
            <Empty />
          )}
          <Pagination page={page} pages={pages} />
        </div>
      </div>
      {filtering && <FilterDialog close={() => setFiltering(false)} />}
    </div>
  );
}

export function CollectionTabs() {
  const { route } = useStudio();
  return (
    <nav className="collection-tabs" aria-label="Model collections">
      {(
        [undefined, ...Object.keys(collections)] as (Collection | undefined)[]
      ).map((key) => (
        <Link
          key={key ?? "all"}
          to={
            route.lab || route.equipment
              ? { reuse: route.reuse, q: route.q, collection: key }
              : { ...route, collection: key, page: undefined }
          }
          aria-current={
            !route.lab && !route.equipment && route.collection === key
              ? "page"
              : undefined
          }
        >
          {key ? collections[key] : "All designs"}
        </Link>
      ))}

      {(!route.reuse || isExtended(route) || route.reuse === "all") && (
        <Link
          to={{
            reuse: isExtended(route) ? "extended" : route.reuse,
            equipment: "all",
            q: route.q,
          }}
          aria-current={route.equipment ? "page" : undefined}
        >
          {isExtended(route) ? "Equipment previews" : "Equipment"} (
          {
            searchEquipment(
              route.q,
              isExtended(route) ? "extended" : (route.reuse ?? "active"),
            ).length
          }
          )
        </Link>
      )}
      {!route.reuse && (
        <Link
          to={{ lab: "all", q: route.q }}
          aria-current={route.lab ? "page" : undefined}
        >
          Laboratory models ({searchLabs(route.q).length})
        </Link>
      )}
    </nav>
  );
}
