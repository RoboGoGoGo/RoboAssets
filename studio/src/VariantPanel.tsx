import { useMemo } from "react";
import { createPortal } from "react-dom";
import {
  ArrowUpRight,
  ChevronRight,
  LocateFixed,
  Pin,
  Shuffle,
  X,
} from "lucide-react";
import { kitchenLabel } from "./kitchen";
import { padPath } from "./padPaths";
import { kitchenItems, locationName, stockTitle } from "./kitchenItems";
import {
  availableActions,
  eligibleSlots,
  fittingKeys,
  keepItem,
  limitFields,
  maxVariantSeed,
  scopes,
  type VariantSettings,
  replaceStock,
  sampleVariants,
  validLimits,
  validSeed,
  type KitchenEdit,
  type Limits,
  type Scope,
  type VariantSlot,
} from "./kitchenVariants";
import { produce, varietyPreview } from "./produce";
import { compareLink } from "./produceLinks";
import { modelLink } from "./modelLinks";

function optionName(slot: VariantSlot, id: string) {
  return slot.fruit ? produce[id].label : stockTitle(id);
}

function placements(rows: VariantSlot[]) {
  const groups = new Map<string, VariantSlot[]>();
  for (const slot of rows) {
    const where = slot.item ? locationName(slot.item) : slot.fruit?.location;
    const key =
      kitchenLabel(slot.type) + " · " + (where ?? kitchenLabel(slot.name));
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key)!.push(slot);
  }
  return Array.from(groups)
    .sort(([a], [b]) => a.localeCompare(b))
    .flatMap(([label, group]) =>
      group.map(({ name, fruit }, i) => ({
        name,
        fruit: !!fruit,
        label: group.length === 1 ? label : label + " " + (i + 1),
      })),
    );
}

function compare(slot: VariantSlot) {
  const ids = [
    slot.current,
    ...slot.options.filter((id) => id !== slot.current),
  ];
  return (
    "/?" +
    new URLSearchParams({
      object: slot.type,
      compare: ids.slice(0, 4).join(","),
    })
  );
}

const mm = (n: number) => +n.toFixed(2);
export function VariantPanel({
  rows,
  quickHost,
  dismiss,
  settings,
  update,
  catalog,
  query,
  recipe,
  change,
  inspect,
  ready,
}: {
  rows: VariantSlot[];
  quickHost: HTMLDivElement | null;
  dismiss: () => void;
  settings: VariantSettings;
  update: (next: VariantSettings) => void;
  catalog?: string;
  query: string;
  recipe: KitchenEdit;
  inspect: (slot: string) => void;
  ready: boolean;
  change: (next: KitchenEdit) => void;
}) {
  const { slot, scope, values } = settings;
  const setValues = (values: Record<string, string>) =>
    update({ ...settings, values });
  const count = Object.values(values).filter(Boolean).length;
  function limit(key: string) {
    return values[key] ? Number(values[key]) : undefined;
  }
  const limits: Limits = {
    clearPadPath: values.padPath === "1",
    interaction: values.interaction || undefined,
    minGrip: limit("minGrip"),
    maxGrip: limit("maxGrip"),
    maxMass: limit("maxMass"),
    size: [limit("maxX"), limit("maxY"), limit("maxZ")],
  };
  const labels = useMemo(() => placements(rows), [rows]);
  const actions = useMemo(() => availableActions(rows), [rows]);
  const current = rows.find((s) => s.name === slot) ?? rows[0];
  if (!current) return null;
  const { name, fruit, item, current: id } = current;
  const kept = recipe.editor?.kept ?? [];
  const locked = kept.includes(name);
  const seed = recipe.editor?.seed ?? recipe.seed;
  const valid = validLimits(limits);
  const choices = valid ? fittingKeys(current, limits) : [];
  const eligible = eligibleSlots(rows, kept, scope, name, limits);
  function requireAction(interaction: string) {
    const next = { ...limits, interaction: interaction || undefined };
    // Keep manual inspection independent of the shuffle pins. Move to a
    // suitable placement only when the user asks for a different action.
    const matching = eligibleSlots(rows, [], scope, name, next);
    const target =
      matching.find((s) => s.name === name) ??
      matching.find((s) => !kept.includes(s.name)) ??
      matching[0];
    update({
      ...settings,
      slot: interaction && target ? target.name : name,
      values: { ...values, interaction },
    });
  }
  const canChange = eligible.some((s) =>
    s.options.some((k) => k !== s.current),
  );
  const info = fruit?.choice ?? kitchenItems[id];
  const opening = limits.clearPadPath && padPath(id, !!fruit);
  const preview = fruit
    ? varietyPreview(fruit.choice)
    : catalog && "/catalog/" + catalog + "/" + id + ".webp";
  const manual = (key: string) => {
    const field = fruit ? "produce" : "swaps";
    change({ ...recipe, [field]: { ...recipe[field], [name]: key } });
  };

  const selector = (
    <select
      value={id}
      disabled={!ready || !choices.length}
      onChange={(e) => manual(e.target.value)}
    >
      {!choices.includes(id) && (
        <option value={id} disabled>
          {optionName(current, id)} (outside limits)
        </option>
      )}
      {choices.map((key) => (
        <option key={key} value={key}>
          {optionName(current, key)}
        </option>
      ))}
    </select>
  );
  const nextChoice = choices[(choices.indexOf(id) + 1) % choices.length];
  function shuffle() {
    let next = sampleVariants(recipe, eligible, (seed + 1) >>> 0);
    // The starting household or a manual selection may already match the next seed.
    if (
      eligible.every(
        (s) => (s.fruit ? next.produce : next.swaps)?.[s.name] === s.current,
      )
    )
      next = sampleVariants(recipe, eligible, (seed + 2) >>> 0);
    change(next);
  }

  return (
    <section className="produce-panel" aria-label="Model variants">
      {quickHost &&
        name === slot &&
        createPortal(
          <div
            className="scene-variant"
            role="group"
            aria-label="Selected kitchen object"
          >
            {preview && <img src={preview} alt="" width={64} height={54} />}
            <label>
              {labels.find((s) => s.name === name)?.label} · {choices.length}{" "}
              {choices.length === 1 ? "choice" : "choices"}
              {selector}
            </label>
            <button
              type="button"
              className="btn"
              disabled={!ready || !nextChoice || nextChoice === id}
              onClick={() => manual(nextChoice)}
              title="Next variant"
              aria-label="Next variant"
            >
              <ChevronRight size={18} />
            </button>
            <button
              type="button"
              className="btn"
              disabled={!ready}
              onClick={() => inspect(name)}
              title="Frame selected object"
              aria-label="Frame selected object"
            >
              <LocateFixed size={18} />
            </button>
            <button
              type="button"
              className="btn"
              onClick={dismiss}
              title="Dismiss selection"
              aria-label="Dismiss selection"
            >
              <X size={18} />
            </button>
          </div>,
          quickHost,
        )}
      <header>
        <h2>Model variants</h2>
        <button
          className="btn"
          type="button"
          disabled={!ready || !canChange}
          onClick={shuffle}
        >
          <Shuffle size={15} /> Shuffle variants
        </button>
      </header>
      <div className="kitchen-fields">
        <label>
          Kitchen object
          <select
            value={name}
            onChange={(e) => update({ ...settings, slot: e.target.value })}
          >
            {["Fresh produce", "Other objects"].map((label, index) => (
              <optgroup key={label} label={label}>
                {labels
                  .filter((s) => s.fruit === (index === 0))
                  .map((s) => (
                    <option key={s.name} value={s.name} title={s.name}>
                      {s.label}
                    </option>
                  ))}
              </optgroup>
            ))}
          </select>
        </label>
      </div>
      <div className="produce-choice">
        {preview && (
          <img
            src={preview}
            alt={optionName(current, id)}
            width={108}
            height={90}
          />
        )}
        <div>
          <label>
            Fits this space · {choices.length}
            {selector}
          </label>
          <span>
            {info.size_mm.map(mm).join(" × ")} mm · {info.mass_g} g
            {fruit || kitchenItems[id].mass_source !== "product_spec"
              ? " (est.)"
              : ""}{" "}
            ·{" "}
            {info.grip_width_mm === undefined
              ? "No grip pair"
              : mm(info.grip_width_mm) + " mm grip"}
          </span>
          {typeof opening === "number" && <span>{opening} mm opening</span>}
          {info.interactions.length > 0 && (
            <span>{info.interactions.map(kitchenLabel).join(" · ")}</span>
          )}
          {!choices.length && <span>No match at this placement.</span>}
        </div>
      </div>
      <div className="stock-actions">
        <button
          type="button"
          className="btn"
          disabled={!ready}
          onClick={() => inspect(name)}
        >
          <LocateFixed size={15} /> Find in kitchen
        </button>
        <button
          type="button"
          className="btn"
          aria-pressed={locked}
          disabled={!ready}
          onClick={() =>
            change(
              !locked && item
                ? replaceStock(recipe, { [name]: item.installed })
                : keepItem(recipe, name, !locked),
            )
          }
        >
          <Pin size={15} /> {locked ? "Pinned" : "Pin variant"}
        </button>
      </div>
      <a
        className="link-text"
        href={modelLink(fruit?.source ?? id, fruit?.choice)}
        target="_blank"
        rel="noopener noreferrer"
      >
        View in Models <ArrowUpRight size={15} />
      </a>
      <a
        className="link-text"
        href={
          fruit ? compareLink(query, fruit, item?.options) : compare(current)
        }
        target="_blank"
        rel="noopener noreferrer"
      >
        {fruit ? "Compare sizes in 3D" : "Compare sizes"}{" "}
        <ArrowUpRight size={15} />
      </a>
      <details className="variant-settings">
        <summary>
          Shuffle options{scope === "all" ? "" : " · " + scopes[scope]}
          {count > 0 && " · " + count + (count === 1 ? " limit" : " limits")}
        </summary>
        <p>
          Placement ID <code>{name}</code>
        </p>
        <label>
          Vary
          <select
            value={scope}
            onChange={(e) =>
              update({ ...settings, scope: e.target.value as Scope })
            }
          >
            {Object.entries(scopes).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <p>
          Each object keeps its type and location. Leave a limit blank to skip
          it. Grip limits require two contact points.
        </p>
        <label>
          Required action
          <select
            value={values.interaction ?? ""}
            onChange={(event) => requireAction(event.target.value)}
          >
            <option value="">Any action</option>
            {values.interaction && !actions.includes(values.interaction) && (
              <option disabled value={values.interaction}>
                {values.interaction} (unavailable)
              </option>
            )}
            {actions.map((action) => (
              <option key={action} value={action}>
                {kitchenLabel(action)}
              </option>
            ))}
          </select>
        </label>
        <label>
          Pad approach
          <select
            value={values.padPath ?? ""}
            onChange={(e) => setValues({ ...values, padPath: e.target.value })}
          >
            <option value="">Any</option>
            <option value="1">Clear from above (85 mm)</option>
          </select>
        </label>
        {limits.clearPadPath && (
          <p>
            Checks 12 mm pads on each object alone. Nearby objects, shelves and
            the robot arm can still block a lift.
          </p>
        )}
        <div className="variant-limits">
          {limitFields.map(([key, label]) => (
            <label key={key}>
              {label}
              <input
                type="number"
                min="0"
                step="any"
                placeholder="Any"
                value={values[key] ?? ""}
                onChange={(e) =>
                  setValues({ ...values, [key]: e.target.value })
                }
              />
            </label>
          ))}
        </div>
        {count > 0 && (
          <button
            type="button"
            className="link-text"
            onClick={() => setValues({})}
          >
            Clear limits
          </button>
        )}
        <form
          key={seed}
          onSubmit={(event) => {
            event.preventDefault();
            const requested = Number(
              new FormData(event.currentTarget).get("variants"),
            );
            if (eligible.length && validSeed(requested))
              change(sampleVariants(recipe, eligible, requested));
          }}
        >
          <label>
            Variant seed
            <input
              name="variants"
              type="number"
              min={0}
              max={maxVariantSeed}
              required
              defaultValue={seed}
            />
          </label>
          <button className="btn" disabled={!ready || !eligible.length}>
            Apply seed
          </button>
        </form>
      </details>
      <p className="variant-status" role="status">
        {!valid
          ? "Use positive or zero limits with the minimum grip at or below the maximum."
          : locked &&
              (scope === "selected" ||
                (!canChange && choices.some((k) => k !== id)))
            ? "Unpin this object to shuffle it, or choose a variant directly."
            : !canChange
              ? "No other variants match. Check the pins and shuffle options."
              : eligible.length +
                (eligible.length === 1 ? " placement" : " placements") +
                " · " +
                kept.length +
                " pinned · Seed " +
                seed}
      </p>
    </section>
  );
}
