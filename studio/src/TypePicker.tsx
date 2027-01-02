import { useMemo, useState } from "react";
import { Check, ChevronDown, Search } from "lucide-react";
import { assetBase } from "./assets";
import { format, label, type Item } from "./catalog";
import { matchTypes, typeChoices } from "./typeChoices";
import { Dialog, useStudio } from "./ui";

export function TypePicker({
  items,
  grouped,
  count,
}: {
  items: Item[];
  grouped: boolean;
  count: number;
}) {
  const { catalog, go, route, saved } = useStudio();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(60);
  const choices = useMemo(
    () =>
      typeChoices(
        route.object
          ? catalog.search({ ...route, object: undefined }, saved).typeItems
          : items,
        grouped ? catalog.widths : undefined,
      ),
    [catalog, route, saved, items, grouped],
  );
  const filtered = useMemo(() => matchTypes(choices, query), [choices, query]);
  const close = () => {
    setOpen(false);
    setQuery("");
    setLimit(60);
  };
  function choose(object?: string) {
    go({ ...route, object, page: undefined }, "replace");
    close();
  }
  if (!choices.length && !route.object) return null;
  return (
    <>
      <button
        type="button"
        className="btn type-picker"
        aria-haspopup="dialog"
        aria-expanded={open}
        title="Browse object types"
        onClick={() => setOpen(true)}
      >
        <span>{route.object ? label(route.object) : "Object types"}</span>
        <small title={route.object ? "Matching designs" : "Available types"}>
          {format(route.object ? count : choices.length)}
        </small>
        <ChevronDown size={15} />
      </button>
      {open && (
        <Dialog label="Object types" close={close}>
          <div className="type-picker-panel">
            <label className="type-search">
              <Search size={17} />
              <input
                type="search"
                aria-label="Find an object type"
                placeholder="Find an object type"
                autoFocus
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setLimit(60);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && filtered[0]) {
                    e.preventDefault();
                    choose(filtered[0].key);
                  }
                }}
              />
              <small role="status">
                {format(filtered.length)} of {format(choices.length)}
              </small>
            </label>
            {route.object && (
              <button
                type="button"
                className="link-text"
                onClick={() => choose()}
              >
                Clear {label(route.object).toLowerCase()} filter
              </button>
            )}
            <div className="type-options" key={query}>
              {filtered.slice(0, limit).map(({ key, name, count, example }) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => choose(key)}
                  aria-pressed={route.object === key}
                >
                  <img
                    src={assetBase(catalog, example) + example.name + ".webp"}
                    alt=""
                    width={53}
                    height={40}
                    loading="lazy"
                  />
                  <span>{name}</span>
                  {route.object === key && <Check size={15} />}
                  <small>{format(count)}</small>
                </button>
              ))}
              {!filtered.length && (
                <p>
                  No matching type in this selection. Try a shorter name or
                  clear a filter.
                </p>
              )}
              {filtered.length > limit && (
                <button
                  className="more-types"
                  type="button"
                  onClick={() => setLimit(limit + 60)}
                >
                  Show more types
                </button>
              )}
            </div>
          </div>
        </Dialog>
      )}
    </>
  );
}
