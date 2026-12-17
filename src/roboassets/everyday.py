"""Everyday collections. Local bottom centers and parts in mm, mass estimates in grams."""

from dataclasses import replace

from . import construction as c
from .construction import Block, Design, Stock, rim, row
from .model import Finish, Site

_GRAPHITE = Stock("polymer", Finish((46, 50, 60), 0.53), 0.53)
_SCREEN = Stock("glass", Finish((26, 44, 53), 0.14), 0.31)
_PAPER = Stock("paper", Finish((246, 241, 222), 0.82), 0.51)
_KRAFT = Stock("paper", Finish((188, 139, 84), 0.83), 0.56)
_DENIM = Stock("textile", Finish((52, 78, 108), 0.89), 0.71)
_GRIP = ("grasp", "lift")
_TOP = (0, 0, 1)


def _tray(stock, w, d, h, t):
    return (Block(stock, w, d, t, name="floor"), *rim(stock, w, d, h - t, t, z=t))


class _Collection:
    def __init__(self, family, environment):
        self.family = family
        self.environment = environment
        self.items = {}
        self.layout = {}

    def add(self, name, grams, center, *members, grip=0, sites=()):
        if name in self.items:
            raise ValueError(f"Duplicate product {name}")
        parts = list(members)
        part = parts[grip]
        if not part.name:
            part = parts[grip] = replace(part, name="grip")
        sites = (Site("grip", part.name, _GRIP), *sites)
        actions = tuple(dict.fromkeys(a for site in sites for a in site.actions))
        self.items[name] = Design(
            self.family, self.environment, actions, grams, tuple(parts), (), None, sites
        )
        self.layout[name] = center


def _entryway():
    group = _Collection("entryway", "hallway")
    add = group.add
    add(
        "valet_tray",
        385,
        (0, 0, 0),
        *_tray(c.wood, 308, 208, 32, 6),
        Block(c.wood, 5, 196, 22, x=-10, z=6, name="spine"),
        Block(c.wood, 155.5, 5, 22, x=70.25, z=6),
        grip=1,
        sites=(Site("wallet", "floor", ("store",), (-0.52, 0, 1)),),
    )
    add(
        "bifold_wallet",
        96,
        (-80, 0, 6),
        Block(c.leather, 112, 88, 6),
        Block(c.fabric, 102, 80, 6, z=6),
        Block(c.leather, 112, 88, 5, z=12),
        Block(c.leather, 5, 88, 6, x=-53.5, z=6),
        Block(c.brass, 18, 7, 1, x=32, y=-30, z=17),
    )
    add(
        "access_badge",
        15,
        (71, 50, 6),
        Block(c.blue, 92, 61, 3),
        Block(_PAPER, 84, 53, 1, z=3),
        Block(c.teal, 18, 22, 1, x=-27, z=4),
        *row(3, 6, Block(_GRAPHITE, 37, 2, 1, x=9, z=4), "y"),
        Block(c.steel, 16, 10, 3, y=35.5),
    )
    add(
        "car_key_fob",
        42,
        (100, -50, 6),
        Block(_GRAPHITE, 36, 66, 14),
        Block(c.steel, 38, 68, 3, z=14),
        Block(c.rubber, 34, 64, 2, z=17),
        *row(2, 16, Block(c.white, 18, 10, 2, y=8, z=19), "y"),
        Block(c.red, 13, 5, 2, y=-18, z=19),
        *rim(c.steel, 24, 15, 4, 3, y=-40.5, z=6),
    )
    add(
        "earbud_case",
        52,
        (32, -50, 6),
        Block(c.white, 57, 42, 15),
        Block(_GRAPHITE, 56, 41, 1, z=15),
        Block(c.white, 57, 42, 8, z=16),
        Block(c.mint, 8, 2, 2, y=-22, z=10),
    )
    add(
        "mail_envelope",
        24,
        (0, 177, 0),
        Block(_PAPER, 220, 110, 3),
        Block(c.red, 22, 25, 1, x=86, y=32, z=3),
        Block(c.blue, 45, 5, 1, x=-76, y=35, z=3),
        *row(3, 7, Block(_GRAPHITE, 78, 2, 1, x=12, y=-6, z=3), "y"),
    )
    return group


def _media():
    group = _Collection("home_media", "living_room")
    add = group.add
    # Three channels with 56 mm internal width and open ends above the low front lip.
    add(
        "remote_caddy",
        330,
        (-130, 0, 0),
        *_tray(c.wood, 188, 224, 24, 5),
        *row(2, 61, Block(c.wood, 5, 214, 19, z=5)),
        grip=1,
        sites=tuple(
            Site(name, "floor", ("store",), (x / 94, 0, 1))
            for name, x in (("left", -61), ("middle", 0), ("right", 61))
        ),
    )
    add(
        "television_remote",
        146,
        (-191, 0, 5),
        Block(_GRAPHITE, 48, 194, 17),
        Block(c.red, 11, 11, 3, x=-13, y=82, z=17, round_axis="z"),
        *(
            button
            for y in (61, 46, 31, 16)
            for button in row(3, 13, Block(c.white, 9, 7, 2, y=y, z=17))
        ),
        *rim(c.rubber, 34, 32, 3, 7, y=-16, z=17),
        Block(c.teal, 16, 14, 3, y=-16, z=17),
        *row(2, 24, Block(c.rubber, 11, 36, 3, y=-61, z=17)),
    )
    add(
        "climate_remote",
        105,
        (-130, 0, 5),
        Block(c.white, 50, 150, 18),
        Block(_SCREEN, 42, 47, 2, y=43, z=18),
        Block(c.orange, 17, 10, 4, y=4, z=18),
        *row(2, 22, Block(c.mint, 16, 26, 3, y=-21, z=18)),
        *row(3, 13, Block(c.blue, 8, 6, 2, y=-53, z=18)),
    )
    add(
        "streaming_remote",
        76,
        (-69, 0, 5),
        Block(_GRAPHITE, 39, 124, 15),
        Block(c.rubber, 31, 31, 3, y=32, z=15, round_axis="z"),
        Block(c.white, 15, 15, 2, y=32, z=18, round_axis="z"),
        *row(3, 11, Block(c.rubber, 8, 8, 3, z=15, round_axis="z")),
        Block(c.purple, 26, 11, 2, y=-24, z=15),
        Block(c.red, 26, 11, 2, y=-40, z=15),
    )
    add(
        "tablet_stand",
        315,
        (115, 0, 0),
        Block(_GRAPHITE, 186, 104, 9, name="base"),
        Block(c.steel, 156, 8, 85, y=14, z=9),
        *row(2, 120, Block(c.rubber, 25, 9, 18, y=-14, z=9)),
        grip=1,
        sites=(Site("slot", "base", ("dock",), _TOP),),
    )
    add(
        "reading_tablet",
        420,
        (115, 0, 9),
        Block(_GRAPHITE, 164, 9, 238),
        Block(_SCREEN, 150, 1, 215, y=-5, z=12),
        Block(c.steel, 32, 1, 4, y=-5, z=4),
        Block(c.blue, 4, 1, 4, y=-5, z=230),
    )
    return group


def _bath():
    group = _Collection("oral_care", "bathroom")
    add = group.add
    add(
        "toothbrush_dock",
        145,
        (-130, 0, 0),
        *_tray(c.white, 68, 68, 24, 6),
        *rim(c.mint, 46, 46, 13, 5, z=6),
        grip=1,
        sites=(Site("socket", "floor", ("dock",), _TOP),),
    )
    add(
        "electric_toothbrush",
        125,
        (-130, 0, 6),
        Block(c.white, 29, 29, 133, round_axis="z"),
        Block(c.teal, 30, 30, 8, z=133, round_axis="z"),
        Block(c.white, 11, 11, 58, z=141, round_axis="z"),
        Block(c.blue, 15, 9, 25, z=199),
        *row(4, 6, Block(c.mint, 13, 9, 4, y=-9, z=210), "z"),
        Block(c.teal, 10, 3, 15, y=-16, z=88),
    )
    add(
        "toothpaste_tube",
        154,
        (-43, 0, 0),
        Block(c.white, 34, 34, 24, round_axis="z"),
        Block(c.teal, 32, 32, 9, z=24),
        Block(c.white, 52, 36, 112, z=33),
        Block(c.blue, 40, 2, 58, y=-19, z=63),
        Block(c.mint, 54, 15, 19, z=145),
        Block(c.white, 60, 6, 7, z=164),
        grip=2,
    )
    add(
        "floss_dispenser",
        29,
        (25, -4, 0),
        Block(c.mint, 47, 26, 40),
        Block(c.white, 47, 26, 12, z=40),
        Block(c.teal, 18, 3, 7, y=-14.5, z=35),
    )
    add(
        "rinse_tumbler",
        105,
        (112, 0, 0),
        *_tray(c.teal, 74, 74, 92, 4),
        *rim(c.mint, 74, 74, 6, 4, z=92),
        grip=1,
        sites=(Site("inside", "floor", ("fill",), _TOP),),
    )
    add(
        "interdental_brush",
        9,
        (112, 0, 4),
        Block(c.mint, 13, 13, 76),
        Block(c.steel, 3, 3, 36, z=76),
        *row(5, 4, Block(c.white, 10, 10, 2, z=92), "z"),
    )
    return group


def _writing():
    group = _Collection("writing_supplies", "office")
    add = group.add
    add(
        "stationery_tray",
        190,
        (0, 0, 0),
        *_tray(c.teal, 248, 205, 20, 5),
        Block(c.teal, 5, 195, 15, x=-9, z=5),
        *row(2, 33, Block(c.teal, 4, 195, 15, x=-65, z=5)),
        Block(c.teal, 125.5, 5, 15, x=56.25, y=-9, z=5),
        grip=1,
        sites=(Site("pad", "floor", ("sort",), (56 / 124, 44 / 102.5, 1)),),
    )
    add(
        "graphite_pencil",
        8,
        (-100, 0, 5),
        Block(c.yellow, 8, 148, 8, round_axis="y"),
        Block(c.wood, 6, 10, 6, y=79, z=1),
        Block(_GRAPHITE, 3, 5, 3, y=86.5, z=2.5),
        Block(c.steel, 9, 10, 9, y=-79),
        Block(c.red, 8, 7, 8, y=-87.5),
    )
    add(
        "click_pen",
        16,
        (-65, 0, 5),
        Block(c.blue, 10, 95, 10),
        Block(c.rubber, 11, 34, 11, y=64.5),
        Block(c.steel, 6, 9, 6, y=86, z=2),
        Block(c.steel, 6, 8, 6, y=-51.5, z=2),
        Block(c.steel, 4, 35, 2, y=-26, z=10),
    )
    add(
        "chisel_marker",
        28,
        (-30, 0, 5),
        Block(c.yellow, 21, 106, 15),
        Block(_GRAPHITE, 23, 32, 17, y=69),
        Block(_GRAPHITE, 22, 6, 16, y=-56),
        Block(c.white, 14, 51, 1, z=15),
    )
    add(
        "sleeved_eraser",
        24,
        (55, -51, 5),
        Block(c.white, 61, 22, 12),
        *row(2, 23, Block(c.blue, 34, 1, 13, x=-5), "y"),
        Block(c.blue, 34, 22, 1, x=-5, z=12),
    )
    add(
        "sticky_notes",
        68,
        (56, 45, 5),
        Block(_KRAFT, 76, 76, 2),
        Block(c.yellow, 76, 76, 12, z=2),
        Block(c.mint, 76, 14, 1, y=31, z=14),
    )
    return group


def _workbench():
    group = _Collection("cordless_tools", "workshop")
    add = group.add
    add(
        "battery_charger",
        420,
        (-166, 12, 0),
        Block(_GRAPHITE, 118, 148, 28, name="base"),
        *rim(c.rubber, 86, 110, 12, 5, z=28),
        *row(6, 12, Block(c.rubber, 6, 12, 4, y=64, z=28)),
        Block(c.green, 23, 6, 2, y=-64, z=28),
        sites=(Site("bay", "base", ("dock",), _TOP),),
    )
    add(
        "tool_battery",
        510,
        (-166, 12, 28),
        Block(_GRAPHITE, 70, 94, 42),
        Block(c.orange, 74, 98, 10, z=42),
        *row(2, 54, Block(c.rubber, 8, 82, 7, z=52)),
        *row(4, 8, Block(c.brass, 4, 22, 4, y=22, z=52)),
        Block(c.rubber, 32, 12, 5, y=-31, z=52),
    )
    add(
        "cordless_drill",
        1280,
        (-38, 42, 0),
        Block(_GRAPHITE, 76, 98, 39),
        Block(c.orange, 72, 88, 14, z=39),
        Block(c.rubber, 38, 43, 100, y=12, z=53, name="handle"),
        Block(c.orange, 62, 110, 62, y=8, z=153, round_axis="y"),
        Block(c.rubber, 60, 14, 60, y=70, z=154, round_axis="y"),
        Block(_GRAPHITE, 48, 30, 48, y=-62, z=160, round_axis="y"),
        Block(c.steel, 28, 24, 28, y=-89, z=170, round_axis="y", name="chuck"),
        Block(_GRAPHITE, 22, 15, 19, y=-17, z=132),
        grip=2,
        sites=(Site("chuck", "chuck", ("align",), (0, -1, 0)),),
    )
    add(
        "work_light",
        625,
        (77, 18, 0),
        Block(_GRAPHITE, 98, 82, 29),
        *row(2, 84, Block(c.orange, 10, 42, 111, z=29)),
        Block(_GRAPHITE, 74, 35, 84, z=56),
        Block(c.white, 64, 4, 74, y=-19.5, z=61),
        *row(3, 19, Block(c.yellow, 9, 1, 9, y=-22, z=94)),
        Block(c.orange, 98, 22, 12, z=140),
        grip=-1,
    )
    add(
        "driver_bit_rack",
        115,
        (192, 0, 0),
        Block(c.orange, 88, 82, 17),
        *row(5, 16, Block(_GRAPHITE, 12, 29, 10, y=10, z=17)),
        *(
            Block(c.steel, 7, 7, h, x=16 * (i - 2), y=10, z=27)
            for i, h in enumerate((18, 23, 28, 33, 38))
        ),
        Block(c.rubber, 76, 10, 4, y=-23, z=17),
    )
    add(
        "flathead_driver",
        99,
        (191, 92, 0),
        Block(c.rubber, 93, 26, 26, round_axis="x"),
        Block(c.orange, 12, 29, 29, x=-52.5, round_axis="x"),
        Block(c.steel, 85, 7, 7, x=-101, z=10),
        Block(c.steel, 14, 11, 3, x=-150.5, z=12, name="blade"),
        *row(4, 16, Block(c.orange, 4, 16, 2, z=26)),
        sites=(Site("blade", "blade", ("align",), (-1, 0, 0)),),
    )
    return group


def _laundry():
    group = _Collection("laundry_day", "laundry")
    add = group.add
    add(
        "laundry_basket",
        790,
        (-115, 0, 0),
        Block(c.mint, 400, 290, 8, name="floor"),
        *row(2, 392, Block(c.mint, 8, 290, 170, z=8)),
        *(b for y in (-141, 141) for b in row(13, 31, Block(c.mint, 12, 8, 170, y=y, z=8))),
        *rim(c.teal, 410, 300, 16, 13, z=178),
        *row(2, 428, Block(c.teal, 18, 112, 16, z=178)),
        grip=-1,
        sites=(Site("inside", "floor", ("fill",), _TOP),),
    )
    add(
        "folded_jeans",
        580,
        (-115, 0, 8),
        Block(_DENIM, 286, 215, 32),
        Block(_DENIM, 280, 195, 26, y=5, z=32),
        Block(_DENIM, 276, 30, 6, y=86, z=58),
        Block(c.leather, 55, 24, 2, x=85, y=86, z=64),
        *row(2, 137, Block(_DENIM, 98, 80, 6, y=13, z=58)),
    )
    add(
        "folded_tee",
        182,
        (-115, -12, 72),
        Block(c.linen, 240, 154, 20),
        Block(c.linen, 236, 150, 9, z=20),
        Block(c.fabric, 84, 25, 3, y=60, z=29),
        Block(c.linen, 62, 12, 2, y=64, z=32),
    )
    add(
        "detergent_carton",
        1100,
        (180, 0, 0),
        Block(c.blue, 140, 90, 196),
        Block(c.white, 140, 90, 22, z=196),
        Block(c.orange, 90, 3, 72, y=-46.5, z=65),
        Block(c.white, 90, 3, 12, y=-46.5, z=144),
        *row(2, 72, Block(c.blue, 6, 16, 25, z=218)),
        Block(c.blue, 78, 16, 7, z=243),
        grip=-1,
    )
    add(
        "stain_remover",
        430,
        (320, 0, 0),
        Block(c.white, 74, 61, 128),
        Block(c.blue, 62, 53, 19, z=128),
        Block(c.white, 32, 32, 51, z=147, round_axis="z"),
        Block(c.orange, 38, 88, 27, y=-8, z=198),
        Block(c.blue, 20, 15, 19, y=-59.5, z=202),
        Block(c.orange, 16, 8, 30, y=-34, z=168),
        grip=2,
    )
    add(
        "laundry_pod_tub",
        480,
        (204, 140, 0),
        Block(c.teal, 158, 116, 102),
        Block(c.orange, 164, 122, 14, z=102),
        Block(c.white, 82, 3, 51, y=-59.5, z=25),
        Block(c.teal, 60, 28, 5, z=116),
    )
    return group


def _playroom():
    group = _Collection("wooden_railway", "playroom")
    add = group.add
    add(
        "rail_tunnel",
        440,
        (0, 0, 0),
        *row(2, 110, Block(c.wood, 20, 110, 112)),
        Block(c.red, 144, 120, 18, z=112),
        Block(c.wood, 112, 108, 15, z=130, name="roof"),
        grip=2,
        sites=(Site("portal", "roof", ("align",), (0, -1, -1)),),
    )

    def wheels(stock):
        return tuple(
            Block(stock, 12, 28, 28, x=x, y=y, round_axis="x") for x in (-33, 33) for y in (-37, 37)
        )

    add(
        "steam_engine",
        185,
        (0, 0, 0),
        Block(c.wood, 54, 116, 16, z=15),
        *wheels(_GRAPHITE),
        Block(c.green, 54, 48, 48, y=34, z=31),
        Block(c.red, 64, 54, 9, y=34, z=79),
        Block(c.blue, 46, 68, 46, y=-24, z=31, round_axis="y"),
        Block(_GRAPHITE, 20, 20, 15, y=-39, z=77, round_axis="z"),
        grip=5,
    )
    add(
        "cargo_wagon",
        118,
        (0, -145, 0),
        Block(c.wood, 54, 116, 17, z=15, name="floor"),
        *wheels(c.red),
        *rim(c.blue, 68, 116, 31, 5, z=32),
        grip=5,
        sites=(Site("load", "floor", ("store",), _TOP),),
    )
    add(
        "toy_cargo",
        59,
        (0, -145, 32),
        Block(c.yellow, 48, 90, 44),
        *row(2, 54, Block(c.orange, 48, 9, 4, z=44), "y"),
    )
    add(
        "passenger_car",
        170,
        (0, 145, 0),
        Block(c.wood, 54, 116, 16, z=15),
        *wheels(_GRAPHITE),
        Block(c.red, 58, 114, 22, z=31),
        *row(4, 35, Block(c.red, 58, 9, 27, z=53), "y"),
        Block(c.yellow, 64, 120, 12, z=80),
        grip=-1,
    )
    add(
        "station_platform",
        320,
        (138, 0, 0),
        Block(c.wood, 90, 264, 20),
        *row(2, 174, Block(c.teal, 12, 12, 92, z=20), "y"),
        Block(c.teal, 94, 248, 10, z=112),
        *row(2, 58, Block(c.red, 34, 8, 19, z=20), "y"),
        Block(c.red, 34, 84, 7, z=39),
        grip=3,
    )
    return group


def _pets():
    group = _Collection("pet_supplies", "utility_room")
    add = group.add
    add(
        "feeding_mat",
        255,
        (-88, -85, 0),
        Block(c.rubber, 430, 212, 4, name="mat"),
        *rim(c.teal, 430, 212, 5, 5, z=4),
        grip=1,
        sites=(
            Site("left", "mat", ("place",), (-0.5, 0, 1)),
            Site("right", "mat", ("place",), (0.5, 0, 1)),
        ),
    )
    add(
        "slow_feeder",
        199,
        (-195.5, -85, 4),
        *_tray(c.mint, 162, 162, 43, 6),
        *row(3, 49, Block(c.mint, 12, 90, 29, z=6)),
        *row(2, 49, Block(c.mint, 20, 20, 28, y=47, z=6)),
        grip=1,
        sites=(Site("well", "floor", ("fill",), (0, -0.75, 1)),),
    )
    add(
        "water_dish",
        425,
        (19.5, -85, 4),
        *_tray(c.porcelain, 148, 148, 62, 7),
        *rim(c.blue, 148, 148, 5, 7, z=62),
        grip=1,
        sites=(Site("well", "floor", ("fill",), _TOP),),
    )
    add(
        "kibble_bin",
        640,
        (243, 0, 0),
        *_tray(c.white, 184, 216, 256, 7),
        *rim(c.teal, 190, 222, 18, 10, z=256),
        Block(c.teal, 65, 8, 25, y=-112, z=191),
        grip=-1,
        sites=(Site("inside", "floor", ("fill",), _TOP),),
    )
    add(
        "kibble_scoop",
        76,
        (-190, 155, 0),
        *_tray(c.orange, 82, 106, 42, 4),
        Block(c.white, 25, 124, 11, y=-115, z=28, name="handle"),
        grip=-1,
        sites=(Site("inside", "floor", ("scoop",), _TOP),),
    )
    add(
        "chew_bone",
        156,
        (-25, 88, 0),
        Block(c.rubber, 149, 26, 24, z=6),
        *(
            Block(c.red, 32, 32, 36, x=x, y=y, round_axis="z")
            for x in (-90.5, 90.5)
            for y in (-16, 16)
        ),
    )
    return group


COLLECTIONS = (
    _entryway(),
    _media(),
    _bath(),
    _writing(),
    _workbench(),
    _laundry(),
    _playroom(),
    _pets(),
)
