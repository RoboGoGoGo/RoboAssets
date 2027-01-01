import {
  Blend,
  Droplets,
  LoaderCircle,
  Pause,
  Play,
  RotateCcw,
  Scan,
  X,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { waterDemo } from "./water";
import type { WaterController } from "./waterView";

type Props = { name: string; title: string; mesh: Uint8Array };

const labels: Record<string, string> = {
  source: "Source",
  ladle: "Ladle",
  glass: "Glass",
  receiver: "Bowl",
  bowl: "Bowl",
  outside: "Outside",
};

export function WaterButton(props: Props) {
  const demo = waterDemo(props.name);
  const [open, setOpen] = useState(false);
  if (!demo) return null;
  return (
    <>
      <button
        className="btn water-button"
        onClick={() => setOpen(true)}
        aria-haspopup="dialog"
      >
        {demo.action === "Mix" ? <Blend size={16} /> : <Droplets size={16} />}
        {demo.action} {demo.action === "Mix" ? "batter" : "water"}
      </button>
      {open && <Replay {...props} close={() => setOpen(false)} />}
    </>
  );
}

function Replay({ name, title, mesh, close }: Props & { close: () => void }) {
  const operation = waterDemo(name)?.action;
  const fluid = operation === "Mix" ? "batter" : "water";
  const tool =
    operation === "Serve" ? "ladle" : operation === "Pour" ? "glass" : "whisk";
  const dialog = useRef<HTMLDialogElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const [control, setControl] = useState<WaterController>();
  const [error, setError] = useState("");
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    const panel = dialog.current!,
      target = canvas.current!;
    panel.showModal();
    const controller = new AbortController();
    const { signal } = controller;
    function fail() {
      if (signal.aborted) return;
      controller.abort();
      setControl(undefined);
      setError("Replay unavailable. Reload this model and try again.");
    }
    target.addEventListener("webglcontextlost", fail, { signal });
    import("./waterView")
      .then(async ({ createWaterView }) => {
        if (signal.aborted) return;
        const engine = await createWaterView(
          target,
          name,
          mesh,
          signal,
          (i, active) => {
            setFrame(i);
            setPlaying(active);
          },
        );
        if (signal.aborted) return;
        setControl(engine);
        if (!matchMedia("(prefers-reduced-motion: reduce)").matches)
          engine.play();
      })
      .catch(fail);
    return () => {
      controller.abort();
      panel.close();
    };
  }, [name, mesh]);
  const capture = control?.data;
  const done = capture && frame === capture.frames - 1;
  const action = playing ? "Pause" : done ? "Replay" : "Play";
  return (
    <dialog
      className="water-replay"
      ref={dialog}
      aria-labelledby="water-title"
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onKeyDown={(e) => e.stopPropagation()}
    >
      <div className="water-heading">
        <div>
          <strong id="water-title">{title}</strong>
          <span>
            {fluid === "batter" ? "Batter approximation" : "Water simulation"} ·
            Guided {capture?.held ?? tool} · Half speed
          </span>
        </div>
        <button
          type="button"
          className="icon"
          aria-label={`Close ${fluid} replay`}
          onClick={close}
        >
          <X size={19} />
        </button>
      </div>
      <div className="water-view">
        <canvas ref={canvas} aria-label={`3D ${fluid} replay for ${title}`} />
        {control ? (
          <button
            className="btn"
            onClick={control.fit}
            title="Reset the camera"
          >
            <Scan size={16} />
            Fit view
          </button>
        ) : (
          <span role="status">
            {error || (
              <>
                <LoaderCircle className="spin" size={17} />
                Loading {fluid} simulation…
              </>
            )}
          </span>
        )}
      </div>
      {control && capture && (
        <>
          <div className="water-controls">
            <button
              className="icon"
              onClick={playing ? control.pause : control.play}
              aria-label={
                done && !playing
                  ? "Replay from start"
                  : `${action} ${fluid} replay`
              }
              title={action}
            >
              {playing ? <Pause size={18} /> : <Play size={18} />}
            </button>
            <button
              className="icon"
              onClick={() => control.seek(0)}
              title="Return to start"
              aria-label={`Reset ${fluid} replay`}
            >
              <RotateCcw size={17} />
            </button>
            <input
              aria-label="Replay time"
              type="range"
              min={0}
              max={capture.frames - 1}
              value={frame}
              aria-valuetext={(frame * capture.step).toFixed(2) + " seconds"}
              onChange={(e) => control.seek(Number(e.target.value))}
            />
            <span>
              {(frame * capture.step).toFixed(2)} /{" "}
              {((capture.frames - 1) * capture.step).toFixed(2)} s
            </span>
          </div>
          <dl className="water-volumes">
            {capture.bodies
              .concat("outside")
              .filter((key) => capture.columns.includes(key))
              .map((key) => {
                const microlitres =
                  capture.volume[frame][capture.columns.indexOf(key)];
                return (
                  <div key={key}>
                    <dt>{labels[key]}</dt>
                    <dd>
                      {microlitres / 1000} <small>mL</small>
                    </dd>
                  </div>
                );
              })}
            {capture.changedSides && (
              <div>
                <dt>Changed sides</dt>
                <dd>{capture.changedSides[frame].toFixed(1)}%</dd>
              </div>
            )}
          </dl>
          <p className="water-note">
            {capture.fluid === "batter"
              ? "Cream and brown mark the starting halves. Changed sides counts particles now across the center. This model uses constant viscosity. Drag to orbit or zoom."
              : capture.changedSides
                ? "Blue and turquoise mark where the water started. Changed sides counts particles now in the opposite half of the bowl. Drag to orbit or zoom."
                : "Drag to orbit and zoom to inspect. Outside includes droplets in the air. Volumes use the recorded particles. The blue surface is smoothed for visibility."}
          </p>
        </>
      )}
    </dialog>
  );
}
