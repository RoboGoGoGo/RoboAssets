"""Full-scale rigid vehicles, facing -X. Mounting dimensions in millimetres."""

from dataclasses import replace

from . import construction as c
from .construction import Block as B
from .construction import rim, rod, row
from .displays import Display
from .model import Site


def _running_gear(x, length, width, wheel, tire, axles):
    blocks = [B(c.iron, length, width - 2 * tire, wheel * 0.62, x=x, z=wheel * 0.38)]
    for axle in axles:
        for s in (-1, 1):
            blocks.extend(
                (
                    rod(c.rubber, "y", tire, wheel, axle, s * (width - tire) / 2),
                    rod(c.steel, "y", 18, wheel * 0.56, axle, s * (width / 2 + 9), wheel * 0.22),
                    rod(c.iron, "y", 15, wheel * 0.24, axle, s * (width / 2 + 25.5), wheel * 0.38),
                )
            )
    return blocks


def _lights(stock, x, w, z, front):
    side = -1 if front else 1
    parts = [
        B(c.iron, 90, w, 118, x + side * 45, 0, z),
        *row(
            2,
            w * 0.72,
            B(c.white if front else c.red, 60, w * 0.195, 95, x + side * 30, 0, z + 140),
            "y",
        ),
        B(c.white, 12, 368, 80, x + side * 96, 0, z + 16),
    ]
    if front:
        parts.extend(row(3, 37, B(stock, 35, w * 0.41, 24, x - 17.5, 0, z + 176), "z"))
    return parts


def _cab(stock, x, w, d, z, h, panes):
    """Glazing and pillars. Keep the door handles inside the side mirror envelope."""
    length = (w - 88 * (panes + 1)) / panes
    return [
        B(stock, w, d, 70, x=x, z=z + h, name="roof"),
        *row(panes + 1, length + 88, B(stock, 88, d, h, x=x, z=z)),
        *row(panes, length + 88, B(c.glass, length, d - 42, h, x=x, z=z)),
        *row(2, w + 22, B(c.glass, 22, d - 90, h - 48, x=x, z=z + 24)),
        *row(2, d + 90, B(c.iron, 174, 90, 125, x=x - w / 2 + 87, z=z + 65), "y"),
    ]


def _cars():
    g = Display("passenger_vehicles", "street")
    for name, stock, overall, d, wheel, w, h, panes, kg in (
        ("city_hatchback", c.teal, 3650, 1680, 585, 2070, 480, 2, 1085),
        ("family_sedan", c.blue, 4730, 1830, 656, 2290, 470, 2, 1470),
        ("station_wagon", c.red, 4870, 1850, 661, 3040, 552, 3, 1690),
        ("sport_coupe", c.orange, 4320, 1800, 646, 1780, 383, 1, 1370),
        ("compact_crossover", c.white, 4450, 1840, 712, 2680, 566, 3, 1580),
        ("trail_suv", c.green, 4960, 1995, 785, 2850, 630, 3, 2290),
        ("passenger_minivan", c.mint, 5100, 1940, 700, 3350, 754, 3, 2050),
        ("airport_taxi", c.yellow, 4780, 1855, 668, 2390, 490, 2, 1640),
        ("crew_pickup", c.red, 5570, 2030, 790, 2260, 655, 2, 2410),
        ("work_pickup", c.white, 5420, 1970, 765, 1480, 620, 1, 2180),
    ):
        pickup = "pickup" in name
        x = -overall / 2 + (0.22 if pickup else 0.295) * overall + w / 2
        if x + w / 2 > overall / 2 - 180:
            x = overall / 2 - 180 - w / 2
        base = wheel + 322
        parts = _running_gear(0, overall, d, wheel, 218, (-overall * 0.304, overall * 0.304))
        parts.extend(
            (
                B(stock, overall, d, 322, z=wheel),
                *_lights(c.steel, -overall / 2, d, wheel, True),
                *_lights(c.iron, overall / 2, d, wheel, False),
                *_cab(stock, x, w, d - 110, base, h, panes),
            )
        )
        for y in (-d / 2 - 12, d / 2 + 12):
            parts.extend(
                row(min(panes, 2), w / panes, B(c.iron, 149, 24, 38, x=x + 155, y=y, z=base - 120))
            )
        roof = base + h + 70
        if name == "airport_taxi":
            parts.extend(
                [B(c.iron, 435, 800, 36, x=x, z=roof), B(c.white, 295, 658, 155, x=x, z=roof + 36)]
            )
        if name in ("station_wagon", "trail_suv", "compact_crossover"):
            parts.extend(row(2, d - 440, B(c.iron, w - 176, 75, 52, x=x, z=roof), "y"))
        if name == "trail_suv":
            parts.extend(
                [
                    B(c.iron, 144, d, 425, x=overall / 2 - 72, z=base),
                    rod(c.rubber, "x", 268, 750, x=overall / 2 + 134, z=base),
                ]
            )
        if pickup:
            start = x + w / 2 + 40
            parts.extend(
                rim(stock, overall / 2 - start, d, 417, 78, x=(overall / 2 + start) / 2, z=base)
            )
            parts.append(
                B(
                    c.iron,
                    overall / 2 - start - 156,
                    d - 156,
                    35,
                    x=(overall / 2 + start) / 2,
                    z=base,
                    name="floor",
                )
            )
        if name == "sport_coupe":
            parts.extend(
                [
                    *row(2, 1030, B(c.iron, 100, 58, 125, x=overall / 2 - 183, z=base), "y"),
                    B(stock, 260, 1480, 57, x=overall / 2 - 183, z=base + 125),
                ]
            )
        if name == "passenger_minivan":
            parts.extend(row(2, d - 74, B(c.iron, w * 0.48, 36, 45, x=x + 300, z=base + 40), "y"))
        g.product(
            name,
            kg * 1000,
            *parts,
            grip=next(i for i, p in enumerate(parts) if p.name == "roof"),
            target=("load", -1, (0, 0, 1)) if pickup else None,
        )
    return g.arrange()


# Cab length, axle stations relative to body center, empty mass in kg.
CHASSIS = {
    "cabover": (2050, c.teal, (-3270, 1250), 4020),
    "bonnet": (3190, c.red, (-4540, 1400), 4850),
    "tandem": (2310, c.yellow, (-3460, 335, 1560), 6550),
    "crew_cab": (3380, c.white, (-4740, 1230), 5380),
}


def _chassis(key):
    length, stock, axles, _ = CHASSIS[key]
    x = -2350 - length / 2
    front = -2350 - length
    parts = _running_gear((2250 + front) / 2, 2250 - front, 2320, 945, 313, axles)
    parts.extend(
        [
            B(stock, length, 2320, 720, x=x, z=945),
            B(c.iron, 100, 1550, 119, x=-2300, z=945),
            B(c.steel, 4500, 1850, 255, z=945, name="mount"),
            *row(2, 1650, B(c.iron, 4230, 120, 99, z=1200), "y"),
            *row(2, 4150, B(c.orange, 80, 1530, 99, z=1200)),
            *_lights(c.steel, front, 2320, 945, True),
            *_lights(c.iron, 2250, 1850, 945, False),
        ]
    )
    hood = 1160 if key == "bonnet" else 0
    parts.extend(
        _cab(stock, x + hood / 2, length - hood, 2240, 1665, 960, 2 if key == "crew_cab" else 1)
    )
    for s in (-1, 1):
        parts.extend(
            (
                B(c.steel, 640, 105, 100, x + hood / 2, s * 1212.5, 959),
                B(c.iron, 182, 35, 64, x + hood / 2, s * 1177.5, 1410),
            )
        )
    if key == "tandem":
        parts.extend(row(2, 1420, rod(c.orange, "z", 185, 166, x=x, z=2695), "y"))
    if key == "crew_cab":
        parts.append(B(c.iron, 1390, 2080, 85, x=x, z=2695))
    return parts


def _bodies():
    yield "flat_deck", 890, [B(c.wood, 4500, 2400, 55, name="floor")]
    yield (
        "drop_side",
        1280,
        [*rim(c.teal, 4500, 2400, 635, 80), B(c.steel, 4340, 2240, 25, name="floor")],
    )
    yield (
        "stake_bed",
        1420,
        [
            *row(2, 2280, B(c.wood, 4500, 120, 310), "y"),
            *(p for y in (-1140, 1140) for p in row(5, 1010, B(c.iron, 99, 116, 1010, y=y, z=310))),
        ],
    )
    yield (
        "freight_box",
        1810,
        [
            B(c.white, 4500, 2400, 2080),
            *row(2, 1150, B(c.steel, 35, 1120, 1990, x=2267.5, z=44), "y"),
            *row(2, 775, rod(c.iron, "z", 1750, 48, x=2309, z=150), "y"),
        ],
    )
    yield (
        "chilled_box",
        2290,
        [
            B(c.mint, 4500, 2400, 1990),
            B(c.white, 1300, 1840, 335, x=-1350, z=1990),
            *row(5, 55, B(c.iron, 20, 1350, 22, x=-2010, z=2145), "z"),
            B(c.steel, 44, 2280, 1860, x=2272, z=44),
        ],
    )
    yield (
        "parcel_body",
        1560,
        [
            B(c.white, 4500, 2330, 1930),
            *(
                b
                for y in (-1182, 1182)
                for b in row(3, 1450, B(c.blue, 1380, 34, 1630, y=y, z=125))
            ),
            B(c.iron, 35, 2240, 390, x=2267.5),
        ],
    )
    yield (
        "skip_body",
        1980,
        [
            *rim(c.orange, 4500, 2400, 1150, 138),
            *(b for y in (-1240, 1240) for b in row(5, 958, B(c.iron, 120, 80, 1080, y=y))),
        ],
    )
    yield (
        "water_body",
        2060,
        [
            *row(2, 2770, B(c.iron, 270, 1930, 250)),
            rod(c.steel, "x", 4280, 1810, z=250),
            *row(2, 1830, rod(c.teal, "z", 127, 505, z=2060)),
        ],
    )
    yield (
        "plant_carrier",
        1680,
        [
            B(c.iron, 4500, 2400, 95, name="floor"),
            *row(2, 1490, B(c.yellow, 125, 610, 1920, x=2170, z=95), "y"),
            *row(2, 2270, B(c.orange, 4100, 65, 115, z=95), "y"),
        ],
    )
    yield (
        "utility_body",
        1640,
        [
            *row(2, 1910, B(c.white, 4500, 490, 1000), "y"),
            *(b for y in (-1220, 1220) for b in row(4, 1090, B(c.steel, 990, 40, 834, y=y, z=76))),
            B(c.iron, 4500, 1420, 29, name="floor"),
        ],
    )
    yield (
        "bottle_rack",
        1370,
        [
            *row(4, 1460, B(c.iron, 72, 2400, 1880)),
            *(b for y in (-437, 437) for b in row(3, 1460, B(c.teal, 1388, 121, 1880, y=y))),
        ],
    )
    yield (
        "curtain_body",
        1750,
        [
            B(c.fabric, 4470, 2310, 2180),
            B(c.white, 4500, 2400, 80, z=2180),
            *(p for y in (-1171, 1171) for p in row(8, 585, B(c.iron, 61, 32, 545, y=y))),
        ],
    )


def _body(parts):
    return [
        *row(2, 1300, B(c.iron, 4000, 200, 130), "y"),
        B(c.steel, 4500, 2400, 120, z=130, name="deck"),
        *(replace(p, z=p.z + 250) for p in parts),
    ]


def _modules():
    chassis = Display("truck_chassis", "depot")
    bodies = Display("truck_bodies", "depot")
    for key, (_, _, _, kg) in CHASSIS.items():
        blocks = _chassis(key)
        i = next(i for i, p in enumerate(blocks) if p.name == "mount")
        chassis.product(
            key + "_chassis", kg * 1000, *blocks, grip=i, target=("mount", i, (0, 0, 1))
        )
    for name, kg, parts in _bodies():
        bodies.product(
            name + "_module", kg * 1000, *_body(parts), grip=2, target=("align", 2, (0, 0, -1))
        )
    return chassis.arrange(), bodies.arrange()


def _trucks(key):
    g = Display(key + "_fleet", "depot")
    cab = _chassis(key)
    for name, kg, parts in _bodies():
        blocks = [*cab, *(replace(b, z=b.z + 1200) for b in _body(parts))]
        g.add(
            key + "_" + name,
            (CHASSIS[key][-1] + kg) * 1000,
            None,
            *blocks,
            grip=next(i for i, p in enumerate(blocks) if p.name == "roof"),
            sites=(Site("deck", "deck", ("transport",), (0, 0, 1)),),
        )
    return g.arrange()


FLEETS = tuple(_trucks(k) for k in CHASSIS)
_KITS = {name: d for g in FLEETS for name, d in g.items.items()}


def _build(name, kit, finish):
    return _KITS[name].build(name, finish)


def kits(kit_type):
    for name, d in _KITS.items():
        cab = d.family.removesuffix("_fleet")
        body = name.removeprefix(cab + "_")
        yield (
            name,
            kit_type(
                d.family,
                d.environment,
                d.actions,
                (cab + "_chassis", body + "_module"),
                d.materials,
                _build,
            ),
        )


def _depot():
    g = Display("depot_vehicles", "depot")
    for key, w, d, diam, mast, reach, kg in (
        ("warehouse_forklift", 2050, 1120, 525, 2100, 1150, 3340),
        ("yard_forklift", 2930, 1600, 805, 3020, 1410, 5900),
        ("reach_truck", 1770, 1240, 396, 2390, 1080, 2820),
        ("pallet_stacker", 1200, 930, 285, 1910, 1110, 1180),
    ):
        x = -w / 2
        parts = _running_gear(0, w, d, diam, diam * 0.27, (-0.29 * w, 0.29 * w))
        parts.extend(
            [
                B(c.yellow, w, d, 392, z=diam),
                B(c.iron, 135, d - 126, 525, x - 67.5, 0, 96),
                *row(2, d - 265, B(c.iron, 112, 85, mast - 621, x - 56, 0, 621), "y"),
                B(c.iron, 114, d - 179, 94, x - 57, 0, mast),
                *row(2, 552, B(c.steel, 90, 116, 502, x - 180, 0, 72), "y"),
                *row(2, 552, B(c.steel, reach, 116, 54, x - 225 - reach / 2, 0, 72), "y"),
            ]
        )
        if key == "pallet_stacker":
            parts.extend(
                [
                    B(c.teal, w * 0.55, d - 30, 521, x=140, z=diam + 392),
                    rod(c.iron, "z", 354, 75, x=225, z=diam + 913),
                    rod(c.rubber, "y", 620, 80, x=225, z=diam + 1267),
                ]
            )
        else:
            z = diam + 392
            parts.extend(
                [
                    B(c.iron, 510, 535, 234, z=z),
                    B(c.rubber, 456, 574, 100, z=z + 234),
                    B(c.rubber, 97, 575, 432, x=273, z=z + 334),
                    *c.feet(c.iron, w * 0.64, d - 72, 1220, 65, z=z),
                    B(c.yellow, w * 0.74, d, 85, z=z + 1220),
                ]
            )
            if key == "yard_forklift":
                parts.append(rod(c.orange, "z", 165, 142, x=510, z=z + 1305))
            if key == "reach_truck":
                parts.extend(row(2, 500, B(c.teal, 63, 90, 1100, x=-w * 0.4, z=z), "y"))
        g.product(key, kg * 1000, *parts, grip=13)
    for key, length, width, wheel, kg in (
        ("airport_tug", 2300, 1320, 460, 2210),
        ("utility_cart", 3140, 1540, 570, 830),
        ("baggage_dolly", 2730, 1450, 390, 610),
        ("platform_cart", 3300, 1610, 440, 912),
    ):
        parts = _running_gear(0, length, width, wheel, 150, (-length * 0.31, length * 0.31))
        z = wheel + 152
        parts.append(B(c.teal, length, width, 152, z=wheel, name="platform"))
        if key == "baggage_dolly":
            parts.extend(
                [
                    *row(2, length - 60, B(c.iron, 60, width, 676, z=z)),
                    B(c.steel, 760, 105, 82, x=-length / 2 - 380, z=wheel + 24),
                ]
            )
        elif key == "platform_cart":
            parts.extend(rim(c.wood, length, width, 294, 45, z=z))
            parts.extend(row(4, 850, B(c.iron, 90, 160, 410, y=-width / 2 + 80, z=z + 294)))
        else:
            x = 315 - length / 2
            parts.extend(
                [
                    B(c.iron, 348, width, 716, x=x, z=z),
                    B(c.rubber, 389, width - 214, 396, x=x + 613, z=z),
                    B(c.rubber, 113, width - 214, 436, x=x + 748, z=z + 396),
                ]
            )
            if key == "utility_cart":
                parts.extend(rim(c.iron, 1420, width, 362, 49, x=length / 2 - 710, z=z))
                parts.extend(row(2, width - 120, B(c.iron, 87, 60, 620, x=x, z=z + 716), "y"))
                parts.append(B(c.white, 1640, width, 75, x=x + 450, z=z + 1336))
            else:
                parts.append(B(c.yellow, 768, width, 394, x=length / 2 - 384, z=z))
        g.product(key, kg * 1000, *parts, grip=13)
    return g.arrange()


def _transit():
    g = Display("public_transport", "street")
    for name, overall, d, h, n, stock, kg in (
        ("city_bus", 11700, 2490, 3100, 9, c.teal, 12600),
        ("airport_shuttle", 6570, 2160, 2680, 5, c.white, 4040),
        ("intercity_coach", 12900, 2520, 3560, 10, c.blue, 14400),
        ("school_bus", 9960, 2450, 3200, 9, c.yellow, 10100),
        ("cargo_van", 5910, 2050, 2680, 2, c.white, 2350),
        ("parcel_van", 7090, 2240, 3010, 2, c.orange, 3270),
        ("ambulance_van", 6490, 2260, 2870, 2, c.white, 3700),
        ("community_minibus", 7480, 2270, 2980, 6, c.mint, 5350),
    ):
        van = n == 2
        wheel = 766 if overall < 8000 else 960
        z = h - 1240
        axles = [-0.305 * overall, 0.306 * overall]
        if name == "intercity_coach":
            axles.append(0.306 * overall - 1260)
        parts = _running_gear(0, overall, d, wheel, 261, axles)
        parts.extend(
            [
                B(stock, overall, d, z - wheel, z=wheel),
                *_lights(c.steel, -overall / 2, d, wheel, True),
                *_lights(c.iron, overall / 2, d, wheel, False),
            ]
        )
        hood = 1170 if name == "school_bus" else (720 if van else 80)
        length = 2010 if van else overall - hood - 65
        x = -overall / 2 + hood + length / 2
        parts.extend(_cab(stock, x, length, d - 110, z, 1170, n))
        if van:
            span = overall - hood - length - 40
            parts.append(B(stock, span, d, 1240, x=overall / 2 - span / 2, z=z))
            parts.extend(
                row(
                    2,
                    d / 2,
                    B(c.steel, 24, d / 2 - 54, h - wheel - 292, x=overall / 2 + 12, z=wheel + 259),
                    "y",
                )
            )
            if name == "ambulance_van":
                parts.extend(
                    [
                        B(c.blue, 540, 1710, 175, x=x, z=h),
                        *row(2, d + 16, B(c.red, overall, 16, 130, z=wheel + 274), "y"),
                    ]
                )
            if name == "parcel_van":
                parts.append(
                    B(
                        c.iron,
                        span - 200,
                        55,
                        102,
                        x=overall / 2 - span / 2,
                        y=-d / 2 - 27.5,
                        z=z + 42,
                    )
                )
        else:
            parts.extend(
                [
                    B(c.iron, 30, d - 340, 215, x=x - length / 2 - 37, z=h - 302),
                    B(c.white, 2270, d * 0.6, 194, z=h),
                ]
            )
            for door in (
                [-overall * 0.31, overall * 0.19] if name == "city_bus" else [-overall * 0.25]
            ):
                parts.extend(
                    row(
                        2,
                        462,
                        B(c.iron, 446, 24, z - wheel - 55, x=door, y=-d / 2 - 12, z=wheel + 22),
                    )
                )
        g.product(
            name, kg * 1000, *parts, grip=next(i for i, p in enumerate(parts) if p.name == "roof")
        )
    return g.arrange()


GROUPS = (_cars(), *_modules(), _depot(), _transit())
