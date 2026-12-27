import { useState } from "react";
import { Download } from "lucide-react";
import { CollectionTabs, SearchBox } from "./library";
import type { Asset } from "./assets";
import { dimensions, label } from "./catalog";
import { searchEquipment } from "./prototypes";
import { Link, useStudio } from "./ui";

export function Equipment() {
  const { route } = useStudio();
  const [working, setWorking] = useState(false);
  const items = searchEquipment(route.q, route.reuse ?? "active");
  return (
    <div className="library laboratory">
      <div className="library-head">
        <h1>{route.reuse === "extended" ? "Extended Models" : "Models"}</h1>
        <SearchBox />
      </div>
      <CollectionTabs />
      <div className="lab-bar">
        <h2>Kitchen equipment</h2>
        <span role="status">
          {items.length} {items.length === 1 ? "design" : "designs"}
        </span>
        {(
          [
            ["Active", undefined],
            ["In review", "extended"],
            ["All designs", "all"],
          ] as const
        ).map(([title, reuse]) => (
          <Link
            key={title}
            className={route.reuse === reuse ? "btn primary" : "btn"}
            aria-current={route.reuse === reuse ? "page" : undefined}
            to={{ equipment: "all", reuse, q: route.q }}
          >
            {title} ({searchEquipment(route.q, reuse ?? "active").length})
          </Link>
        ))}
        <button
          type="button"
          className="btn"
          aria-pressed={working}
          onClick={() => setWorking(!working)}
        >
          Working poses
        </button>
        <a className="btn primary" href="/prototypes/kitchen.zip" download>
          <Download size={16} />
          Download all · ZIP
        </a>
      </div>
      <p className="lab-note">
        Open a design to try its controls, inspect contact shapes or download a
        model. The fixtures have fixed bases and estimated dimensions. Studio
        counts this collection separately from the release catalog.
      </p>
      {!items.length && (
        <div className="empty">
          <p>No equipment matches your search.</p>
          <Link className="btn" to={{ ...route, q: undefined }}>
            Clear search
          </Link>
        </div>
      )}
      <div className="cards grid">
        {items.map((item, i) => (
          <Link
            className="lab-card"
            key={item.name}
            to={{ ...route, id: item.name }}
          >
            <img
              width="640"
              height="460"
              loading={i < 6 ? "eager" : "lazy"}
              alt=""
              src={
                "/prototypes/" +
                item.name +
                (working ? "-travel" : "") +
                ".webp"
              }
            />
            <div>
              <span>
                {item.equipment!.active ? "Active" : "In review"} ·{" "}
                {dimensions(item)}
              </span>
              <h3>{item.title}</h3>
              <p>{item.interactions.join(" · ")}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

type Pose = Record<string, number>;
export function EquipmentControls({
  asset,
  fractions,
  setPose,
}: {
  asset: Asset;
  fractions: Pose;
  setPose: (pose: Pose) => void;
}) {
  return (
    <div className="robot-poses" role="group" aria-label="Equipment controls">
      {asset.joints.map((joint, i) => {
        const fraction = fractions[joint.name] ?? 0;
        const [forward, reverse] = asset.model!.sites![i].actions;
        const increment =
          joint.pivot && joint.travel >= Math.PI * 2
            ? Math.PI / 2 / joint.travel
            : 1;
        const step =
          fraction >= 1 - 1e-8 ? 0 : Math.min(1, fraction + increment);
        return (
          <button
            type="button"
            className="btn"
            key={joint.name}
            onClick={() => setPose({ ...fractions, [joint.name]: step })}
          >
            {asset.joints.length > 1 && label(joint.name) + " · "}
            {label(step ? forward : reverse)}
          </button>
        );
      })}
      <button type="button" className="btn" onClick={() => setPose({})}>
        Reset equipment
      </button>
    </div>
  );
}
