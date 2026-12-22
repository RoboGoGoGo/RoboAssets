"""Dimensioned goods with procedural GLB materials. Profiles are (radius, z) in mm.

All dimensions, masses and finishes are estimates. Relief on the visual mesh
does not add contacts. Hollow items can supply a polygonal interior for L1.
"""

from dataclasses import dataclass

from .model import Asset, Finish, Part, Radial, Site
from .produce import Surface


@dataclass(frozen=True)
class Good:
    family: str
    setting: str
    grams: int
    shell: Surface
    details: tuple[Surface, ...] = ()
    bore: float = 0
    # Foot radius, then wall sections (z, outside, inside).
    vessel: tuple = ()

    def build(self, name, finish=None):
        (skin,) = self.shell.parts(finish)
        parts = [skin, *(p for detail in self.details for p in detail.parts(None))]
        height = max(p.center[2] + p.half[2] for p in parts)
        radius = skin.size[0]
        proxy = Part(
            "proxy",
            (0, 0, height / 2),
            (radius, height),
            skin.finish,
            "body",
            self.grams / 1000,
            visible=False,
        )
        # Pick a ring on the widest band nearest the middle of the object.
        z = min((z for r, z in skin.profile if r == radius), key=abs)
        sites = tuple(
            Site(side + "_side", skin.name, ("grasp",), (sign, 0, z / skin.half[2]))
            for side, sign in (("left", -1), ("right", 1))
        )
        return Asset(name, [proxy, *parts], sites=sites)

    def contact(self, radius, height):
        if self.bore:
            hole = self.bore / 1000
            return Radial(0, ((0, radius, hole), (height, radius, hole)), 32)
        if self.vessel:
            foot, *walls = self.vessel
            sections = [(z / 1000, r / 1000, inner / 1000) for z, r, inner in walls]
            _, outer, inner = sections[-1]
            sections[-1] = (height, outer, inner)
            return Radial(foot / 1000, sections, 32)
        return Radial(radius, ((height, radius, 0),), 32)


def _skin(name, rgb, profile, roughness=0.58, metal=0):
    return Surface(name, Finish(rgb, roughness, metal), profile)


def _threads():
    # Rounded thread crests on either side of the smooth wrench land.
    for start in (0.5, 32.3):
        for i in range(10):
            z = start + 1.8 * i
            yield (9.6, z)
            yield (10.65, z + 0.65)
            yield (10.65, z + 1.05)


_BARK = Finish((111, 78, 38), 0.83)
_BLACK = Finish((39, 38, 34), 0.71)
_STEM = Surface("stem", _BARK, ((0, 55), (2.5, 57), (2, 70), (1.7, 80), (0, 81)))

# fmt: off
GOODS = {
    "granny_smith": Good("fresh_produce", "kitchen", 173,
        _skin("apple", (154, 190, 49), (
            (0, 6), (7, 2), (13, 0), (19, 1), (25, 5), (31, 14), (35, 25),
            (38, 38), (38.5, 46), (37, 54), (33, 61), (27, 66), (21, 68),
            (15, 67), (10, 64), (6, 61), (0, 57),
        ), 0.35), (_STEM,)),
    "conference_pear": Good("fresh_produce", "kitchen", 183,
        _skin("pear", (164, 171, 68), (
            (0, 2), (9, 0), (16, 1), (24, 5), (30, 12), (33, 21), (34, 30),
            (33, 39), (30, 49), (25, 59), (21, 68), (18, 78), (16, 92),
            (14, 101), (11, 107), (6, 110), (0, 108),
        )), (Surface("stem", _BARK, ((0, 107), (3, 108), (2, 117), (2.5, 128), (0, 129))),)),
    "hass_avocado": Good("fresh_produce", "kitchen", 209,
        _skin("avocado", (59, 69, 29), (
            (0, 0), (8, 0), (16, 2), (26, 8), (33, 17), (37, 28), (38, 39),
            (36, 52), (31, 65), (26, 77), (22, 88), (17, 96), (10, 101), (0, 102),
        ), 0.46), (Surface("scar", _BARK, ((0, 101), (6, 101), (5, 104), (0, 103))),)),
    "cantaloupe": Good("fresh_produce", "kitchen", 895,
        _skin("netted_rind", (187, 166, 105), (
            (0, 3), (14, 0), (29, 4), (43, 13), (53, 24), (59, 39), (62, 56),
            (62.5, 66), (61, 81), (56, 96), (48, 110), (36, 120), (21, 127),
            (10, 129), (0, 127),
        ), 0.77), (Surface("scar", _BARK, ((0, 126), (9, 128), (6, 132), (0, 131))),)),
    "watermelon": Good("fresh_produce", "kitchen", 3280,
        _skin("striped_rind", (109, 156, 58), (
            (0, 1), (14, 0), (32, 5), (51, 15), (68, 31), (79, 50), (85, 74),
            (87, 99), (85, 124), (79, 147), (68, 166), (52, 183), (33, 194),
            (17, 199), (8, 200), (0, 198),
        ), 0.4), (Surface("scar", _BARK, ((0, 197), (6, 200), (4, 203), (0, 203))),)),
    "yellow_courgette": Good("fresh_produce", "kitchen", 224,
        _skin("squash", (236, 189, 37), (
            (0, 2), (7, 0), (14, 3), (20, 9), (23, 19), (24, 33), (23, 49),
            (21, 72), (20, 101), (19, 130), (17, 151), (14, 162), (9, 169), (0, 169),
        ), 0.37), (Surface("stem", Finish((76, 107, 40), 0.72), (
            (0, 165), (11, 167), (9, 172), (7, 180), (8, 189), (0, 190),
        )),)),

    "blanda_bamboo": Good("kitchen_essentials", "kitchen", 820,
        _skin("bamboo", (204, 154, 89), (
            (0, 2), (51, 2), (54, 0), (62, 0), (64, 4), (83, 14), (100, 28),
            (116, 48), (129, 73), (137, 100), (140, 124), (139, 127), (133, 127),
            (131, 125), (128, 102), (120, 76), (108, 53), (92, 34), (75, 21),
            (56, 13), (31, 10), (0, 10),
        ), 0.39), vessel=(62, (10, 77, 31), (30, 102, 86), (74, 130, 118), (127, 140, 131))),
    "daggaster_bowl": Good("kitchen_essentials", "kitchen", 280,
        _skin("speckle", (184, 187, 178), (
            (0, 4), (26, 4), (27, 0), (32, 0), (34, 5), (46, 9), (56, 16),
            (63, 26), (68, 39), (70, 54), (69, 56), (66, 56), (65, 53),
            (63, 40), (58, 28), (50, 19), (39, 13), (24, 10), (0, 10),
        ), 0.24), vessel=(32, (10, 47, 24), (26, 63, 56), (56, 70, 65))),
    "heat_trivet": Good("kitchen_essentials", "kitchen", 74,
        _skin("cork", (186, 132, 77), (
            (0, 0), (88, 0), (89.5, 0.7), (90, 2), (90, 5), (90, 8),
            (89.5, 9.5), (88, 10), (0, 10),
        ), 0.83)),
    "intressant_mill": Good("kitchen_essentials", "kitchen", 414,
        _skin("acacia", (141, 87, 49), (
            (0, 5), (21, 5), (23, 0), (32, 0), (34, 2), (35, 8), (35, 18),
            (33, 38), (30, 63), (27, 98), (25, 135), (24.5, 159), (25, 181),
            (27, 200), (26, 202), (0, 202),
        ), 0.36), (
            Surface("washer", _BLACK, ((0, 201), (25, 201), (25, 204), (0, 204))),
            _skin("acacia_head", (152, 99, 60), ((0, 204), (26, 204), (28, 207),
                (32, 230), (33, 252), (32, 263), (29, 268), (20, 271), (0, 272)), 0.35),
        )),

    "copper_stop_coupling": Good("workshop_supplies", "workshop", 29,
        _skin("copper", (219, 129, 80), (
            (11.35, 0), (12.1, 0), (12.35, 0.3), (12.35, 17), (12, 17.6),
            (11.55, 18.2), (11.55, 19.8), (12.35, 21), (12.35, 37.7),
            (12.1, 38), (11.35, 38), (11.15, 37.7), (11.15, 21), (10.3, 19.6),
            (10.3, 18.4), (11.15, 17), (11.15, 0.3), (11.35, 0),
        ), 0.34, 0.97), bore=10.3),
    "brass_pipe_nipple": Good("workshop_supplies", "workshop", 54,
        _skin("brass", (202, 156, 77), (
            (8, 0), (9.2, 0), *_threads(), (9.5, 50), (9.2, 50.8),
            (8, 50.8), (7.8, 50.5), (7.8, 0.3), (8, 0),
        ), 0.36, 0.94), bore=7.8),
    "alumina_wheel": Good("workshop_supplies", "workshop", 685,
        _skin("abrasive", (222, 218, 206), (
            (6.35, 0), (75.5, 0), (76.2, 0.7), (76.2, 9.5), (76.2, 18.3),
            (75.5, 19), (6.35, 19), (6.35, 0),
        ), 0.89), (
            Surface("blotter", Finish((47, 85, 117)), ((6.4, 18.9), (39, 18.9),
                (39, 19.2), (6.4, 19.2), (6.4, 18.9))),
            Surface("stripe", Finish((227, 159, 54)), ((33, 19.1), (35, 19.1),
                (35, 19.3), (33, 19.3), (33, 19.1))),
        ), bore=6.35),
    "jute_twine": Good("workshop_supplies", "workshop", 152,
        _skin("jute", (178, 145, 95), (
            (12, 2), (19, 0), (27, 2), (33, 8), (36, 17), (37, 32), (37, 54),
            (37, 76), (36, 91), (33, 101), (27, 107), (18, 109), (12, 106),
            (10, 102), (10, 8), (12, 2),
        ), 0.94), bore=10),

    "alseda_stool": Good("woven_seating", "home", 3580,
        _skin("fibre", (174, 133, 81), (
            (0, 12), (188, 12), (214, 0), (250, 0), (272, 7), (290, 23),
            (298, 43), (300, 80), (298, 116), (290, 138), (271, 154),
            (238, 160), (165, 159), (80, 157), (24, 154), (0, 147),
        ), 0.84)),
    "sandared_pouf": Good("woven_seating", "home", 2600,
        _skin("knit", (196, 172, 138), (
            (0, 5), (108, 5), (147, 0), (174, 7), (198, 21), (215, 46),
            (223, 79), (225, 129), (222, 194), (211, 236), (193, 261),
            (164, 276), (125, 281), (77, 280), (33, 277), (0, 269),
        ), 0.93)),
    "muskotblomma": Good("decorative_pottery", "home", 1210,
        _skin("clay", (190, 103, 65), (
            (0, 24), (53, 24), (57, 19), (62, 19), (64, 25), (80, 139),
            (85, 140), (86, 143), (88, 163), (87, 166), (80, 166), (78, 163),
            (56, 32), (0, 32),
        ), 0.86), (
            _skin("clay_saucer", (181, 93, 55), ((0, 0), (70, 0), (74, 2),
                (84, 25), (84, 29), (79, 29), (73, 19), (0, 19)), 0.84),
        ), vessel=(70, (32, 65, 54), (140, 81, 73), (166, 88, 78))),
    "pelarbjork_vase": Good("decorative_pottery", "home", 890,
        _skin("celadon", (121, 145, 129), (
            (0, 4), (43, 4), (45, 0), (51, 0), (53, 6), (55, 18), (62, 42),
            (68, 78), (69, 103), (67, 125), (60, 146), (49, 161), (38, 170),
            (33, 178), (32, 190), (33, 198), (28, 198), (27, 188), (29, 175),
            (34, 166), (47, 156), (56, 141), (63, 118), (63, 87), (57, 52),
            (47, 16), (0, 12),
        ), 0.22), vessel=(51, (14, 54, 42), (92, 69, 63), (143, 60, 55),
                          (175, 34, 28), (198, 33, 27))),

    "iron_plate_5lb": Good("fitness_accessories", "leisure", 2268,
        _skin("cast_iron", (58, 59, 61), (
            (26, 0), (97, 0), (98.5, 1.5), (98.5, 8), (98.5, 14),
            (97, 15.2), (89, 15.2), (87, 14), (86, 9), (85, 8),
            (39, 8), (37, 10), (37, 14), (36, 15.2), (26, 15.2),
            (25.5, 14), (25.5, 1), (26, 0),
        ), 0.61, 0.55), bore=25.5),
    "cork_yoga_wheel": Good("fitness_accessories", "leisure", 1280,
        _skin("cork", (193, 143, 89), (
            (157, 0), (163, 0), (165, 2), (165, 65), (165, 128), (163, 130),
            (157, 130), (157, 0),
        ), 0.8), (Surface("liner", _BLACK, ((144, 0), (158, 0), (158, 130),
            (144, 130), (142, 128), (142, 2), (144, 0))),), bore=142),
}
# fmt: on
