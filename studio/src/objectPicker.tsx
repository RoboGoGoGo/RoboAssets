import { ArrowUpRight, ChevronLeft, ChevronRight } from "lucide-react";
import { useLayoutEffect, useRef, useState } from "react";
import { assetBase } from "./assets";
import {
  dimensions,
  hasFit,
  itemTitle,
  label,
  type Model,
  type Route,
} from "./catalog";
import { catalogOnly, modelType } from "./objectTypes";
import { typeModels } from "./typeChoices";
import { modelInfo } from "./modelInfo";
import { varieties } from "./produce";
import { Link, useStudio } from "./ui";

export function ObjectPicker({ model }: { model: Model }) {
  const { catalog, route } = useStudio();
  const type = modelType(model);
  if (!type) return null;
  const group: Route = hasFit(route)
    ? {
        ...route,
        object: type,
        q: undefined,
        id: undefined,
        variant: undefined,
        page: undefined,
      }
    : { object: type, reuse: "all" };
  const models = typeModels(catalog, type, model, group);
  if (models.length < 2) return null;
  const links = (
    <>
      <Link className="link-text" to={group}>
        {label(type)} · {models.length} models <ArrowUpRight size={14} />
      </Link>
      <Link
        className="link-text"
        to={{
          ...group,
          id: model.name,
          compare:
            models.length > 4
              ? model.name
              : models.map((m) => m.name).join(","),
        }}
      >
        Compare models
      </Link>
    </>
  );
  // A named cultivar and a whole specimen have different IDs and downloads.
  // Keep the catalog group link separate from the whole-food selector.
  if (varieties(type).length)
    return <div className="object-links">{links}</div>;
  return (
    <section
      className="variety-picker object-picker"
      aria-label={label(type) + " models"}
    >
      <div className="section-head">{links}</div>
      <ModelStrip current={model.name} models={models} />
    </section>
  );
}

function ModelStrip({ current, models }: { current: string; models: Model[] }) {
  const { catalog, route } = useStudio();
  const list = useRef<HTMLDivElement>(null);
  const [edges, setEdges] = useState({ first: true, last: false });
  function measure() {
    const node = list.current;
    if (!node) return;
    const first = node.scrollLeft < 2;
    const last = node.scrollLeft + node.clientWidth >= node.scrollWidth - 2;
    setEdges((old) =>
      old.first === first && old.last === last ? old : { first, last },
    );
  }
  useLayoutEffect(() => {
    const node = list.current!;
    function reveal() {
      const selected = node.querySelector<HTMLElement>("[aria-current]");
      if (
        selected &&
        (selected.offsetLeft < node.scrollLeft ||
          selected.offsetLeft + selected.offsetWidth >
            node.scrollLeft + node.clientWidth)
      ) {
        node.scrollTo({
          left:
            selected.offsetLeft - (node.clientWidth - selected.offsetWidth) / 2,
          behavior: "instant",
        });
      }
      measure();
    }
    reveal();
    const observer = new ResizeObserver(reveal);
    observer.observe(node);
    return () => observer.disconnect();
  }, [current]);

  function move(direction: number) {
    const node = list.current!;
    node.scrollBy({ left: direction * node.clientWidth });
  }
  return (
    <>
      {!(edges.first && edges.last) && (
        <div className="strip-controls">
          <button
            type="button"
            className="icon"
            aria-label="Previous models"
            onClick={() => move(-1)}
            disabled={edges.first}
          >
            <ChevronLeft size={17} />
          </button>
          <button
            type="button"
            className="icon"
            aria-label="Next models"
            onClick={() => move(1)}
            disabled={edges.last}
          >
            <ChevronRight size={17} />
          </button>
        </div>
      )}
      <div className="variety-grid model-strip" ref={list} onScroll={measure}>
        {models.map((item) => {
          const name = itemTitle(item);
          const info = modelInfo[item.name];
          const extended = item.quality?.status !== "active";
          const description =
            name +
            (extended ? " · Extended" : "") +
            " · " +
            dimensions(item) +
            (info?.units_per_pack
              ? ` · One of ${info.units_per_pack} per pack`
              : "");
          return (
            <Link
              key={item.name}
              to={{
                ...(route.from ? {} : route),
                id: item.name,
                variant: undefined,
                robot: undefined,
                instance: undefined,
              }}
              aria-current={item.name === current ? "page" : undefined}
              title={description}
            >
              <img
                src={assetBase(catalog, item) + item.name + ".webp"}
                width={120}
                height={90}
                loading="lazy"
                alt=""
              />
              <span>{name}</span>
              {info?.state === "packaged" && <small>{info.shape}</small>}
              {info?.wires && (
                <small>
                  {info.wires.loops} loops · {info.grip_width_mm} mm grip
                </small>
              )}
              {info?.blade && (
                <small>
                  {"diameter_mm" in info.blade
                    ? info.blade.diameter_mm + " mm wheel"
                    : info.blade.width_mm + " mm blade"}{" "}
                  · {info.grip_width_mm} mm grip
                </small>
              )}
              {info?.object_type === "ice_cream_scoop" && (
                <small>
                  {info.mechanism ? "Press to release" : "One piece"} ·{" "}
                  {info.grip_width_mm} mm grip
                </small>
              )}
              {info?.mechanism?.open_gap_mm && (
                <small>
                  Opens {Math.round(info.mechanism.open_gap_mm)} mm ·{" "}
                  {info.grip_width_mm} mm grip
                </small>
              )}
              {info?.object_type === "soup_ladle" && (
                <small>
                  {info.interior_ml} ml · {info.grip_width_mm} mm grip
                </small>
              )}
              {(item.local || catalogOnly(item.name)) && (
                <small className="model-status">Catalog only</small>
              )}
              {extended && <small className="model-status">Extended</small>}
              <small>{item.size.map(Math.round).join(" × ")} mm</small>
            </Link>
          );
        })}
      </div>
    </>
  );
}
