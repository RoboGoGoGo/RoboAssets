import { useState } from "react";
import type { Face, Tool } from "./strike";

export function StrikePanel({ model }: { model: Tool }) {
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);
  const [result, setResult] = useState<{
    face: Face;
    frames: { travel: number; speed: number }[];
  }>();
  const [ms, setMs] = useState(0);
  async function run(face: Face) {
    setBusy(true);
    setFailed(false);
    setResult(undefined);
    try {
      const { strike } = await import("./strike");
      const frames = await strike(model, face);
      setResult({ face, frames });
      setMs(frames.length - 1);
    } catch {
      setFailed(true);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="inspector-section impact-test">
      <h2>Impact test</h2>
      <p>
        Strike a 60 g block across a 10 mm gap at 0.8 m/s. Uses the stock tool,
        rigid faces and zero gravity. No moving shot or deformation.
      </p>
      <div className="impact-controls">
        {(["front", "back"] as const).map((face) => (
          <button
            key={face}
            className="btn"
            disabled={busy}
            aria-pressed={result?.face === face}
            onClick={() => run(face)}
          >
            Strike {face}
          </button>
        ))}
        <button
          className="btn"
          disabled={busy || (!result && !failed)}
          onClick={() => {
            setResult(undefined);
            setFailed(false);
            setMs(0);
          }}
        >
          Reset
        </button>
      </div>
      {failed && <p role="alert">Impact test unavailable. Try again.</p>}
      {result && (
        <>
          <svg
            viewBox="0 0 260 74"
            role="img"
            aria-label="Block travel over time in the strike direction"
          >
            <path
              d="M4 4 V70 H256"
              stroke="currentColor"
              fill="none"
              opacity=".35"
            />
            <polyline
              points={result.frames
                .map((f, i) => [4 + i * 4.2, 70 - f.travel * 1.2].join(","))
                .join(" ")}
              stroke="currentColor"
              strokeWidth="2"
              fill="none"
            />
            <circle
              cx={4 + ms * 4.2}
              cy={70 - result.frames[ms].travel * 1.2}
              r="4"
              fill="currentColor"
            />
          </svg>
          <label className="field">
            Time after launch · {ms} ms
            <input
              type="range"
              min={0}
              max={result.frames.length - 1}
              value={ms}
              onChange={(e) => setMs(Number(e.target.value))}
            />
          </label>
          <output>
            Block travel {result.frames[ms].travel.toFixed(1)} mm ·{" "}
            {result.frames[ms].speed.toFixed(2)} m/s
          </output>
        </>
      )}
      <p>
        <a className="link-text" href="/reviews/striking-studies.zip" download>
          Download all 50 presets
        </a>
        {" · "}
        <a
          className="link-text"
          href="/reviews/striking-widths.jpg"
          target="_blank"
          rel="noreferrer"
        >
          Compare sizes
        </a>
      </p>
    </section>
  );
}
