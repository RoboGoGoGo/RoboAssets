"""Workshop and facilities equipment. Rigid hardware and handling models."""

from . import construction as c
from .construction import Block, Stock, feet, rim, rod, row
from .displays import Display
from .model import Finish

_CONCRETE = Stock("concrete", Finish((158, 154, 142), 0.92), 0.71)
_CLAY = Stock("clay", Finish((165, 73, 43), 0.86), 0.68)
_TOP = (0, 0, 1)


def _motors():
    group = Display("electric_motors", "factory")
    for name, s, diameter, length, shaft, flange, fins, box, m in [
        ("gearmotor", c.iron, 92, 133, 20, 105, 5, False, 2540),
        ("induction_motor", c.blue, 164, 220, 32, 188, 9, True, 15400),
        ("servo_motor", c.iron, 81, 144, 19, 96, 0, False, 2310),
        ("blower_motor", c.teal, 123, 152, 22, 137, 6, True, 6380),
        ("spindle_motor", c.steel, 103, 251, 25, 118, 10, False, 7640),
        ("pump_motor", c.green, 191, 280, 38, 224, 11, True, 22800),
        ("winch_motor", c.red, 146, 268, 31, 163, 4, False, 14800),
        ("fan_motor", c.white, 72, 66, 10, 82, 3, True, 925),
        ("conveyor_drive", c.orange, 167, 198, 35, 197, 8, False, 11800),
        ("compressor_motor", c.blue, 215, 308, 42, 244, 12, True, 34200),
    ]:
        z = flange / 2 + 15
        parts = [
            Block(c.iron, length * 0.85, flange, 10),
            Block(s, length * 0.64, diameter * 0.48, z - diameter / 2 - 10, z=10),
            rod(s, "x", length, diameter, z=z - diameter / 2),
            rod(c.iron, "x", 13, flange, -length / 2 - 6.5, 0, 15),
            Block(
                c.steel,
                shaft * 2,
                shaft,
                shaft,
                x=-length / 2 - 13 - shaft,
                z=z - shaft / 2,
                round_axis="x",
                name="shaft",
            ),
            rod(c.iron, "x", 15, diameter * 0.94, length / 2 + 7.5, 0, z - diameter * 0.47),
        ]
        # Cooling fins use the sides of the housing, away from the mounting base.
        for y in (-1, 1):
            parts.extend(
                row(
                    fins,
                    length * 0.8 / max(fins, 1),
                    Block(
                        s, 4, 8, diameter * 0.55, y=y * (diameter / 2 + 4), z=z - diameter * 0.275
                    ),
                )
            )
        if box:
            parts.extend(
                [
                    Block(c.iron, length * 0.44, diameter * 0.53, 26, z=z + diameter / 2),
                    Block(s, length * 0.48, diameter * 0.58, 6, z=z + diameter / 2 + 26),
                ]
            )
        group.product(name, m, *parts, grip=2, target=("align", 4, (-1, 0, 0)))
    return group.arrange()


def _boards():
    group = Display("controller_boards", "electronics_lab")
    for name, s, w, d, processors, ports, headers, fins, grams in [
        ("motor_driver_board", c.red, 96, 64, 2, 3, 6, 5, 84),
        ("sensor_breakout", c.blue, 46, 34, 1, 1, 5, 0, 14),
        ("display_controller", c.green, 121, 70, 1, 2, 13, 3, 77),
        ("audio_codec_board", c.iron, 88, 56, 2, 4, 7, 0, 49),
        ("servo_hub", c.purple, 106, 62, 1, 6, 12, 0, 58),
        ("embedded_computer", c.green, 112, 85, 2, 3, 16, 8, 117),
        ("power_distribution_board", c.red, 137, 85, 3, 7, 8, 6, 142),
        ("lighting_driver", c.blue, 96, 47, 3, 4, 5, 0, 51),
        ("navigation_module", c.iron, 68, 52, 1, 2, 6, 0, 34),
        ("stepper_controller", c.teal, 150, 76, 4, 5, 18, 4, 136),
    ]:
        size = min(23, w / (processors + 1) * 0.78, d * 0.37)
        parts = [
            Block(s, w, d, 2, name="pcb"),
            *row(processors, w / (processors + 1), Block(c.iron, size, size, 5, z=2)),
            *row(
                ports, w / ports, Block(c.steel, min(13, w / ports - 2), 9, 8, y=-d / 2 + 4.5, z=2)
            ),
            Block(c.rubber, headers * 4, 4, 3, y=d / 2 - 5, z=2),
            *row(headers, 4, Block(c.brass, 1.5, 1.5, 7, y=d / 2 - 5, z=5)),
        ]
        if fins:
            parts.extend(
                row(
                    fins,
                    size / fins,
                    Block(
                        c.steel, 1.8, size, 9, x=-(processors - 1) * w / (processors + 1) / 2, z=7
                    ),
                )
            )
        group.product(name, grams, *parts, target=("mount", 0, (0, 0, -1)))
    return group.arrange()


def _power():
    group = Display("terminal_blocks", "electrical")
    for name, stock, poles, tiers, pitch, depth, h, grams in [
        ("earth_terminal", c.green, 5, 1, 12, 27, 18, 47),
        ("neutral_bus", c.blue, 8, 1, 10, 33, 22, 69),
        ("distribution_terminal", c.yellow, 6, 2, 14, 36, 27, 142),
        ("junction_strip", c.white, 12, 1, 9, 21, 17, 58),
        ("speaker_terminal", c.red, 4, 1, 15, 24, 22, 38),
        ("feedthrough_block", c.teal, 3, 2, 16, 30, 25, 75),
        ("signal_terminal", c.iron, 10, 2, 8, 23, 16, 89),
        ("battery_bus", c.red, 2, 1, 38, 48, 32, 220),
        ("relay_base", c.blue, 4, 2, 11, 29, 21, 67),
        ("heater_terminal", c.porcelain, 3, 1, 21, 41, 37, 132),
    ]:
        w = pitch * poles + 4
        d = depth * tiers
        parts = [Block(stock, w, d, 4, name="base")]
        for i in range(tiers):
            y = (i - (tiers - 1) / 2) * depth
            parts.extend(row(poles + 1, pitch, Block(stock, 3, depth, h, y=y, z=4)))
            parts.extend(row(poles, pitch, Block(c.brass, pitch - 3, depth - 4, h * 0.6, y=y, z=4)))
            parts.extend(
                row(
                    poles,
                    pitch,
                    rod(c.steel, "z", h * 0.25, min(pitch - 4, 12), y=y, z=4 + h * 0.6),
                )
            )
        group.product(name, grams, *parts, target=("mount", 0, (0, 0, -1)))
    return group.arrange()


def _blocks():
    group = Display("masonry_units", "construction")
    for name, s, w, d, h, wall, n, rows, grams in [
        ("hollow_concrete_block", _CONCRETE, 390, 190, 190, 29, 2, 1, 16000),
        ("partition_block", _CONCRETE, 405, 112, 201, 18, 3, 1, 9800),
        ("clay_air_brick", _CLAY, 215, 103, 65, 11, 6, 2, 1860),
        ("ventilation_block", _CONCRETE, 295, 295, 98, 21, 3, 3, 7400),
        ("pier_block", _CONCRETE, 340, 340, 177, 48, 1, 1, 18200),
        ("chimney_liner", _CLAY, 260, 205, 299, 18, 1, 1, 9250),
        ("grass_paver", _CONCRETE, 596, 396, 82, 33, 4, 3, 22600),
        ("thermal_brick", _CLAY, 271, 138, 94, 13, 5, 3, 2700),
        ("cable_duct_block", _CONCRETE, 392, 245, 197, 31, 3, 2, 24200),
        ("breeze_screen", _CLAY, 279, 279, 85, 16, 4, 4, 6740),
    ]:
        px = (w - wall) / n
        py = (d - wall) / rows
        parts = [*row(n + 1, px, Block(s, wall, d, h))]
        for i in range(n):
            parts.extend(
                row(rows + 1, py, Block(s, px - wall, wall, h, x=(i - (n - 1) / 2) * px), "y")
            )
        group.product(name, grams, *parts)
    return group.arrange()


def _carts():
    group = Display("service_carts", "facilities")
    for name, s, w, d, levels, h, lip, bar, m in [
        ("hotel_linen_cart", c.white, 814, 483, 3, 910, 71, True, 21000),
        ("workshop_trolley", c.red, 735, 445, 3, 858, 36, True, 24300),
        ("produce_dolly", c.green, 611, 416, 1, 172, 19, False, 4300),
        ("library_cart", c.blue, 833, 397, 3, 1095, 81, False, 23300),
        ("tool_dolly", c.iron, 478, 325, 1, 165, 0, False, 5800),
        ("supply_cart", c.mint, 698, 513, 2, 886, 65, True, 12900),
        ("instrument_cart", c.steel, 602, 456, 2, 929, 14, False, 15500),
        ("tea_trolley", c.wood, 711, 427, 2, 734, 27, True, 14300),
        ("bakery_cart", c.steel, 652, 485, 6, 1256, 18, False, 23900),
        ("parcel_trolley", c.orange, 921, 604, 1, 185, 15, True, 19600),
    ]:
        parts = []
        for y in (-d / 2 + 51, d / 2 - 51):
            parts.extend(row(2, w - 102, rod(c.rubber, "x", 29, 81, y=y)))
        parts.append(Block(s, w, d, 27, z=81, name="deck"))
        pitch = (h - 108) / (levels - 1) if levels > 1 else 0
        for i in range(levels):
            z = 108 + pitch * i
            if i:
                parts.extend(feet(c.iron, w, d, pitch - 27, 18, z=z - pitch))
                parts.append(Block(s, w, d, 27, z=z - 27))
            if lip:
                parts.extend(rim(s, w - 36, d - 36, lip, 8, z=z))
        if bar:
            rise = max(171, 874 - h)
            top = h if levels > 1 else 108
            parts.extend(
                row(2, d - 124, Block(c.iron, 22, 22, rise, x=-w / 2 + 31, z=top + lip), "y")
            )
            parts.append(rod(c.rubber, "y", d - 82, 28, x=-w / 2 + 31, z=top + lip + rise))
        group.product(name, m, *parts, grip=-1 if bar else 4, target=("load", 4, _TOP))
    return group.arrange()


def _utility():
    g = Display("site_barriers", "construction")
    for name, s, w, h, posts, bars, feet_w, grams in [
        ("crowd_barrier", c.steel, 1910, 1050, 12, 2, 445, 23100),
        ("lane_divider", c.orange, 1250, 720, 2, 3, 381, 13500),
        ("pedestrian_fence", c.green, 1690, 981, 9, 3, 409, 18200),
        ("queue_rail", c.iron, 1510, 948, 2, 1, 352, 10800),
        ("garden_gate_panel", c.wood, 1050, 829, 8, 2, 336, 7900),
        ("scaffold_guard", c.yellow, 1840, 1120, 3, 3, 426, 24500),
        ("platform_guard", c.orange, 1055, 1040, 4, 2, 348, 13900),
        ("low_parking_rail", c.steel, 1810, 480, 3, 2, 496, 17300),
        ("display_fence", c.white, 940, 595, 6, 2, 233, 4800),
        ("market_partition", c.teal, 1445, 1190, 5, 4, 544, 16800),
    ]:
        parts = [
            *row(2, w - 62, Block(c.rubber, 75, feet_w, 39)),
            *row(2, w - 62, Block(s, 42, 42, h - 39, z=39)),
        ]
        pitch = (w - 62) / (posts - 1)
        for j in range(bars):
            z = h - 44 - (h - 201) * j / max(bars - 1, 1)
            parts.append(Block(s, w - 104, 36, 44, z=z))
            if j:
                parts.extend(
                    row(posts - 2, pitch, Block(s, 21, 21, (h - 201) / (bars - 1) - 44, z=z + 44))
                )
        parts.append(Block(c.white, w * 0.33, 3, 27, y=-19.5, z=h - 35, name="stripe"))
        g.product(name, grams, *parts, grip=4, target=("view", -1, (0, -1, 0)))
    return g.arrange()


GROUPS = (_motors(), _boards(), _power(), _blocks(), _carts(), _utility())
