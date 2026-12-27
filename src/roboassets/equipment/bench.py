"""Helpers for drawing individual bench fixtures in millimetres and grams."""

from dataclasses import dataclass
from math import ceil, radians, sqrt

from ..model import Asset, Finish, Joint, Part, Site
from ..originals.drawing import Drawing, metres

steel = Finish((158, 170, 174), 0.29, 0.76, "brushed")
ink = Finish((36, 46, 50), 0.34, 0.22)
ivory = Finish((242, 224, 185), 0.32)
oak = Finish((190, 131, 79), 0.44, pattern="oak")
walnut = Finish((120, 66, 38), 0.46, pattern="oak_cross")
red = Finish((177, 48, 30), 0.28, 0.27)
teal = Finish((20, 92, 90), 0.31, 0.25)
blue = Finish((53, 81, 130), 0.3, 0.18)
yellow = Finish((233, 155, 38), 0.31, 0.23)
copper = Finish((181, 95, 59), 0.26, 0.76, "brushed")
rubber = Finish((37, 34, 32), 0.79)
brass = Finish((212, 161, 78), 0.25, 0.84, "brushed")


class Bench(Drawing):
    def __init__(self):
        super().__init__()
        self.joints = []
        self.sites = []

    def part(
        self, name, finish, center, size, edge=0, axis=None, link="fixed", mass=0, *, solid=False
    ):
        self.block(name, finish, center, size, edge, axis=axis, link=link, grams=mass, solid=solid)

    def sleeve(self, name, finish, inner, outer, low, high):
        """Inscribed contact strips for a fixed annular guide on the vertical axis."""
        # Use the nearest edge to bound the bore and the far edge for the outside.
        # Splitting at the tangent keeps the full-width end strips continuous.
        if not 0 < inner < outer or not low < high:
            raise ValueError("Expected a positive bore, wall thickness and height")
        # On thin walls, partition by squared distance so neighbouring strips
        # overlap at the middle radius even close to the tangent.
        if outer - inner < inner / 4:
            mid = (inner + outer) / 2
            count = ceil(inner**2 / (mid**2 - inner**2)) + 1
            edges = [inner * sqrt(i / count) for i in range(count + 1)]
        else:
            edges = [inner * i / 10 for i in range(11)]
        edges.extend(inner + (outer - inner) * i / 5 for i in range(1, 5))
        for i, (a, b) in enumerate(zip(edges, edges[1:], strict=False)):
            start = sqrt(max(0, inner**2 - a**2))
            end = sqrt(outer**2 - b**2)
            for k, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
                center = sx * (start + end) / 2, sy * (a + b) / 2, (low + high) / 2
                self.parts.append(
                    Part(
                        f"{name}_{i}_{k}",
                        metres(center),
                        metres((end - start, b - a, high - low)),
                        finish,
                        visible=False,
                    )
                )

    def motion(self, name, grip, axis, travel, actions, *, pivot=None, drag=None, friction=None):
        handle = next(p for p in self.parts if p.name == grip)
        if handle.link != name:
            raise ValueError(f"{grip} must move with {name}")
        rotary = pivot is not None
        self.joints.append(
            Joint(
                name,
                axis,
                radians(travel) if rotary else travel / 1000,
                handle.center,
                metres(pivot) if rotary else None,
                damping=drag if drag is not None else (0.012 if rotary else 3),
                resistance=friction if friction is not None else (0.025 if rotary else 2),
            )
        )
        self.sites.append(Site(name, grip, actions, (0, 0, 1)))

    def model(self, name):
        return Asset(name, self.parts, self.joints, sites=self.sites)

    def feet(self, x, y, h=5, diameter=18):
        for i, (a, b) in enumerate(((-x, y), (x, y), (-x, -y), (x, -y))):
            self.part(
                f"foot_{i}", rubber, (a, b, h / 2), (diameter, diameter, h), 1, "z", solid=True
            )


@dataclass(frozen=True)
class DrawingReview:
    title: str
    notes: str
    comparison: str
    distinction: str
    materials: tuple[str, ...]
