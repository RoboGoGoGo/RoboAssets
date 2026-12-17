"""Rigid miniature vehicle fleet, yard accessories and freight loads, roughly 1:32."""

from . import construction as c
from .construction import Block, rim, row
from .displays import Display


def _chassis(body, length, width, diameter, axles):
    wheel = width * 0.15
    z = diameter * 0.42
    h = diameter + 3 - z
    parts = [
        Block(c.iron, length, width - 2 * wheel, h, z=z),
        Block(body, length, width, 8, z=diameter + 3, name="deck"),
    ]
    for x in axles:
        for sign in (-1, 1):
            parts.append(c.rod(c.rubber, "y", wheel, diameter, x, sign * (width - wheel) / 2))
            parts.append(
                c.rod(c.steel, "y", 2, diameter * 0.53, x, sign * (width / 2 + 1), diameter * 0.235)
            )
    for sign, stock in ((-1, c.white), (1, c.red)):
        parts.extend(
            row(
                2,
                width * 0.63,
                Block(stock, 2, 9, 4, x=sign * (length / 2 + 1), z=diameter + 5),
                "y",
            )
        )
    return parts, diameter + 11


def _trucks():
    g = Display("model_trucks", "playroom")
    for name, stock, length, axles in [
        ("flatbed_truck", c.blue, 222, 2),
        ("moving_van", c.orange, 231, 2),
        ("dump_truck", c.yellow, 213, 3),
        ("water_tanker", c.teal, 246, 3),
        ("logging_truck", c.green, 265, 3),
        ("fire_engine", c.red, 238, 3),
        ("refrigerated_truck", c.white, 259, 3),
        ("stake_truck", c.red, 246, 2),
        ("car_transporter", c.blue, 296, 3),
        ("rubble_skip_truck", c.orange, 202, 2),
        ("street_sweeper", c.mint, 184, 2),
        ("mobile_crane", c.yellow, 272, 4),
    ]:
        axle = [-length / 2 + 33, length / 2 - 32]
        if axles > 2:
            axle.append(axle[1] - 35)
        if axles > 3:
            axle.append(axle[0] + 35)
        parts, z = _chassis(stock, length, 72, 30, axle)
        front = -length / 2 + 30
        parts.extend(
            [
                Block(stock, 60, 72, 23, x=front, z=z),
                Block(c.glass, 55, 68, 28, x=front + 1, z=z + 23),
                Block(stock, 60, 72, 6, x=front, z=z + 51, name="roof"),
                Block(c.iron, 2, 49, 13, x=front - 31, z=z + 4),
            ]
        )
        parts.extend(row(2, 70, Block(stock, 6, 2, 28, x=front + 20, z=z + 23), "y"))
        x = 33
        span = length - 66
        parts.append(Block(c.steel, span, 74, 5, x=x, z=z))
        z += 5
        if name == "water_tanker":
            parts.extend(
                [
                    c.rod(c.white, "x", span, 63, x, 0, z),
                    *row(2, span * 0.6, c.rod(c.steel, "z", 6, 23, x, 0, z + 63)),
                ]
            )
        elif name == "logging_truck":
            for y in (-24, 0, 24):
                parts.append(c.rod(c.wood, "x", span, 22, x, y, z))
            for y in (-36, 36):
                parts.extend(row(2, span * 0.7, Block(c.iron, 4, 2, 39, x, y, z)))
        elif name in ("dump_truck", "rubble_skip_truck"):
            height = 44 if axles == 3 else 32
            parts.extend(rim(stock, span, 74, height, 6, x=x, z=z))
            for y in (-38, 38):
                parts.extend(row(axles + 1, 32, Block(stock, 5, 2, height, x, y, z)))
        elif name == "stake_truck":
            for y in (-34, 34):
                parts.extend(row(5, span / 5, Block(c.wood, 5, 5, 50, x, y, z)))
                parts.append(Block(c.steel, span, 5, 5, x, y, z + 50))
        elif name == "car_transporter":
            for y in (-34, 34):
                parts.extend(row(3, span * 0.45, Block(stock, 6, 5, 56, x, y, z)))
            parts.append(Block(c.steel, span, 74, 5, x, 0, z + 56))
        elif name == "mobile_crane":
            parts.extend(
                [
                    c.rod(c.iron, "z", 17, 64, x, 0, z),
                    Block(stock, 64, 62, 31, x, 0, z + 17),
                    Block(c.iron, span, 23, 16, x, 0, z + 48),
                    Block(stock, span * 0.82, 18, 12, x - 37, 0, z + 64),
                ]
            )
        elif name == "street_sweeper":
            parts.extend(
                [
                    Block(stock, span, 64, 40, x, 0, z),
                    Block(c.white, span * 0.7, 60, 10, x, 0, z + 40),
                ]
            )
            for y in (-48, 48):
                parts.extend(
                    [
                        Block(c.iron, 10, 24, 3, x=0, y=y, z=z - 8),
                        c.rod(c.rubber, "z", z - 10, 22, 0, y * 1.12, 2),
                    ]
                )
        elif name != "flatbed_truck":
            parts.extend(
                [Block(stock, span, 70, 50, x, 0, z), Block(c.white, span, 71, 5, x, 0, z + 50)]
            )
            if name == "fire_engine":
                for y in (-36, 36):
                    parts.extend(row(3, 44, Block(c.steel, 38, 2, 37, x, y, z + 7)))
                parts.extend(row(2, 19, Block(c.iron, span, 3, 5, x, 0, z + 55), "y"))
                parts.extend(row(10, span / 10, Block(c.steel, 3, 16, 4, x, 0, z + 55)))
            elif name == "refrigerated_truck":
                parts.append(Block(c.iron, 46, 42, 12, x - span / 3, z=z + 55))
            else:
                parts.append(Block(c.white, span * 0.7, 2, 26, x, -36, z + 12))
        g.product(
            "model_" + name,
            round(length * 1.6),
            *parts,
            grip=1,
            target=("align", next(i for i, b in enumerate(parts) if b.name == "roof"), (0, 0, 1)),
        )
    return g.arrange()


def _road():
    g = Display("model_road", "playroom")
    for name, stock, length, width, diameter, cabin, offset, height, windows in [
        ("city_car", c.mint, 103, 49, 18, 65, 6, 22, 2),
        ("sedan", c.blue, 146, 56, 21, 77, 4, 20, 2),
        ("estate_car", c.red, 153, 59, 22, 102, 14, 24, 3),
        ("taxi", c.yellow, 149, 57, 20, 79, 3, 23, 2),
        ("patrol_car", c.white, 156, 60, 23, 85, 8, 22, 2),
        ("pickup", c.orange, 175, 63, 26, 55, -18, 26, 2),
        ("delivery_van", c.teal, 176, 64, 23, 137, 12, 37, 1),
        ("ambulance", c.white, 188, 67, 25, 150, 11, 43, 1),
        ("school_bus", c.yellow, 284, 75, 30, 238, 13, 41, 8),
        ("shuttle", c.blue, 212, 68, 25, 161, 14, 35, 5),
        ("coach", c.purple, 333, 79, 31, 303, 1, 46, 9),
        ("city_bus", c.green, 368, 77, 29, 346, 0, 48, 11),
    ]:
        parts, z = _chassis(stock, length, width, diameter, [-length * 0.32, length * 0.32])
        h = 14 if length < 180 else 21
        parts.extend(
            [
                Block(stock, length - 4, width, h, z=z),
                Block(c.glass, cabin, width - 5, height, x=offset, z=z + h),
                Block(stock, cabin + 2, width, 5, x=offset, z=z + h + height, name="roof"),
            ]
        )
        roof = len(parts) - 1
        top = z + h + height + 5
        for y in (-(width - 3) / 2, (width - 3) / 2):
            if windows == 1:
                parts.append(Block(stock, cabin - 37, 2, height, offset + 18.5, y, z + h))
            else:
                parts.extend(
                    row(windows - 1, cabin / windows, Block(stock, 4, 2, height, offset, y, z + h))
                )
        if name == "pickup":
            parts.extend(rim(c.iron, 70, width, 16, 4, x=49, z=z + h))
        if name in ("patrol_car", "ambulance", "taxi"):
            parts.append(Block(c.blue if name != "taxi" else c.white, 12, 34, 7, offset, 0, top))
            if name == "ambulance":
                parts.extend(
                    [
                        Block(c.red, 28, 2, 8, offset + 18, -(width + 1) / 2, z + h + 16),
                        *row(
                            2,
                            18,
                            Block(c.red, 8, 2, 10, offset + 18, -(width + 1) / 2, z + h + 15),
                            "z",
                        ),
                    ]
                )
        if windows > 4:
            parts.extend(row(2, cabin * 0.49, Block(c.white, 45, 40, 7, offset, 0, top)))
        g.product(
            "model_" + name,
            round(length * width * 0.014),
            *parts,
            grip=1,
            target=("place", roof, (0, 0, 1)),
        )
    return g.arrange()


def _trailers():
    g = Display("model_trailers", "playroom")
    for name, length, width, stock, style in [
        ("utility_trailer", 104, 62, c.steel, "walls"),
        ("horse_trailer", 134, 70, c.white, "roof"),
        ("camp_trailer", 169, 73, c.linen, "windows"),
        ("boat_trailer", 182, 62, c.teal, "runners"),
        ("plant_trailer", 151, 72, c.iron, "ramps"),
        ("hay_trailer", 155, 75, c.green, "cage"),
        ("food_trailer", 130, 70, c.red, "counter"),
        ("fuel_trailer", 118, 65, c.orange, "tank"),
        ("baggage_trailer", 97, 59, c.blue, "bars"),
        ("generator_trailer", 113, 63, c.yellow, "vents"),
    ]:
        parts, z = _chassis(stock, length, width, 19, [-length * 0.31, length * 0.31])
        parts.extend(
            [
                Block(c.iron, 33, 7, 6, x=-length / 2 - 16.5, z=19),
                Block(c.steel, 10, 11, 7, x=-length / 2 - 38, z=19, name="hitch"),
            ]
        )
        if style in ("walls", "cage", "bars"):
            parts.extend(rim(stock, length, width, 18, 3, z=z))
            if style != "walls":
                for y in (-width / 2 + 2, width / 2 - 2):
                    parts.extend(row(6, length / 6, Block(c.iron, 3, 3, 28, x=0, y=y, z=z + 18)))
                    parts.append(Block(stock, length, 4, 4, y=y, z=z + 46))
                if style == "bars":
                    parts.append(Block(stock, length, width, 4, z=z + 50))
        elif style in ("runners", "ramps"):
            parts.extend(row(2, width * 0.6, Block(c.wood, length, 10, 7, z=z), "y"))
            if style == "ramps":
                parts.extend(
                    row(2, width * 0.6, Block(c.yellow, 7, 16, 39, x=length / 2 - 4, z=z + 7), "y")
                )
        elif style == "tank":
            parts.extend(
                [c.rod(stock, "x", length - 5, 58, z=z), c.rod(c.steel, "z", 6, 21, z=z + 58)]
            )
        else:
            parts.extend(
                [
                    Block(stock, length - 4, width - 4, 62, z=z),
                    Block(c.white, length, width, 6, z=z + 62),
                ]
            )
            if style == "windows":
                parts.extend(row(3, 44, Block(c.glass, 33, 2, 22, y=-width / 2 + 1, z=z + 24)))
            if style == "counter":
                parts.extend(
                    [
                        Block(c.iron, 85, 2, 32, y=-width / 2 + 1, z=z + 18),
                        Block(c.steel, 93, 12, 3, y=-width / 2 - 4, z=z + 15),
                    ]
                )
            if style == "vents":
                parts.extend(row(6, 11, Block(c.iron, 6, 2, 36, y=-width / 2 + 1, z=z + 14)))
            if style == "roof":
                parts.extend(row(2, 46, c.rod(c.iron, "y", 2, 15, y=-width / 2 + 1, z=z + 37)))
        hitch = next(i for i, b in enumerate(parts) if b.name == "hitch")
        g.product(
            "model_" + name,
            round(length * 1.3),
            *parts,
            grip=1,
            target=("align", hitch, (-1, 0, 0)),
        )
    return g.arrange()


GROUPS = (_trucks(), _road(), _trailers())
