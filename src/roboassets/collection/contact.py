"""L1 box sections for continuous surfaces that no longer have separate visible parts."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from .. import flatware


def sectioned(name, part):
    # A saved older assembly can share a design ID. Match the new surface as well.
    if part.name == "produce_0":
        return name in {
            "pbr_banana",
            "pbr_sweet_potato",
            "pbr_potato",
            "pbr_croissant",
            "pbr_baguette",
            "pbr_beef_steak",
        }
    return (name, part.name) in {
        ("cutting_board", "slab"),
        ("pbr_spring_washer", "washer_0"),
        ("pbr_compression_spring", "tube_0"),
        ("pbr_folded_towel", "towel_0"),
        ("pbr_tennis_ball", "oval_0"),
    }


def _sections(name):
    if name == "cutting_board":
        # Approximate the 1.6 mm eased perimeter, preserving the uninterrupted
        # top plane and the bottom support for both sides of the board.
        edge = 0.8 / 19
        yield (0, 0, 0), (1, 1, 1 - 2 * edge)
        for sign in (-1, 1):
            yield (0, 0, sign * (1 - edge) / 2), (1 - 1.6 / 316, 1 - 1.6 / 204, edge)
    elif name in ("pbr_spring_washer", "pbr_compression_spring"):
        # Preserve the central opening. Coordinates are fractions of full size.
        inside = 0.29 if name == "pbr_spring_washer" else 0.37
        depth = 0.5 - inside
        for sign in (-1, 1):
            yield (sign * (0.5 - depth / 2), 0, 0), (depth, 2 * inside, 1)
            yield (0, sign * (0.5 - depth / 2), 0), (2 * inside, depth, 1)
            for other in (-1, 1):
                corner = 0.65 * depth
                yield (
                    (sign * (inside + corner / 2), other * (inside + corner / 2), 0),
                    (corner, corner, 1),
                )
    elif name == "pbr_tennis_ball":
        for i in range(-2, 3):
            for j in range(-2, 3):
                r2 = (i * i + j * j) / 25
                if r2 < 0.25:
                    yield (i / 5, j / 5, 0), (0.2, 0.2, np.sqrt(1 - 4 * r2))
    elif name == "pbr_folded_towel":
        for i in range(4):
            width = (0.94, 1, 1, 0.91)[i]
            yield ((1 - width) / 2, 0, (i - 1.5) / 4), (width, 1, 0.25)
    else:
        # Match the bounds of nine adjoining slices of the same profile used
        # for the visual. This keeps the croissant and banana curved in contact.
        from .produce import _surface

        u, a = np.meshgrid(np.linspace(-1, 1, 91), np.arange(32) * np.pi / 16, indexing="ij")
        points = np.stack(_surface(name.removeprefix("pbr_"), u, a), axis=2)
        points -= points.min(axis=(0, 1))
        points = points / points.max(axis=(0, 1)) - 0.5
        for start in range(0, 90, 10):
            section = points[start : start + 11]
            lo, hi = section.min(axis=(0, 1)), section.max(axis=(0, 1))
            yield (lo + hi) / 2, hi - lo


def contact_parts(name, part):
    if name in flatware.PRESSED:
        return flatware.contacts(name, part)
    if not sectioned(name, part):
        return (part,)
    return _partition(name, part)


@lru_cache(maxsize=32)
def _partition(name, part):
    size = np.asarray(part.size)
    return tuple(
        replace(
            part,
            name=f"section_{i}",
            center=part.center + size * offset,
            size=size * scale,
            bevel=0,
        )
        for i, (offset, scale) in enumerate(_sections(name))
    )
