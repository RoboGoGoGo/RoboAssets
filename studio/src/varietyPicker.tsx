import { ArrowUpRight } from "lucide-react";
import { label, modelVariety } from "./catalog";
import {
  specimenModel,
  varieties,
  varietyPreview,
  type Specimen,
} from "./produce";
import { Link, useStudio } from "./ui";

export function VarietyPicker({
  food,
  selected,
}: {
  food: string;
  selected?: Specimen;
}) {
  const { route } = useStudio();
  const options = varieties(food);
  if (!options.length) return null;
  const current = selected ?? modelVariety(food, {}) ?? options[0];
  return (
    <section className="variety-picker" aria-label={label(food) + " varieties"}>
      <div className="section-head">
        <h2>
          {options.length} {selected ? "" : label(food).toLowerCase() + " "}
          varieties
        </h2>
        <a
          className="link-text"
          href={"/kitchens/produce/?specimen=" + current.key}
        >
          Compare sizes <ArrowUpRight size={14} />
        </a>
      </div>
      <div className="variety-grid">
        {options.map((s) => (
          <Link
            key={s.key}
            to={{ ...route, id: specimenModel(s), variant: s.key }}
            mode={selected ? "replace" : "push"}
            aria-current={s === selected ? "true" : undefined}
            aria-label={
              s.label + " · " + s.grip_width_mm + " mm · " + s.mass_g + " g"
            }
            title={
              s.label +
              " · " +
              s.size_mm.join(" × ") +
              " mm · " +
              s.mass_g +
              " g"
            }
            onClick={(event) => {
              if (
                selected &&
                !event.metaKey &&
                !event.ctrlKey &&
                window.matchMedia("(max-width: 820px)").matches
              )
                window.scrollTo(0, 0);
            }}
          >
            <img
              src={varietyPreview(s)}
              width={120}
              height={84}
              loading={selected ? "eager" : "lazy"}
              alt=""
            />
            <span>{s.label}</span>
            <small>{s.grip_width_mm} mm</small>
          </Link>
        ))}
      </div>
    </section>
  );
}
