"""Loose produce for sorting. Profiles use (radius, height) in mm above the support.

Dimensions and masses are estimates for a single trimmed specimen. The outer
cylinder is rigid. Stalks, calyxes and individual cloves are visual details.
"""

from dataclasses import dataclass
from math import cos, sin, tau

from .model import Asset, Finish, Part, Site

_LEAF = Finish((91, 125, 46), 0.68)
_CORK = Finish((136, 93, 53), 0.84)
_STRAW = Finish((203, 163, 106), 0.78)
_CREAM = Finish((241, 226, 197), 0.67)


@dataclass(frozen=True)
class Surface:
    name: str
    finish: Finish
    profile: tuple
    count: int = 1
    pitch_radius: float = 0

    def parts(self, finish):
        contour = [(r / 1000, z / 1000) for r, z in self.profile]
        for i in range(self.count):
            angle = tau * i / self.count
            xy = tuple(self.pitch_radius * v / 1000 for v in (cos(angle), sin(angle)))
            key = self.name if self.count == 1 else f"{self.name}_{i}"
            yield Part.revolved(key, contour, finish or self.finish, "body", xy=xy)


@dataclass(frozen=True)
class Specimen:
    grams: int
    skin: Surface
    details: tuple[Surface, ...]

    def build(self, name, finish=None):
        skin = list(self.skin.parts(finish))
        parts = [*skin, *(part for detail in self.details for part in detail.parts(None))]
        # The first skin element faces +X. Evenly spaced cloves have a partner at -X.
        radius, z = max(self.skin.profile)
        span = (self.skin.pitch_radius + radius) / 1000
        height = max(p.center[2] + p.half[2] for p in parts)
        proxy = Part(
            "proxy",
            (0, 0, height / 2),
            (span, height),
            skin[0].finish,
            "body",
            self.grams / 1000,
            visible=False,
        )
        offset = (z / 1000 - skin[0].center[2]) / skin[0].half[2]
        sites = (
            Site("left_side", skin[len(skin) // 2].name, ("grasp",), (-1, 0, offset)),
            Site("right_side", skin[0].name, ("grasp",), (1, 0, offset)),
        )
        return Asset(name, [proxy, *parts], sites=sites)


# Keep the silhouettes in physical units so the same dimensions drive the
# visible mesh, collision envelope and opposing finger positions.
# fmt: off
PRODUCE = {
    "satsuma": Specimen(
        96,
        Surface("peel", Finish((246, 137, 21), 0.58), (
            (0, 2), (6, 0), (13, 0.7), (21, 3), (28, 8), (32, 15), (33, 23),
            (32, 31), (29, 37), (24, 42), (16, 45), (9, 45.5), (4, 44), (0, 42),
        )),
        (
            Surface("sepal", _LEAF, ((0, 43), (3, 44), (2, 46), (0, 46.5)), 5, 4),
            Surface("stem", _LEAF, ((0, 42), (3, 44), (2, 48), (0, 48))),
        ),
    ),
    "kiwi": Specimen(
        87,
        Surface("skin", Finish((151, 115, 66), 0.94), (
            (0, 0), (8, 0), (14, 2), (20, 7), (24, 15), (26, 26), (26.5, 35),
            (25, 45), (22, 53), (17, 59), (11, 62), (7, 62.5), (0, 61),
        )),
        (Surface("scar", Finish((85, 58, 36), 0.91), ((0, 60), (7, 62), (6, 64), (0, 63))),),
    ),
    "fig": Specimen(
        48,
        Surface("skin", Finish((87, 47, 88), 0.64), (
            (0, 1), (7, 0), (13, 1), (19, 4), (23, 9), (24, 15), (23, 22),
            (20, 28), (15, 34), (10, 39), (7, 44), (5, 49), (0, 50),
        )),
        (Surface("neck", Finish((143, 153, 65)), ((0, 46), (6, 47), (4, 51), (3, 56), (0, 56))),),
    ),
    "white_grapefruit": Specimen(
        362,
        Surface("rind", Finish((244, 207, 81), 0.65), (
            (0, 2), (9, 0), (20, 2), (31, 7), (40, 15), (46, 26), (48, 38),
            (47, 50), (43, 61), (36, 71), (25, 78), (13, 81), (6, 81.5), (0, 80),
        )),
        (Surface("calyx", _LEAF, ((0, 79), (6, 81), (4, 83), (2, 84), (0, 84))),),
    ),
    "juicing_orange": Specimen(
        143,
        Surface("peel", Finish((240, 112, 9), 0.55), (
            (0, 1), (7, 0), (15, 2), (22, 6), (29, 14), (33, 24), (34, 35),
            (32, 46), (27, 55), (20, 62), (12, 66), (6, 67), (0, 66),
        )),
        (Surface("scar", _CORK, ((0, 65), (4, 66.5), (3, 68), (0, 67.5))),),
    ),
    "pomegranate": Specimen(
        298,
        Surface("rind", Finish((173, 27, 47), 0.35), (
            (0, 0), (12, 0), (23, 3), (34, 10), (40, 19), (43, 31), (44, 42),
            (42, 55), (37, 65), (29, 72), (18, 76), (11, 77), (8, 81), (0, 80),
        )),
        (
            Surface("crown", Finish((145, 33, 29)), (
                (0, 77), (10, 77), (8, 82), (11, 88), (8, 87), (5, 82), (0, 81),
            )),
            Surface("sepal", Finish((160, 43, 34)), ((0, 85), (3, 87), (1, 92), (0, 93)), 6, 9),
        ),
    ),
    "passion_fruit": Specimen(
        58,
        Surface("rind", Finish((76, 39, 62), 0.48), (
            (0, 0), (5, 0), (12, 2), (19, 7), (23, 14), (25, 22), (25.5, 29),
            (24, 37), (20, 45), (14, 51), (7, 54), (3, 54.5), (0, 54),
        )),
        (Surface("stem", _CORK, ((0, 53), (3, 54), (1, 57), (0, 57))),),
    ),
    "apricot": Specimen(
        39,
        Surface("skin", Finish((251, 155, 63), 0.78), (
            (0, 0), (4, 0), (9, 1.5), (15, 6), (20, 14), (21, 22), (20, 29),
            (17, 36), (12, 40), (7, 41), (4, 40), (0, 36),
        )),
        (Surface("stem", _CORK, ((0, 36), (2, 37), (1.2, 43), (0, 43))),),
    ),
    "shallot": Specimen(
        32,
        Surface("skin", Finish((191, 114, 62), 0.56), (
            (0, 0), (5, 0), (11, 4), (15, 12), (16, 21), (15, 32), (12, 43),
            (8, 52), (5, 58), (3, 63), (0, 63),
        )),
        (Surface("husk", _STRAW, ((0, 59), (4, 60), (3, 65), (4, 69), (0, 68))),),
    ),
    "radish": Specimen(
        18,
        Surface("skin", Finish((214, 23, 64), 0.41), (
            (0, 4), (5, 5), (10, 8), (14, 13), (16, 20), (15, 26),
            (12, 31), (7, 34), (3, 34.5), (0, 34),
        )),
        (
            Surface("root", _CREAM, ((0, 0), (2, 0), (4, 3), (7, 6), (0, 7))),
            Surface("stalk", _LEAF, ((0, 32), (2, 34), (1.6, 41), (0, 41)), 3, 2),
        ),
    ),
    "red_onion": Specimen(
        168,
        Surface("skin", Finish((131, 37, 73), 0.37), (
            (0, 1), (8, 0), (18, 2), (28, 7), (35, 15), (38, 25), (37, 34),
            (33, 43), (26, 50), (16, 56), (9, 61), (5, 66), (0, 66),
        )),
        (Surface("neck", Finish((119, 60, 51), 0.77), (
            (0, 62), (7, 63), (4, 68), (5, 73), (0, 72),
        )),),
    ),
    "garlic": Specimen(
        52,
        Surface("clove", _CREAM, (
            (0, 1), (6, 1), (10, 5), (12, 12), (12.5, 18), (11, 24),
            (8, 30), (4, 35), (0, 37),
        ), 8, 15),
        (
            Surface("base", _STRAW, ((0, 0), (10, 0), (14, 3), (9, 5), (0, 5))),
            Surface("stalk", Finish((226, 211, 177), 0.82), (
                (0, 3), (10, 3), (15, 26), (13, 34), (8, 40), (5, 47), (4, 57), (0, 57),
            )),
        ),
    ),
    "chestnut_mushroom": Specimen(
        28,
        Surface("cap", Finish((143, 85, 49), 0.6), (
            (0, 17), (14, 16), (20, 15), (23, 17), (24, 21), (23, 26),
            (20, 31), (15, 35), (9, 37), (0, 38),
        )),
        (
            Surface("stem", _CREAM, ((0, 0), (9, 0), (10, 3), (8, 11), (12, 20), (0, 21))),
            Surface("gills", Finish((83, 51, 35)), ((0, 16), (17, 14), (21, 16), (0, 19))),
        ),
    ),
    "butternut_squash": Specimen(
        1010,
        Surface("skin", Finish((226, 174, 110), 0.63), (
            (0, 3), (15, 0), (30, 3), (43, 12), (51, 25), (54, 42), (52, 58),
            (45, 74), (37, 89), (33, 106), (32, 134), (33, 159), (31, 179),
            (26, 188), (18, 194), (8, 196), (0, 195),
        )),
        (Surface("stalk", Finish((111, 102, 60), 0.87), (
            (0, 192), (10, 195), (6, 201), (5, 210), (0, 210),
        )),),
    ),
    "beetroot": Specimen(
        131,
        Surface("skin", Finish((97, 37, 48), 0.8), (
            (0, 0), (4, 0), (6, 7), (10, 13), (17, 19), (25, 26), (31, 35),
            (34, 45), (33, 55), (28, 64), (20, 69), (11, 71), (0, 69),
        )),
        (Surface("stem", Finish((136, 30, 62)), ((0, 67), (4, 70), (3, 79), (0, 79)), 5, 6),),
    ),
    "kohlrabi": Specimen(
        253,
        Surface("skin", Finish((165, 193, 85), 0.56), (
            (0, 0), (11, 0), (15, 5), (27, 9), (37, 16), (43, 26), (45, 38),
            (43, 49), (36, 58), (25, 64), (12, 67), (0, 66),
        )),
        (
            Surface("stub", _LEAF, ((0, 51), (6, 56), (4, 65), (0, 65)), 6, 30),
            Surface("shoot", _LEAF, ((0, 62), (5, 66), (3, 79), (0, 79)), 4, 8),
        ),
    ),
}
# fmt: on
