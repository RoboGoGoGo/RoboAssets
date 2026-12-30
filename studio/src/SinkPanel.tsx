import { names, vessels, underTap, type Water } from "../../browser/water";

export function SinkPanel({
  water: w,
  spout,
  run,
}: {
  water: Water;
  spout: number;
  run: (action: string) => void;
}) {
  const target = underTap(w, spout);
  const button = (action: string, disabled = false) => (
    <button
      type="button"
      className="btn"
      disabled={disabled}
      onClick={() => run(action)}
    >
      {action}
    </button>
  );
  const occupied = names.some((name) => w[name].volume > 0);
  return (
    <>
      <div className="robot-poses">
        {w.placed
          ? button("Remove vessels", occupied || !!w.pour)
          : button("Set out vessels")}
        {button(w.drain ? "Close drain" : "Open drain")}
        {button("Empty basin", !w.basin.volume)}
      </div>
      {w.placed && (
        <>
          <span>Under spout · {target ?? "basin"}</span>
          <div className="sink-volumes">
            {names.map((k) => {
              const pool = w[k];
              return (
                <div key={k}>
                  <span>{k}</span>
                  <meter
                    aria-label={k + " fill"}
                    value={pool.volume}
                    max={vessels[k].capacity}
                  />
                  <span>
                    {Math.round(pool.volume * 1000)} mL
                    {pool.volume > 0 &&
                      " · " + Math.round(pool.temperature) + " °C"}
                  </span>
                </div>
              );
            })}
          </div>
          <div className="robot-poses">
            {w.pour ? (
              button("Stop pour")
            ) : w.potCentered ? (
              button("Move cup to center")
            ) : (
              <>
                {button("Move pot to center")}
                {button("Pour into bowl", !w.cup.volume)}
                {button("Pour into pot", !w.cup.volume)}
              </>
            )}
            {button("Empty vessels", !occupied || !!w.pour)}
          </div>
        </>
      )}
      <span>
        Drain {w.drain ? "open" : "closed"} · {Math.round(w.drained * 1000)} mL
        drained
        {w.spilled > 0 && " · " + Math.round(w.spilled * 1000) + " mL spilled"}
      </span>
    </>
  );
}
