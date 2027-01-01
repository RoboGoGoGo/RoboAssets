"""Side growths on a horizontal produce model. All dimensions are millimetres."""

from dataclasses import dataclass

import numpy as np


def convex_bands(stations, centres, radii):
    """Split a sweep where the outer slope increases in any direction."""
    # After rescaling one axis, every cross-section is circular. The change
    # of slope in the support function, along any transverse direction n, is
    # the change in dr/dt plus n dotted with the change in centre velocity.
    step = np.diff(stations)
    speed = np.diff(centres, axis=0) / step[:, None]
    turn = np.linalg.norm(np.diff(speed, axis=0), axis=1)
    dr = np.diff(radii) / step
    breaks = np.flatnonzero(np.diff(dr) + turn > 1e-10) + 1
    start = 0
    for end in (*breaks, len(stations) - 1):
        yield slice(start, end + 1)
        start = end


@dataclass(frozen=True)
class Branch:
    """Offset elliptical rings growing along positive or negative Y.

    Each ring gives distance out from the parent, X radius, X shift and Z
    shift. The first ring meets a flat side of the parent. The visual skin
    continues inward to cover the junction.
    """

    x_mm: float
    z_mm: float
    sign: int
    aspect: float
    rows: tuple

    def __post_init__(self):
        run, radius, *_ = zip(*self.rows, strict=True)
        if (
            self.sign not in (-1, 1)
            or self.aspect <= 0
            or run[0] != 0
            or min(radius) <= 0
            or any(a >= b for a, b in zip(run, run[1:], strict=False))
        ):
            raise ValueError("Invalid lateral branch")

    @property
    def length(self):
        return self.rows[-1][0]

    def rings(self, spec):
        return tuple(
            (
                self.x_mm + dx,
                self.sign * (spec.diameter_mm / 2 + run),
                self.z_mm + dz,
                r,
                -self.sign * r * self.aspect,
            )
            for run, r, dx, dz in self.rows
        )

    def coordinates(self, spec, sides):
        angles = np.arange(sides) * (2 * np.pi / sides)
        x, y, z, rx, rz = np.array(self.rings(spec)).T[:, :, None]
        return (
            np.stack((x + rx * np.cos(angles), y + angles * 0, z + rz * np.sin(angles)), axis=-1)
            / 1000
        )

    def pieces(self):
        run, r, x, z = np.asarray(self.rows, dtype=float).T
        yield from convex_bands(run, np.column_stack((x, z / self.aspect)), r)

    def skin(self, spec, index, finish):
        from .model import Part

        # Leave a margin for the wrinkled surface and curved transition.
        radius = max(13, max(r + abs(dx) for _, r, dx, _ in self.rows)) + 1.5
        low = spec.diameter_mm / 2 - 8
        high = spec.diameter_mm / 2 + self.length
        return Part(
            f"branch_{index}",
            (self.x_mm / 1000, self.sign * (low + high) / 2000, spec.body_mm / 2000),
            (radius / 500, (high - low) / 1000, spec.body_mm / 1000),
            finish,
            "body",
            collision=False,
        )
