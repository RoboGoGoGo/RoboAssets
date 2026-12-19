import { useEffect, useRef } from "react";
import {
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  ArrowUp,
  OctagonPause,
  RotateCcw,
  X,
} from "lucide-react";
import type { Viewer } from "./viewer";

const buttons = [
  ["left", "Steer left", ArrowLeft, "A"],
  ["right", "Steer right", ArrowRight, "D"],
  ["brake", "Brake", OctagonPause, " "],
  ["reverse", "Reverse", ArrowDown, "S"],
  ["forward", "Forward", ArrowUp, "W"],
] as const;

export function DrivePad({
  viewer,
  exit,
}: {
  viewer: Viewer;
  exit: () => void;
}) {
  const output = useRef<HTMLOutputElement>(null);
  const drive = viewer.drive!;
  useEffect(() => {
    const area = output.current!.closest(".viewport")!;
    const canvas = area.querySelector("canvas")!;
    drive.output = output.current;
    canvas.focus({ preventScroll: true });
    const keyboard = (event: KeyboardEvent) => {
      if (
        event.type === "keydown" &&
        (event.ctrlKey ||
          event.altKey ||
          event.metaKey ||
          !area.contains(document.activeElement))
      )
        return;
      if (
        event.type === "keydown" &&
        event.key === " " &&
        event.target instanceof HTMLButtonElement
      )
        return;
      const button = buttons.find((b) => b[3] === event.key.toUpperCase());
      if (!button) return;
      event.preventDefault();
      drive.input(button[0], event.type === "keydown");
    };
    const controller = new AbortController();
    const { signal } = controller;
    window.addEventListener("keydown", keyboard, { signal });
    window.addEventListener("keyup", keyboard, { signal });
    window.addEventListener("blur", drive.stop, { signal });
    document.addEventListener("visibilitychange", drive.stop, { signal });
    document.addEventListener(
      "focusin",
      (e) => {
        if (!area.contains(e.target as Node)) drive.stop();
      },
      { signal },
    );
    return () => {
      controller.abort();
      drive.output = null;
      drive.stop();
    };
  }, [drive]);
  return (
    <>
      <div className="stage-actions">
        <output
          ref={output}
          className="glass drive-stats"
          aria-live="off"
          aria-label="Vehicle telemetry"
        />
        <div className="glass">
          <button
            className="icon"
            aria-label="Reset drive"
            title="Reset drive"
            onClick={() => {
              viewer.resetDrive();
              output.current
                ?.closest(".viewport")
                ?.querySelector("canvas")
                ?.focus({ preventScroll: true });
            }}
          >
            <RotateCcw size={17} />
          </button>
          <button
            className="icon"
            aria-label="Exit drive"
            title="Exit drive"
            onClick={exit}
          >
            <X size={18} />
          </button>
        </div>
      </div>
      <div
        className="drive-pad glass"
        role="group"
        aria-label="Driving controls"
      >
        {buttons.map(([key, label, Icon, shortcut]) => {
          const set = (held: boolean) => drive.input(key, held);
          return (
            <button
              key={key}
              title={label}
              aria-label={label}
              aria-keyshortcuts={shortcut === " " ? "Space" : shortcut}
              className="icon"
              onPointerDown={(e) => {
                e.preventDefault();
                e.currentTarget.setPointerCapture(e.pointerId);
                set(true);
              }}
              onPointerUp={() => set(false)}
              onLostPointerCapture={() => set(false)}
              onPointerCancel={() => set(false)}
              onContextMenu={(e) => e.preventDefault()}
              onKeyDown={(e) => {
                if (e.key === " " || e.key === "Enter") set(true);
              }}
              onKeyUp={(e) => {
                if (e.key === " " || e.key === "Enter") set(false);
              }}
              onBlur={() => set(false)}
            >
              <Icon size={20} />
              <span>{shortcut === " " ? "Brake" : shortcut}</span>
            </button>
          );
        })}
      </div>
    </>
  );
}
