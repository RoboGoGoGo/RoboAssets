import { useState } from "react";
import { ArrowUpRight, LocateFixed, Pin, RotateCcw } from "lucide-react";
import { modelLink } from "./modelLinks";
import { capacity } from "./modelInfo";
import { PackageSummary } from "./PackageSummary";
import { kitchenLabel as label } from "./kitchen";
import { replaceStock, restock, type KitchenEdit } from "./kitchenVariants";
import {
  kitchenItems,
  locationName,
  sampleScans,
  sameTypeOptions,
  stockTitle as title,
  type ItemSlot,
} from "./kitchenItems";
import { produce } from "./produce";

const mm = (n: number) => +n.toFixed(1);
export function ItemPanel({
  items,
  initialSlot,
  recipe,
  inspect,
  busy,
  change,
}: {
  items: ItemSlot[];
  initialSlot: string | null;
  recipe: KitchenEdit;
  inspect: (name: string) => void;
  busy: boolean;
  change: (next: KitchenEdit) => void;
}) {
  const [selected, setSelected] = useState(initialSlot ?? "");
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
          m.scan?.name,
          m.cookware?.sku,
          m.family,
          m.object_type,
          m.brand,
          m.shape,
          m.label,
          ...m.interactions,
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
  const kept = new Set(recipe.editor?.kept);
  const count = Object.keys(recipe.swaps ?? {}).filter((name) =>
    kept.has(name),
  ).length;
  const info = item && kitchenItems[item.installed];
  const key = item && recipe.produce?.[item.name];
  const current = key ? produce[key] : info;
  const pan = info?.cookware;
  const variants = item ? sameTypeOptions(item) : [];
  const other = item?.options.filter((id) => !variants.includes(id)) ?? [];

  function option(k: string) {
    return (
      <option key={k} value={k}>
        {title(k)}
        {k === item.original ? " (household)" : ""}
      </option>
    );
  }

  const scans = sampleScans(items, {
    ...restock(recipe),
    produce: recipe.produce,
  });
  const scanSlots = Object.keys(scans);

  function replaceItem(key?: string) {
    change(replaceStock(recipe, { [item.name]: key }));
  }
  return (
    <details
      className="stock-panel"
      open={
        !!initialSlot &&
        !recipe.produce?.[initialSlot] &&
        items.some((s) => s.name === initialSlot)
      }
    >
      <summary>
        Swap an object{count > 0 ? " · " + count + " pinned" : ""}
      </summary>
      {!!scanSlots.length && (
        <button
          type="button"
          className="btn"
          disabled={busy}
          title="Add photographed products to available placements and keep your pins"
          onClick={() => {
            setFilter("");
            setSelected(scanSlots[0]);
            change(replaceStock(recipe, scans));
          }}
        >
          Add {scanSlots.length} {scanSlots.length === 1 ? "scan" : "scans"}
        </button>
      )}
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
              {variants.length > 0 && (
                <optgroup label={label(info.object_type!) + " variants"}>
                  {variants.map(option)}
                </optgroup>
              )}
              {variants.length > 0 && other.length > 0 ? (
                <optgroup label="Replace with another object">
                  {other.map(option)}
                </optgroup>
              ) : (
                other.map(option)
              )}
            </select>
          </label>
          {variants.length > 1 && (
            <button
              type="button"
              className="btn"
              disabled={busy}
              onClick={() =>
                replaceItem(
                  variants[
                    (variants.indexOf(item.installed) + 1) % variants.length
                  ],
                )
              }
            >
              Next {label(info.object_type!).toLowerCase()} variant
            </button>
          )}
          <p>
            {key ? produce[key].label + " · " : ""}
            {current.size_mm.map(mm).join(" × ")} mm · {current.mass_g} g
            {info.mass_source === "product_spec" ? "" : " (est.)"}
          </p>
          {info.mechanism?.open_gap_mm && (
            <p>
              Opens {Math.round(info.mechanism.open_gap_mm)} mm
              {info.units_per_pack
                ? ` · Pack of ${info.units_per_pack}, one shown`
                : ""}
            </p>
          )}
          {info.interior_ml && <p>{capacity(info)}</p>}
          {info.die && (
            <p>
              {info.die.hole_count}
              {info.die.square_mm
                ? ` square openings · ${info.die.square_mm} mm · ${info.die.cleaner_teeth} cleaning teeth`
                : ` openings · ${info.die.bore_mm} mm bore`}
              {info.mechanism?.basket_travel_mm
                ? ` · Basket slides ${info.mechanism.basket_travel_mm} mm`
                : ""}
            </p>
          )}
          {info.basket && (
            <p>
              {info.basket.diameter_mm} mm rim · {info.basket.wire_mm} mm wire
            </p>
          )}
          {info.wires && (
            <p>
              {info.wires.loops} loops · {info.wires.diameter_mm} mm wire
            </p>
          )}
          {info.blade && "diameter_mm" in info.blade && (
            <p>
              {info.blade.diameter_mm} mm wheel · {info.blade.thickness_mm} mm
              thick
            </p>
          )}
          {info.blade && "width_mm" in info.blade && (
            <p>
              {info.blade.width_mm} mm blade ·{" "}
              {info.blade.drop_mm === undefined
                ? info.blade.slot_mm.join(" × ") + " mm slot"
                : info.blade.drop_mm + " mm below the sole"}
            </p>
          )}
          <PackageSummary info={info} />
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
          {info.scan && (
            <p>
              <a href={info.scan.source} target="_blank" rel="noreferrer">
                3D scan · © 2020 {info.scan.credit}
              </a>
              {" · "}
              <a href={info.scan.license_url} target="_blank" rel="noreferrer">
                {info.scan.license}
              </a>
              <br />
              Rigid box contact · {info.scan.pack}
            </p>
          )}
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
            <a
              className="btn"
              href={modelLink(item.installed, key ? produce[key] : undefined)}
              target="_blank"
              rel="noopener noreferrer"
            >
              View in Models <ArrowUpRight size={15} />
            </a>
            {kept.has(item.name) && recipe.swaps?.[item.name] ? (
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
      {!!recipe.swaps && (
        <button
          className="link-text"
          disabled={busy}
          onClick={() =>
            change({
              ...recipe,
              swaps: undefined,
              produce: undefined,
              editor: undefined,
            })
          }
        >
          Restore household choices
        </button>
      )}
    </details>
  );
}
