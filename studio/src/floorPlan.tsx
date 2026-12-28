import { omitted } from "./roomSetup";
import { useState } from "react";
import { LocateFixed } from "lucide-react";
import { label, type Layout } from "./catalog";

type Point = [number, number];

function along(path: Point[], distance: number) {
  for (let i = 1; i < path.length; i++) {
    const [x, y] = path[i - 1];
    const dx = path[i][0] - x,
      dy = path[i][1] - y;
    const length = Math.hypot(dx, dy);
    if (distance <= length)
      return [x + (dx * distance) / length, y + (dy * distance) / length];
    distance -= length;
  }
  return path[path.length - 1];
}

export function FloorPlan({
  room,
  focus,
  selected,
}: {
  room: Layout;
  focus?: (name: string) => void;
  selected?: string;
}) {
  const [progress, setProgress] = useState(100);
  if (!room.access || !room.footprints) return null;
  const skip = omitted(room);
  const { target, width, path, task } = room.access;
  const [[, [left, bottom, right, top]], ...boxes] = Object.entries(
    room.footprints,
  ).filter(([name]) => !skip.has(name));
  const w = right - left,
    h = top - bottom;
  const length = path
    .slice(1)
    .reduce(
      (sum, [x, y], i) => sum + Math.hypot(x - path[i][0], y - path[i][1]),
      0,
    );
  const distance = (length * progress) / 100;
  const [x, y] = along(path, distance);
  const line = path.map(([x, y]) => [x, -y].join(",")).join(" ");
  const half = width / 2;
  return (
    <details className="floor-plan">
      <summary>Floor plan · {width.toFixed(2)} m clear</summary>
      {room.robot && <p>{task}</p>}
      <svg
        viewBox={[left, -top, w, h].join(" ")}
        role="img"
        aria-label={
          !room.robot
            ? "Floor plan of " + label(room.name)
            : `Top view of ${label(room.name)} with a service route from the open edge to ${label(target)}`
        }
      >
        {boxes.map(([name, [x1, y1, x2, y2]]) => (
          <rect
            key={name}
            x={x1}
            y={-y2}
            width={x2 - x1}
            height={y2 - y1}
            fill={
              name === target
                ? "#bd4819"
                : room.robots?.includes(name)
                  ? "#27364d"
                  : "#bec9d2"
            }
            stroke="white"
            strokeWidth={0.018}
          >
            <title>{label(name)}</title>
          </rect>
        ))}
        {room.robot && (
          <>
            {path.slice(1).map(([x, y], i) => {
              const [x0, y0] = path[i];
              return (
                <rect
                  key={i}
                  x={Math.min(x0, x) - half}
                  y={-Math.max(y0, y) - half}
                  width={Math.abs(x0 - x) + width}
                  height={Math.abs(y0 - y) + width}
                  fill="#b0e0d4"
                />
              );
            })}
            <polyline
              points={line}
              stroke="#156357"
              strokeWidth={w / 165}
              strokeDasharray=".12 .08"
              fill="none"
            />
            <rect
              x={x - half}
              y={-y - half}
              width={width}
              height={width}
              stroke="#136456"
              strokeWidth={w / 200}
              fill="#24826e"
              fillOpacity=".18"
            />
            <circle cx={x} cy={-y} r={w / 65} fill="#136456" />
          </>
        )}
      </svg>
      {room.robot && (
        <>
          <div className="plan-key">
            <span>Clearance</span>
            <span>Stop target</span>
            <span>Robot</span>
          </div>
          <label>
            Trace approach · {distance.toFixed(2)} / {length.toFixed(2)} m
            <input
              type="range"
              min="0"
              max="100"
              value={progress}
              onChange={(e) => setProgress(e.currentTarget.valueAsNumber)}
            />
          </label>
        </>
      )}
      <p>
        {w.toFixed(1)} × {h.toFixed(1)} m floor.{" "}
        {width < 1.45 ? "Compact cart approach. " : ""}Clear up to 2 m high in
        the starting layout. Check the load and moving parts before driving.
      </p>
      {focus && (
        <button type="button" className="btn" onClick={() => focus(target)}>
          <LocateFixed size={16} />{" "}
          {selected === target
            ? "Show whole environment"
            : "Locate " + label(target)}
        </button>
      )}
    </details>
  );
}
