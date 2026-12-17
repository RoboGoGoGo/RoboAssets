"""Commercial kitchen equipment, removable pan inserts and service accessories."""

from . import construction as c
from .construction import Block as B
from .construction import feet, rim, rod, row
from .displays import Display

# Outer lip widths and depths. A full well can also carry two half pans on a bridge.
PANS = {
    "full": (530, 325),
    "half": (265, 325),
    "third": (176, 325),
    "quarter": (265, 162),
    "sixth": (176, 162),
    "ninth": (176, 108),
}


def _pans():
    g = Display("buffet_pans", "kitchen")
    for size, (w, d) in PANS.items():
        h = 95 if d > 200 else 62
        g.product(
            size + "_hotel_pan",
            int(0.0028 * (w * d + 2 * h * (w + d))),
            B(c.steel, w - 20, d - 20, 3, name="floor"),
            *rim(c.steel, w - 20, d - 20, h - 3, 3, z=3),
            *rim(c.steel, w, d, 4, 13, z=h),
            grip=5,
            target=("fill", 0, (0, 0, 1)),
        )
        g.product(
            size + "_pan_cover",
            int(0.003 * w * d + 65),
            B(c.steel, w, d, 4),
            *row(2, 74, B(c.iron, 9, 18, 24, z=4)),
            B(c.iron, 83, 18, 10, z=28),
            grip=3,
        )
    return g.arrange()


def _service():
    g = Display("buffet_service", "kitchen")
    g.product(
        "carving_platter",
        1800,
        B(c.porcelain, 455, 275, 14, name="plate"),
        *rim(c.porcelain, 455, 275, 14, 16, z=14),
        *row(10, 38, B(c.porcelain, 7, 198, 6, z=14)),
        target=("serve", 0, (0, 0, 1)),
    )
    g.product(
        "pan_drain_rack",
        680,
        *feet(c.steel, 500, 295, 22, 12),
        *row(2, 278, B(c.steel, 500, 14, 8, z=22), "y"),
        *row(18, 28, B(c.steel, 10, 292, 7, z=30)),
    )
    g.product(
        "steam_table_bridge",
        220,
        B(c.steel, 18, 325, 4, z=12),
        *row(2, 307, B(c.steel, 16, 5, 12), "y"),
    )
    g.product(
        "buffet_pan_stand",
        3800,
        *feet(c.iron, 536, 331, 160, 8),
        *rim(c.steel, 536, 331, 12, 10, z=160),
        B(c.iron, 520, 315, 8, z=22),
        *row(2, 250, rod(c.steel, "z", 16, 106, z=30)),
    )
    g.product(
        "chafing_fuel_tin",
        235,
        rod(c.steel, "z", 53, 91),
        rod(c.brass, "z", 6, 84, z=53),
        rod(c.iron, "z", 5, 58, z=59),
    )
    g.product(
        "buffet_label",
        120,
        B(c.steel, 105, 65, 5),
        B(c.iron, 102, 7, 55, z=5),
        B(c.white, 98, 3, 50, y=-5, z=8),
        *row(2, 10, B(c.iron, 65, 2, 3, y=-7.5, z=32), "z"),
    )
    g.product(
        "menu_rail",
        820,
        B(c.wood, 480, 106, 18),
        *row(2, 18, B(c.brass, 448, 6, 28, z=18), "y"),
        *row(3, 146, B(c.white, 129, 8, 125, z=18)),
    )
    g.product(
        "plate_stacker",
        3200,
        B(c.iron, 322, 322, 21),
        *feet(c.steel, 308, 308, 382, 14, 21),
        rod(c.white, "z", 20, 275, z=21),
    )
    g.product(
        "bread_board",
        1380,
        B(c.wood, 420, 260, 16),
        *rim(c.wood, 420, 260, 18, 14, z=16),
        *row(13, 29, B(c.wood, 19, 231, 10, z=19)),
        *row(2, 204, B(c.wood, 385, 12, 3, z=16), "y"),
    )
    g.product(
        "flatware_bin",
        1770,
        B(c.steel, 480, 320, 6),
        *rim(c.steel, 480, 320, 85, 5, z=6),
        *row(3, 117.5, B(c.steel, 6, 310, 80, z=6)),
    )
    g.product(
        "napkin_dispenser",
        810,
        B(c.iron, 202, 146, 16),
        *row(2, 196, B(c.steel, 6, 146, 106, z=16)),
        *row(2, 140, B(c.steel, 190, 6, 58, z=16), "y"),
        B(c.white, 185, 130, 92, z=16),
        *row(2, 104, B(c.steel, 202, 42, 6, z=122), "y"),
    )
    g.product(
        "condiment_pump",
        750,
        rod(c.red, "z", 216, 108),
        rod(c.white, "z", 18, 102, z=216),
        rod(c.steel, "z", 60, 15, z=234),
        B(c.white, 28, 133, 24, y=-48, z=294, name="plunger"),
        rod(c.white, "z", 21, 15, y=-105, z=273),
        target=("press", 3, (0, 0, 1)),
    )
    return g.arrange()


def _counters():
    designs = {}
    add = c.register(designs, "kitchen", "kitchen_line")
    for kind, w in (
        ("prep", 1200),
        ("pass", 1500),
        ("dish_return", 920),
        ("hot_well", 1200),
        ("pastry", 1300),
        ("griddle", 920),
        ("fryer", 700),
        ("range", 900),
        ("wash", 1300),
        ("coffee", 860),
    ):
        parts = [
            *feet(c.steel, w - 60, 610, 785, 50),
            B(c.steel, w - 160, 600, 30, z=185),
            B(c.steel, w, 700, 60, z=785),
            B(c.iron, w - 20, 14, 44, y=-357, z=795),
        ]
        if kind in ("griddle", "range", "fryer", "hot_well"):
            parts.extend(row(4, 130, rod(c.red, "y", 30, 40, y=-379, z=798)))
            parts.append(B(c.steel, w, 35, 206, y=332.5, z=845))
        if kind == "hot_well":
            # Dual 516 x 311 clear wells, tops at 960.
            for x in (-280, 280):
                parts.extend(rim(c.steel, 548, 343, 115, 16, x=x, z=845))
            parts.append(B(c.steel, w, 115, 115, y=-235, z=845, name="top"))
        elif kind == "wash":
            for x in (-310, 310):
                parts.extend(rim(c.steel, 590, 490, 210, 26, x=x, z=845))
                parts.append(rod(c.iron, "z", 5, 70, x=x, z=845))
            parts.extend(
                [
                    B(c.steel, 600, 90, 230, x=350, y=300, z=845, name="top"),
                    B(c.steel, 700, 90, 230, x=-300, y=300, z=845),
                    rod(c.steel, "z", 325, 36, y=300, z=1075),
                    B(c.steel, 38, 290, 32, y=180, z=1400),
                    rod(c.steel, "z", 82, 28, y=53, z=1318),
                ]
            )
        elif kind == "fryer":
            for x in (-159, 159):
                parts.extend(rim(c.steel, 310, 470, 180, 21, x=x, z=845))
            parts.extend(
                [
                    B(c.iron, w, 75, 270, y=273, z=845, name="top"),
                    *row(2, 310, B(c.red, 100, 7, 50, y=232, z=1050)),
                ]
            )
        elif kind == "range":
            parts.append(B(c.steel, w, 650, 30, y=-15, z=845))
            for x in (-265, 0, 265):
                for y in (-165, 135):
                    parts.extend(
                        (
                            rod(c.iron, "z", 32, 195, x, y, 875),
                            rod(c.steel, "z", 10, 122, x, y, 907),
                        )
                    )
            parts.append(B(c.steel, w, 66, 28, y=-310, z=875, name="top"))
        else:
            stock = {"griddle": c.iron, "pastry": c.wood, "coffee": c.wood}.get(kind, c.steel)
            parts.append(
                B(
                    stock,
                    w,
                    658,
                    55,
                    y=-21,
                    z=845,
                    name="counter" if kind in ("pass", "dish_return") else "top",
                )
            )
            if kind == "pass":
                parts.extend(row(2, w - 85, B(c.steel, 40, 40, 498, y=100, z=900)))
                parts.append(B(c.steel, w, 400, 38, y=100, z=1398, name="top"))
                parts.extend(row(4, 325, rod(c.brass, "z", 50, 125, y=80, z=1348)))

            if kind == "dish_return":
                parts.extend(row(10, 83, rod(c.steel, "y", 550, 56, z=900)))
                parts.append(B(c.steel, w, 60, 30, y=-310, z=900, name="top"))
            if kind == "pastry":
                parts.extend(row(2, w - 25, B(c.wood, 25, 650, 86, y=-20, z=900)))
            if kind == "coffee":
                parts.extend(
                    (B(c.wood, w, 32, 426, y=324, z=845), B(c.wood, w, 176, 25, y=252, z=1271))
                )
        add(kind + "_station", 0, "prepare store", *parts)
    return designs


def _appliances():
    g = Display("countertop_machines", "kitchen")
    for name, w, d, h, n in (
        ("batch_brewer", 295, 405, 495, 1),
        ("twin_brewer", 570, 440, 570, 2),
        ("juice_fountain", 360, 350, 420, 2),
        ("soda_fountain", 620, 455, 650, 5),
        ("hot_water_tower", 230, 320, 550, 1),
    ):
        pitch = w / n
        parts = [
            B(c.iron, w, d, 54, name="drain"),
            B(c.steel, w, d * 0.45, h - 54, y=d * 0.275, z=54),
            B(c.steel, w, d * 0.55, 126, y=-d * 0.225, z=h - 126),
            *row(n, pitch, rod(c.iron, "z", 54, 42, y=-d * 0.23, z=h - 180)),
            *row(n, pitch, B(c.red, 32, 14, 36, y=-d / 2 - 7, z=h - 80)),
            *row(12, w / 13, B(c.steel, 9, d * 0.45, 7, y=-d * 0.22, z=54)),
        ]
        if name == "juice_fountain":
            parts.extend(row(n, pitch, rod(c.glass, "z", 215, 158, z=h)))
            parts.extend(row(n, pitch, rod(c.orange, "z", 20, 164, z=h + 215)))
        if "brewer" in name:
            parts.extend(row(n, pitch, rod(c.iron, "z", 12, 172, z=h)))
        if name == "hot_water_tower":
            parts.append(B(c.glass, 21, 8, 205, x=-62, y=d * 0.05 - 4, z=120))
        g.product(name, int(w * d * 0.11), *parts, grip=1, target=("drain", 0, (0, 0, 1)))
    for name, w, d, h, n in (
        ("panini_grill", 380, 345, 80, 1),
        ("double_contact_grill", 700, 395, 120, 2),
        ("waffle_station", 565, 365, 105, 2),
        ("crepe_plate", 420, 460, 115, 1),
        ("hot_dog_roller", 580, 425, 140, 9),
    ):
        parts = [
            B(c.steel, w, d, h),
            *row(2, w * 0.6, rod(c.iron, "y", 18, 39, y=-d / 2 - 9, z=26)),
        ]
        if "grill" in name:
            for i in range(n):
                x = w / n * (i - (n - 1) / 2)
                parts.extend(
                    [
                        B(c.iron, w / n - 16, d - 18, 46, x=x, z=h),
                        B(c.steel, w / n - 40, d - 48, 29, x=x, z=h + 46),
                        *row(2, 235, B(c.iron, 20, d, 23, x, -48, h + 75)),
                        rod(c.rubber, "x", 274, 32, x, -d / 2 - 38, h + 98),
                    ]
                )
        elif "roller" in name:
            parts.extend(row(n, 44, rod(c.steel, "x", 520, 38, z=h), "y"))
            parts.extend(row(2, 550, B(c.iron, 30, d, 56, z=h)))
        else:
            diameter = w / n - 25
            parts.extend(row(n, w / n, rod(c.iron, "z", 32, diameter, z=h)))
            if n == 2:
                parts.extend(row(n, w / n, rod(c.steel, "z", 36, diameter, z=h + 32)))
                parts.extend(row(n, w / n, B(c.rubber, 32, 190, 32, y=-150, z=h + 68)))
        g.product(name, int(w * d * 0.07), *parts)
    return g.arrange()


FIXTURES = _counters()
GROUPS = (_pans(), _service(), _appliances())
