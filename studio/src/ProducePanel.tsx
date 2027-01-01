import { useState } from "react";
import { ArrowUpRight, LocateFixed, Shuffle } from "lucide-react";
import { changeFruit, pins, produce, type ProduceSlot } from "./produce";
import { kitchenLabel } from "./kitchen";
import { compareLink } from "./produceLinks";
import { modelLink } from "./modelLinks";
import type { ItemSlot } from "./kitchenItems";

export function ProducePanel({
  slots,
  items,
  initialSlot,
  query,
  select,
  inspect,
  ready,
}: {
  slots: ProduceSlot[];
  items: ItemSlot[];
  initialSlot: string | null;
  query: string;
  inspect: (slot: string) => void;
  ready: boolean;
  select: (pins: Record<string, string>) => void;
}) {
  const [slot, setSlot] = useState(initialSlot ?? "tomato");
  const current = slots.find((item) => item.name === slot) ?? slots[0];
  const { choice, name, options } = current;
  const alternatives = items.find((row) => row.name === name)?.options;
  return (
    <section className="produce-panel" aria-label="Fresh produce">
      <header>
        <h2>Fresh produce</h2>
        <button
          className="btn"
          type="button"
          onClick={() => select(changeFruit(slots))}
        >
          <Shuffle size={15} /> Shuffle produce
        </button>
      </header>
      <div className="kitchen-fields">
        <label>
          Kitchen object
          <select value={name} onChange={(e) => setSlot(e.target.value)}>
            {slots.map((item) => (
              <option key={item.name} value={item.name}>
                {kitchenLabel(item.choice.food)} · {item.choice.label} ·{" "}
                {item.name}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="produce-choice">
        <img
          src={`/produce/${choice.key}.webp`}
          alt={choice.label}
          width={108}
          height={90}
        />
        <div>
          <label>
            Fits this space
            <select
              value={choice.key}
              onChange={(e) =>
                select({ ...pins(slots), [name]: e.target.value })
              }
            >
              {options.map((key) => (
                <option key={key} value={key}>
                  {produce[key].label}
                </option>
              ))}
            </select>
          </label>
          <span>
            {choice.size_mm.join(" × ")} mm · {choice.mass_g} g (est.) ·{" "}
            {choice.grip_width_mm} mm grip
          </span>
        </div>
      </div>
      <button
        type="button"
        className="btn"
        disabled={!ready}
        onClick={() => inspect(name)}
      >
        <LocateFixed size={15} /> Find in kitchen
      </button>
      <a
        className="link-text"
        href={modelLink(current.source, choice)}
        target="_blank"
        rel="noopener noreferrer"
      >
        View in Models <ArrowUpRight size={15} />
      </a>
      <a
        className="link-text"
        href={compareLink(query, current, alternatives)}
        target="_blank"
        rel="noopener noreferrer"
      >
        Compare sizes in 3D <ArrowUpRight size={15} />
      </a>
    </section>
  );
}
