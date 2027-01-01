"""Contact and visual profiles for fruit with a distinct width and thickness.

A ring has an axial position, a radius and a centre offset. Its two radii
share a constant aspect ratio, so consecutive rings bound a convex frustum
even if their centres shift. A bend in a banana can split the solid, while an
oval fruit usually needs only one convex piece.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .fruit_skin import smooth
from .produce_branch import Branch, convex_bands

SIDES = 16


@dataclass(frozen=True)
class Loft:
    x_mm: int
    axis: str
    # Axial station (% of length), radius and centre shift (% of maximum
    # radius). Z-up profiles shift in X, counter-top profiles run along X
    # and shift in Z. A stalk can place the grip below the broadest ring.
    rows: tuple
    branches: tuple[Branch, ...] = ()
    grip_at: int | None = None

    def __post_init__(self):
        positions, radii, _ = zip(*self.rows, strict=True)
        if (
            self.axis not in ("x", "z")
            or positions[0] != 0
            or positions[-1] != 100
            or any(a >= b for a, b in zip(positions, positions[1:], strict=False))
            or min(radii) <= 0
            or max(radii) != 100
        ):
            raise ValueError("Invalid produce loft")
        if self.grip_at is not None and (self.axis != "z" or self.grip_at not in positions):
            raise ValueError("Choose a ring on the upright stalk")

        if self.branches:
            ends = [
                max((b.length for b in self.branches if b.sign == sign), default=0)
                for sign in (-1, 1)
            ]
            if self.axis != "x" or ends[0] != ends[1]:
                raise ValueError("Lateral growths must be centered in the footprint")

    def width(self, spec):
        if self.grip_at is not None:
            width, remainder = divmod(spec.diameter_mm * 100, self._grip_ring()[1])
            if remainder:
                raise ValueError("The grip must give a whole millimetre footprint")
            return int(width)
        return spec.diameter_mm + 2 * max((b.length for b in self.branches), default=0)

    def axes(self, spec):
        """Lengths of the long axis and the transverse axis that can bend, in mm."""
        return (spec.body_mm, self.x_mm) if self.axis == "z" else (self.x_mm, spec.body_mm)

    def transverse(self, spec, radius, offset):
        _, width = self.axes(spec)
        low = min(c - r for _, r, c in self.rows)
        high = max(c + r for _, r, c in self.rows)
        scale = width / (high - low)
        center = (np.clip(offset, low + radius, high - radius) - (high + low) / 2) * scale
        return center, scale

    def _grip_ring(self):
        if self.grip_at is not None:
            return next(row for row in self.rows if row[0] == self.grip_at)
        wide = (row for row in self.rows if row[1] == 100)
        # Avoid the side shoots by gripping the central knuckle.
        return min(wide, key=lambda p: abs(p[0] - 50)) if self.branches else next(wide)

    def grip(self, spec):
        pos, radius, shift = self._grip_ring()
        offset, _ = self.transverse(spec, radius, shift)
        z = spec.body_mm
        if self.axis == "z":
            return float(offset), z * pos / 100
        return self.x_mm * (pos / 100 - 0.5), float(offset) + z / 2

    def rings(self, spec):
        """Centres and radii in mm, in native coordinates."""
        result = []
        diameter = spec.diameter_mm if self.branches else self.width(spec)
        for pos, radius, shift in self.rows:
            offset, scale = self.transverse(spec, radius, shift)
            side = float(offset)
            half = radius * scale
            grip = radius * diameter / 200
            if self.axis == "z":
                result.append((side, spec.body_mm * pos / 100, half, grip))
            else:
                result.append((self.x_mm * (pos / 100 - 0.5), side + spec.body_mm / 2, -half, grip))
        return tuple(result)

    def metadata(self, spec):
        return {
            "axis": self.axis,
            "sides": SIDES,
            **(
                {"branches_mm": [list(map(list, b.rings(spec))) for b in self.branches]}
                if self.branches
                else {}
            ),
            "rings_mm": [[round(x, 8) for x in row] for row in self.rings(spec)],
        }

    def coordinates(self, spec):
        """One shared vertex loop per section. The exterior also drives portable proxies."""
        a = np.arange(SIDES) * (2 * np.pi / SIDES)
        x, z, side, grip = np.asarray(self.rings(spec)).T[:, :, None]
        delta = side * np.cos(a)
        across = np.sin(a)
        if self.branches:
            # Three vertices at each side make a flat seat for a lateral graft.
            flat = np.cos(2 * np.pi / SIDES)
            across = np.clip(across / flat, -1, 1)
            # Broad bases keep uneven side growths from rolling a root.
            delta = side * np.where(delta < 0, np.minimum(1, np.cos(a) / flat), np.cos(a))
        return (
            np.stack(
                (
                    x + (delta if self.axis == "z" else 0 * delta),
                    grip * across,
                    z + (delta if self.axis == "x" else 0 * delta),
                ),
                axis=-1,
            )
            / 1000
        )

    def pieces(self):
        # Join adjacent bands whenever the two extreme longitudinal profiles
        # stay convex. Every intermediate direction is a weighted average.
        station, r, c = np.array(self.rows, dtype=float).T
        yield from convex_bands(station, c[:, None], r)

    def sweeps(self, spec):
        """Independent runs of adjacent rings in metres."""
        yield self.coordinates(spec), self.pieces()
        for branch in self.branches:
            yield branch.coordinates(spec, SIDES), branch.pieces()

    def profile(self, spec):
        """Circular meridian before bending, centred on the visual part."""
        length = self.axes(spec)[0] / 1000
        return (
            (0, -length / 2),
            *((r * spec.diameter_mm / 200000, (t / 100 - 0.5) * length) for t, r, _ in self.rows),
            (0, length / 2),
        )

    def bend(self, points, spec, station):
        # Sample the shift with the same shape-preserving cubic as the skin.
        # Clamp it at the envelope where opposite sides reach extrema on
        # different rings. Retain the two finger sites and support plane.
        x, y, z = points.T
        length, _ = self.axes(spec)
        pos, _, c = np.asarray(smooth(self.rows)).T
        along = (station * 1000 / length + 0.5) * 100
        shift = np.interp(along, pos, c)
        # The two cap centres affect the cubic tangents of the first
        # and last rings. Use the actual meridian when limiting the bend.
        path = ((0, 0), *((t, r) for t, r, _ in self.rows), (100, 0))
        stations, radii = np.asarray(smooth(path))[3:-3].T
        center, scale = self.transverse(spec, np.interp(along, stations, radii), shift)
        side = x * (200 * scale / spec.diameter_mm)
        if self.axis == "z":
            return np.column_stack((center / 1000 + side, y, z))
        return np.column_stack((z, y, center / 1000 - side))


@lru_cache(maxsize=64)
def solid(key):
    """Disjoint convex components with shared faces and no double-counted mass."""
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    from .fresh import specimen_info

    spec = specimen_info(key)
    vertices, faces = [], []
    blocks = (rings[piece] for rings, slices in spec.loft.sweeps(spec) for piece in slices)
    for block in blocks:
        start = len(vertices)
        for i, ring in enumerate(block):
            if i:
                base = len(vertices) - SIDES
                for j in range(SIDES):
                    a, b = base + j, base + (j + 1) % SIDES
                    faces.extend(((a, b, a + SIDES), (b, b + SIDES, a + SIDES)))
            vertices.extend(ring)
        end = len(vertices) - SIDES
        for i in range(1, SIDES - 1):
            faces.append((start, start + i + 1, start + i))
            faces.append((end, end + i, end + i + 1))
    return Solid(TriangleMesh(np.array(vertices), np.array(faces)))


# fmt: off
LOFTS = {
    "open_calabrese": Loft(138, "z", ((0, 28, 0), (2, 30, 0), (16, 30, 0), (30, 30, 0), (37, 38, 0), (45, 61, 0), (56, 83, 0), (64, 98, 0), (69, 100, 0), (76, 97, 0), (86, 83, 0), (93, 61, 0), (98, 37, 0), (100, 10, 0)), grip_at=16),
    "tight_crown": Loft(126, "z", ((0, 27, 0), (3, 30, 0), (16, 30, 0), (28, 30, 0), (34, 36, 0), (47, 66, 0), (56, 91, 0), (64, 99, 0), (70, 100, 0), (81, 92, 0), (89, 79, 0), (95, 56, 0), (98, 36, 0), (100, 8, 0)), grip_at=16),
    "purple_dome": Loft(144, "z", ((0, 28, 0), (3, 30, 0), (16, 30, 0), (26, 30, 0), (33, 41, 0), (42, 62, 0), (52, 88, 0), (60, 99, 0), (68, 100, 0), (77, 95, 0), (85, 83, 0), (94, 61, 0), (98, 36, 0), (100, 11, 0)), grip_at=16),
    "honey_mango": Loft(70, "z", ((0, 24, 3), (3, 51, 6), (10, 74, 9), (22, 91, 10), (36, 99, 8), (45, 100, 5), (55, 97, 0), (68, 89, -11), (80, 77, -27), (89, 62, -42), (96, 43, -54), (99, 24, -59), (100, 8, -60))),
    "tommy_mango": Loft(86, "z", ((0, 25, 4), (3, 48, 6), (11, 71, 8), (23, 89, 9), (35, 98, 7), (46, 100, 4), (58, 98, 0), (70, 92, -6), (82, 80, -15), (91, 64, -26), (97, 40, -36), (99, 23, -41), (100, 8, -43))),
    "keitt_mango": Loft(89, "z", ((0, 27, 0), (3, 52, 3), (10, 76, 5), (22, 92, 6), (34, 99, 5), (43, 100, 3), (55, 98, 0), (67, 94, -5), (77, 87, -12), (85, 77, -21), (92, 62, -30), (97, 39, -39), (100, 11, -44))),
    "long_russet": Loft(111, "x", ((0, 17, 1), (3, 49, 0), (8, 72, -1), (15, 87, -3), (24, 94, -4), (35, 99, -1), (45, 100, 0), (56, 98, -2), (68, 96, -4), (78, 91, -4), (86, 82, -3), (93, 68, 1), (98, 41, 4), (100, 11, 5))),
    "oval_gold": Loft(84, "x", ((0, 14, 9), (3, 42, 6), (10, 68, 2), (19, 84, -1), (31, 93, -4), (43, 98, -2), (56, 100, 0), (65, 99, 2), (75, 94, 4), (85, 84, 5), (93, 67, 5), (98, 39, 2), (100, 13, 0))),
    "round_norland": Loft(74, "x", ((0, 21, 6), (4, 55, 8), (9, 72, 9), (19, 90, 7), (31, 99, 3), (42, 100, 0), (53, 97, -3), (64, 94, -6), (75, 89, -7), (86, 80, -5), (94, 63, -3), (99, 36, 0), (100, 13, 0))),
    "blocky_covington": Loft(148, "x", ((0, 9, 6), (3, 15, 4), (6, 37, 1), (12, 61, -2), (20, 81, -3), (31, 94, -2), (40, 99, -1), (49, 100, 0), (61, 97, -3), (71, 88, -4), (79, 74, 1), (87, 54, 8), (93, 32, 19), (97, 14, 29), (100, 6, 40))),
    "tapered_ruby": Loft(161, "x", ((0, 8, -19), (3, 13, -16), (8, 34, -10), (14, 53, -3), (20, 70, 2), (29, 87, 6), (37, 98, 3), (47, 100, 1), (57, 99, 0), (67, 94, -5), (75, 85, -11), (84, 71, -17), (91, 53, -20), (95, 34, -23), (97, 13, -26), (100, 7, -29))),
    "broad_purple": Loft(122, "x", ((0, 13, 8), (3, 19, 9), (8, 47, 7), (15, 71, 3), (23, 87, 0), (33, 96, -2), (44, 100, 0), (58, 98, -2), (68, 93, -4), (77, 85, -6), (87, 69, -5), (93, 51, -2), (97, 27, 4), (100, 11, 6))),
    "blunt_nantes": Loft(187, "x", ((0, 8, -59), (1, 13, -57), (2, 29, -53), (4, 44, -49), (7, 57, -40), (14, 69, -31), (26, 78, -22), (38, 88, -12), (49, 95, -5), (62, 100, 0), (70, 99, 1), (81, 97, 3), (89, 96, 0), (94, 91, 1), (97, 84, 1), (98.3, 69, 0), (99, 43, 0), (99.4, 24, 1), (100, 18, 2))),
    "wide_chantenay": Loft(132, "x", ((0, 4, -53), (2, 9, -61), (6, 17, -64), (10, 27, -63), (17, 41, -54), (26, 53, -47), (36, 62, -38), (48, 74, -26), (60, 85, -15), (68, 94, -6), (76, 100, 0), (83, 99, 1), (90, 98, 0), (95, 91, 0), (97, 78, 1), (98, 52, 1), (99, 24, 1), (100, 20, 1))),
    "slender_danvers": Loft(182, "x", ((0, 5, -38), (6, 9, -52), (12, 16, -65), (20, 26, -72), (29, 41, -59), (37, 56, -44), (47, 70, -30), (58, 82, -18), (68, 92, -8), (76, 100, 0), (84, 98, 3), (90, 96, 3), (96, 89, 6), (98, 75, 8), (98.6, 44, 8), (99, 25, 9), (100, 21, 10))),
    "english_long": Loft(273, "x", ((0, 15, 10), (1, 51, 9), (3, 76, 7), (8, 90, 4), (15, 94, 2), (27, 97, -1), (39, 99, -1), (50, 100, 0), (64, 98, -2), (74, 96, -2), (84, 91, 2), (91, 85, 9), (96, 71, 12), (98, 49, 14), (99, 19, 14), (100, 11, 15))),
    "garden_slicing": Loft(209, "x", ((0, 12, 5), (2, 49, 4), (5, 70, 3), (10, 84, 1), (19, 96, 0), (33, 99, -1), (45, 100, 0), (56, 96, -4), (68, 94, -6), (78, 93, -6), (86, 87, -7), (93, 72, -8), (97, 49, -9), (98, 26, -10), (100, 9, -12))),
    "snacking": Loft(117, "x", ((0, 9, 12), (2, 47, 11), (6, 74, 6), (13, 91, 3), (25, 98, 1), (36, 100, 0), (47, 99, -1), (59, 97, -3), (73, 93, -6), (82, 85, -8), (90, 77, -11), (95, 61, -14), (98, 38, -16), (99, 18, -18), (100, 13, -16))),
    "arched_banana": Loft(198, "x", ((0, 12, 133), (1.2, 17, 132), (2, 22, 128), (4, 48, 111), (8, 69, 86), (13, 81, 59), (20, 90, 33), (28, 96, 12), (37, 99, 1), (44, 100, 0), (51, 98, -2), (61, 98, 7), (70, 96, 28), (77, 94, 56), (82, 89, 85), (86, 78, 117), (89, 61, 149), (91, 43, 181), (94, 40, 215), (97, 40, 249), (99, 42, 267), (100, 39, 270))),
    "small_banana": Loft(112, "x", ((0, 11, 57), (2, 18, 57), (4, 41, 53), (9, 69, 43), (16, 86, 26), (25, 96, 11), (36, 99, 0), (44, 100, -1), (52, 98, -3), (63, 98, 2), (71, 96, 13), (78, 87, 31), (84, 72, 56), (88, 52, 82), (91, 36, 105), (96, 30, 139), (99, 38, 158), (100, 36, 163))),
    "thick_banana": Loft(158, "x", ((0, 9, 78), (1.5, 19, 75), (3, 46, 71), (7, 69, 58), (13, 84, 42), (21, 92, 22), (30, 98, 6), (39, 100, 0), (48, 99, -1), (59, 98, -2), (69, 95, 9), (78, 91, 28), (85, 83, 60), (90, 65, 94), (93, 42, 117), (97, 31, 145), (99, 37, 159), (100, 35, 166))),
    "branched_hand": Loft(
        126, "x", ((0, 72, 34), (3, 76, 27), (9, 78, 16), (17, 86, 3), (23, 100, 0), (33, 100, 0), (39, 82, -7), (45, 91, -4), (50, 100, 0), (57, 99, 2), (62, 95, 3), (68, 100, 0), (72, 100, 0), (78, 95, 0), (82, 100, 5), (89, 100, 5), (94, 87, 12), (98, 61, 21), (100, 32, 26)),
        (
            Branch(-28, 17, 1, 0.89, ((0, 5, 0, 0), (3, 13, -2, 0), (7, 14, -4, 0), (12, 15, -5, 1), (17, 13, -8, 3), (21, 13, -11, 5), (25, 11, -14, 5), (26, 10, -15, 6))),
            Branch(25, 17, -1, 0.94, ((0, 2.28, 0, 0), (3, 11, -1, 0), (8, 13, -2, -1), (12, 11, -3, -1), (15, 12, -5, 1), (19, 10, -6, 3), (23, 9, -7, 6), (26, 7, -8, 7))),
            Branch(44.5, 18, -1, 1.06, ((0, 4, 0, 0), (3, 9, 2, 1), (6, 10, 3, 2), (9, 9, 5, 3), (13, 7, 7, 6), (15, 4, 9, 8))),
        ),
    ),
    "pink_rhizome": Loft(
        102, "x", ((0, 52, 12), (6, 68, 7), (13, 100, 1), (23, 100, 1), (31, 91, 4), (35, 84, 0), (43, 95, -2), (50, 100, 3), (56, 91, 1), (62, 83, -4), (72, 100, 1), (82, 100, 1), (87, 86, 5), (92, 55, 15), (97, 33, 23), (100, 13, 40)),
        (
            Branch(-31.5, 15, 1, 0.91, ((0, 3, 0, 0), (2, 10, 0, 0), (6, 12, 1, 0), (11, 11, 3, 1), (16, 10, 6, 2), (20, 7, 7, 5), (23, 4, 9, 8), (24, 1, 10, 9))),
            Branch(27, 15, 1, 0.79, ((0, 4, 0, 0), (3, 10, 0, 2), (8, 11, 3, 4), (10, 9, 6, 5), (13, 5, 11, 5), (14, 1, 12, 5))),
            Branch(-31, 15, -1, 0.94, ((0, 3, 0, 0), (3, 9, 1, 0), (6, 11, 2, 0), (12, 9, 6, -1), (16, 9, 8, -2), (21, 7, 10, -3), (24, 3, 12, -5))),
        ),
    ),
    "short_rhizome": Loft(79, "x", ((0, 67, 26), (4, 73, 24), (10, 78, 16), (19, 92, 9), (26, 97, 4), (33, 84, -3), (41, 93, -7), (48, 100, 0), (59, 97, -3), (67, 81, -8), (75, 77, -4), (83, 73, 8), (91, 60, 28), (97, 46, 48), (100, 23, 55))),
}
# fmt: on
