import { useState } from "react";
import { LocateFixed, Pin, RotateCcw } from "lucide-react";
import { kitchenLabel as label, type Recipe } from "./kitchen";
import { kitchenItems, locationName, type ItemSlot } from "./kitchenItems";
import { produce } from "./produce";

const mm = (n: number) => +n.toFixed(1);
const title = (key: string) => label(key.replace(/^pbr_/, ""));

export function ItemPanel({
  items,
  recipe,
  inspect,
  busy,
  change,
}: {
  items: ItemSlot[];
  recipe: Recipe;
  inspect: (name: string) => void;
  busy: boolean;
  change: (next: Recipe) => void;
}) {
  const [selected, setSelected] = useState("");
  const [filter, setFilter] = useState("");
  const term = filter.trim().toLowerCase().replaceAll("_", " ");
  const matching = items.filter((s) => {
    if (!term) return true;
    const text = [
      s.name,
      locationName(s),
      ...s.options.flatMap((model) => {
        const m = kitchenItems[model];
        return [
          model,
          m.example?.name,
          m.cookware?.sku,
          m.family,
          ...m.materials,
        ];
      }),
    ]
      .join(" ")
      .toLowerCase()
      .replaceAll("_", " ");
    return term.split(/\s+/).every((word) => text.includes(word));
  });
  const item = matching.find((s) => s.name === selected) ?? matching[0];
  const count = Object.keys(recipe.swaps ?? {}).length;
  const info = item && kitchenItems[item.installed];
  const key = item && recipe.produce?.[item.name];
  const current = key ? produce[key] : info;
  const pan = info?.cookware;

  function replaceItem(key?: string) {
    const swaps = { ...recipe.swaps };
    if (key) swaps[item.name] = key;
    else delete swaps[item.name];
    change({ ...recipe, swaps });
  }
  return (
    <details className="stock-panel">
      <summary>
        Swap an object{count > 0 ? " · " + count + " pinned" : ""}
      </summary>
      <label>
        Find an item or alternative
        <input
          type="search"
          placeholder="e.g. fridge, pear, top drawer"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        />
      </label>
      {item ? (
        <>
          <label>
            Placement
            <select
              value={item.name}
              onChange={(e) => setSelected(e.target.value)}
            >
              {matching.map((s) => (
                <option key={s.name} value={s.name}>
                  {title(s.installed)} · {locationName(s)}
                </option>
              ))}
            </select>
          </label>
          <label>
            Fits this placement
            <select
              value={item.installed}
              disabled={busy}
              onChange={(e) => replaceItem(e.target.value)}
            >
              {item.options.map((k) => (
                <option key={k} value={k}>
                  {title(k)}
                  {k === item.original ? " (household)" : ""}
                </option>
              ))}
            </select>
          </label>
          <p>
            {key ? produce[key].label + " · " : ""}
            {current.size_mm.map(mm).join(" × ")} mm · {current.mass_g} g
            {info.mass_source === "product_spec" ? "" : " (est.)"}
          </p>
          {current.grip_width_mm !== undefined &&
            current.grip_height_mm !== undefined && (
              <p>
                Grasp sites · {mm(current.grip_width_mm)} mm apart,{" "}
                {mm(current.grip_height_mm)} mm high
              </p>
            )}
          {pan && (
            <p>
              {pan.sku} · {info.materials.join(", ")}
              <br />
              {pan.opening_mm} mm opening · {pan.depth_mm} mm deep
              <br />
              {pan.flat_diameter_mm} mm flat surface · ~{pan.interior_ml} ml to
              rim
            </p>
          )}
          <p>
            Slot <code>{item.name}</code>
          </p>
          {info.example && !key && (
            <a
              className="link-text"
              target="_blank"
              rel="noreferrer"
              href={info.example.source}
            >
              Reference · {info.example.name}
            </a>
          )}
          <div className="stock-actions">
            <button
              className="btn"
              disabled={busy}
              onClick={() => inspect(item.name)}
            >
              <LocateFixed size={15} />
              Find item
            </button>
            {Object.hasOwn(recipe.swaps ?? {}, item.name) ? (
              <button
                className="btn"
                disabled={busy}
                onClick={() => replaceItem()}
              >
                <RotateCcw size={15} />
                Restore item
              </button>
            ) : (
              <button
                className="btn"
                disabled={busy}
                onClick={() => replaceItem(item.installed)}
                title="Keep this model when shuffling inventory"
              >
                <Pin size={15} />
                Pin item
              </button>
            )}
          </div>
        </>
      ) : (
        <p>No matching placement in this household.</p>
      )}
      {count > 0 && (
        <button
          className="link-text"
          disabled={busy}
          onClick={() => change({ ...recipe, swaps: undefined })}
        >
          Restore household choices
        </button>
      )}
    </details>
  );
}
