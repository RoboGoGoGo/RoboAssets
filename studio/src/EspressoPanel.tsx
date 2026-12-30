import { cupUnderJets, type Coffee } from "../../browser/devices";

export function EspressoPanel({
  coffee,
  travel,
  run,
  moveTank,
}: {
  coffee: Coffee;
  travel: number;
  run: (key: string) => void;
  moveTank: (value: number) => void;
}) {
  const out = travel >= 0.999;
  const present = cupUnderJets(coffee);
  const action = (label: string, disabled = false) => (
    <button
      type="button"
      className="btn"
      disabled={disabled}
      onClick={() => run(label)}
    >
      {label}
    </button>
  );
  return (
    <div className="espresso-supplies">
      <div>
        <span>
          Tank {out ? "out" : travel > 0.01 ? "partly out" : "seated"} ·{" "}
          {Math.round(coffee.reservoir)} mL / 1000 mL
        </span>
        <div className="robot-poses">
          <button
            type="button"
            className="btn"
            onClick={() => moveTank(travel >= 0.5 ? 0 : 1)}
          >
            {travel >= 0.5 ? "Seat tank" : "Remove tank"}
          </button>
          {action("Refill tank", !out || coffee.reservoir === 1000)}
          {action("Empty tank", !out || !coffee.reservoir)}
        </div>
      </div>
      <div>
        <span>
          {present
            ? "Cup under both spouts"
            : coffee.cupX === null
              ? "Cup removed"
              : "Cup off center"}
        </span>
        <div className="robot-poses">
          {present ? action("Move cup aside") : action("Place cup")}
          {coffee.cupX !== null && action("Remove cup")}
        </div>
      </div>
    </div>
  );
}
