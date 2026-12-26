"""Individual, original mechanisms. Dimensions in the workshop drawings are mm."""

from collections.abc import Callable
from dataclasses import dataclass

from ..model import Asset, Finish, Part

BRASS = Finish((218, 164, 83), 0.245, 0.88, "brushed")
NICKEL = Finish((190, 199, 206), 0.21, 0.9, "brushed")
BLACK = Finish((22, 25, 29), 0.37, 0.23)
RUBBER = Finish((31, 30, 28), 0.78)


def metres(values):
    return tuple(v / 1000 for v in values)


class Drawing:
    def __init__(self):
        self.parts = []

    def block(
        self, name, finish, center, size, edge=0, *, axis=None, link="fixed", grams=0, solid=False
    ):
        self.parts.append(
            Part(
                name,
                metres(center),
                metres(size),
                finish,
                link,
                grams / 1000,
                bevel=edge / 1000,
                round_axis=axis,
                collision=solid or grams > 0,
            )
        )

    def turn(self, name, finish, x, y, profile):
        self.parts.append(
            Part.revolved(name, [metres(pair) for pair in profile], finish, xy=metres((x, y)))
        )

    def round_contact(self, link, finish, center, radius, length, axis, grams):
        """Inscribed strips for the box-based native solver, weighted by volume."""
        edges = [
            radius * i
            for i in (
                -0.995,
                -0.96,
                -0.89,
                -0.8,
                -0.69,
                -0.55,
                -0.39,
                -0.22,
                -0.075,
                0.075,
                0.22,
                0.39,
                0.55,
                0.69,
                0.8,
                0.89,
                0.96,
                0.995,
            )
        ]
        strips = []
        for lo, hi in zip(edges, edges[1:], strict=False):
            half = (radius**2 - max(abs(lo), abs(hi)) ** 2) ** 0.5
            strips.append(((lo + hi) / 2, hi - lo, 2 * half))
        area = sum(w * h for _, w, h in strips)
        for i, (offset, w, h) in enumerate(strips):
            point = list(center)
            point[(axis + 1) % 3] += offset
            size = [length, w, h]
            size = size[-axis:] + size[:-axis]
            self.parts.append(
                Part(
                    f"{link}_contact_{i}",
                    metres(point),
                    metres(size),
                    finish,
                    link,
                    grams * w * h / area / 1000,
                    visible=False,
                )
            )


@dataclass(frozen=True)
class Original:
    """Discovery and export metadata. Each drawing defines its own geometry and motion."""

    name: str
    build: Callable[[], Asset]
    family: str
    environment: str
    interactions: tuple[str, ...]
    materials: tuple[str, ...]
    mechanisms: tuple[str, ...]
    notes: str
    behavior: str | None = None
    mapped: bool = False
    fine_turning: bool = False
    coated_parts: tuple[str, ...] = ()
    shells: Callable[[Asset], dict[str, tuple]] | None = None
