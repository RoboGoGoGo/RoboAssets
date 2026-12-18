"""Turned stock for bore picking. Axial sections in millimetres, bottom first."""

from dataclasses import dataclass

from .model import Asset, Finish, Part, Radial, Site


@dataclass(frozen=True)
class Turning:
    bore: float
    grams: float
    material: str
    finish: Finish
    # Heights must increase even across the relief at a shoulder.
    outside: tuple

    @property
    def radius(self):
        return self.bore / 2000

    @property
    def radial(self):
        rows = tuple((z / 1000, r / 1000, self.radius) for z, r in self.outside)
        return Radial(0, rows, 32)

    def surface(self, name, finish=None):
        """Close the profile along the bore with a lead-in on either end."""
        outside = [(r / 1000, z / 1000) for z, r in self.outside]
        h = outside[-1][1]
        r = self.radius
        bevel = 0.0007
        profile = (*outside, (r + bevel, h), (r, h - bevel), (r, bevel), (r + bevel, 0), outside[0])
        return Part.revolved(name, profile, finish or self.finish, "body")

    def build(self, name, finish=None):
        part = self.surface("turning", finish)
        proxy = Part(
            "envelope",
            part.center,
            part.size,
            part.finish,
            "body",
            self.grams / 1000,
            visible=False,
            friction=0.41,
        )
        radius = self.radius / part.size[0]
        return Asset(
            name,
            [proxy, part],
            sites=(
                Site("axis", "turning", ("insert", "align"), (0, 0, 1)),
                Site("left_bore", "turning", ("grasp",), (-radius, 0, 0)),
                Site("right_bore", "turning", ("grasp",), (radius, 0, 0)),
            ),
        )


TURNINGS = {
    "flanged_bronze_bushing": Turning(
        36,
        229,
        "bronze",
        Finish((196, 133, 63), 0.29, 0.72),
        (
            (0, 22),
            (1, 23),
            (23, 23),
            (23.5, 22.5),
            (24.5, 22.5),
            (25, 30),
            (25.7, 31),
            (29.2, 31),
            (30, 30.2),
        ),
    ),
    "bearing_inner_race": Turning(
        46,
        182,
        "steel",
        Finish((165, 183, 197), 0.23, 0.82),
        (
            (0, 29.2),
            (1, 30.2),
            (5, 30.2),
            (5.8, 30),
            (6.6, 29.4),
            (7.6, 28.8),
            (9.2, 28.2),
            (11, 28),
            (12.8, 28.2),
            (14.4, 28.8),
            (15.4, 29.4),
            (16.2, 30),
            (17, 30.2),
            (21, 30.2),
            (22, 29.2),
        ),
    ),
    "poly_v_pulley": Turning(
        60,
        270,
        "aluminum",
        Finish((33, 107, 123), 0.35, 0.66),
        (
            (0, 45),
            (1, 46),
            (5, 46),
            (6, 44),
            (8, 41),
            (11, 45.5),
            (12, 45.5),
            (15, 41),
            (18, 45.5),
            (19, 45.5),
            (22, 41),
            (24, 44),
            (25, 46),
            (29, 46),
            (30, 45),
        ),
    ),
    "pipe_ferrule": Turning(
        80,
        330,
        "steel",
        Finish((187, 194, 198), 0.19, 0.68),
        (
            (0, 42.1),
            (0.7, 42.8),
            (21, 42.8),
            (23, 43.2),
            (24.5, 44.2),
            (27, 50),
            (28, 50.5),
            (31.5, 50.5),
            (32, 50),
            (32.5, 48.4),
            (33, 47.9),
            (33.5, 46.2),
            (34, 45.7),
        ),
    ),
}
