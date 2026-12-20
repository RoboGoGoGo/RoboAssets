"""Geometric checks in the authored rest pose. No dynamics or renderer required."""

from dataclasses import dataclass
from itertools import combinations

import numpy as np


@dataclass(frozen=True)
class Issue:
    kind: str
    objects: tuple[str, ...]
    distance_m: float

    def __str__(self):
        return f"{self.kind} ({', '.join(self.objects)}): {self.distance_m:.4f} m"


def penetration(a, b):
    """Separating axis test. All local boxes within an instance share axes."""
    axes = np.vstack(
        (
            a.rotation.T,
            b.rotation.T,
            np.cross(a.rotation.T[:, None, :], b.rotation.T).reshape(-1, 3),
        )
    )
    lengths = np.linalg.norm(axes, axis=1)
    axes = axes[lengths > 1e-8] / lengths[lengths > 1e-8, None]

    def project(obj):
        centers, sizes = map(np.array, zip(*obj.boxes, strict=True))
        return (centers @ obj.rotation.T + obj.center) @ axes.T, sizes @ abs(
            obj.rotation.T @ axes.T
        ) / 2

    ca, ha = project(a)
    cb, hb = project(b)
    worst = 0.0
    for center, half in zip(ca, ha, strict=True):
        overlap = half + hb - abs(cb - center)
        worst = max(worst, float(np.min(overlap, axis=1).max()))
    return worst


def validate(plan, items, tolerance):
    if not 0 <= tolerance < np.inf:
        raise ValueError("Expected finite nonnegative tolerance")
    solids = [obj for obj in items.values() if not obj.row.get("decor")]
    bounds = {obj.name: obj.bounds for obj in solids}
    for obj in solids:
        lo, hi = bounds[obj.name]
        if "room" in plan and obj.name not in {
            "floor",
            *(s + "_wall" for s in ("left", "right", "back", "front")),
        }:
            w, d, h = plan["room"]["dimensions"]
            outside = max(np.max([-w / 2, -d / 2, 0] - lo), np.max(hi - [w / 2, d / 2, h]))
            if outside > tolerance:
                yield Issue("outside_room", (obj.name,), float(outside))
        if "on" in obj.row:
            support = items[obj.row["on"]]
            center, size = support.surface(obj.row.get("surface"))
            relative = support.rotation.T @ (obj.center - center)
            span = abs(support.rotation.T @ obj.rotation) @ obj.size
            excess = max((abs(relative) + (span - size) / 2)[:2])
            if excess > tolerance + float(obj.row.get("overhang_m", 0)):
                yield Issue("overhang", (obj.name, support.name), float(excess))
            gap = lo[2] - center[2] - size[2] / 2
            if gap > tolerance:
                yield Issue("gap", (obj.name, support.name), float(gap))
    for a, b in combinations(solids, 2):
        lo, hi = bounds[a.name]
        other_lo, other_hi = bounds[b.name]
        if np.any(np.minimum(hi, other_hi) - np.maximum(lo, other_lo) <= tolerance):
            continue
        depth = penetration(a, b)
        if depth > tolerance:
            yield Issue("intersection", (a.name, b.name), depth)
