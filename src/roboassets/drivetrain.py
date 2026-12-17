"""Removable transmission parts and tooling for vertical assembly."""

from . import construction as c
from .construction import Block as B
from .construction import rim, rod, row
from .displays import Display


def _shafts():
    g = Display("drive_shafts", "machine_shop")
    # 24 mm square drives, supported at 16 mm. Flanges are floor references.
    for name, base, h in (
        ("flange_arbor", 96, 91),
        ("pedestal_arbor", 110, 165),
        ("bench_arbor", 130, 129),
        ("stub_arbor", 76, 54),
        ("clutch_arbor", 115, 115),
        ("test_arbor", 145, 210),
    ):
        parts = [B(c.steel, 24, 24, h, z=16, name="drive")]
        if name == "pedestal_arbor":
            parts.extend([B(c.iron, base, base, 12), rod(c.brass, "z", 4, 70, z=12)])
        elif name == "bench_arbor":
            parts.extend([B(c.teal, base, base, 16), *row(2, 104, rod(c.steel, "z", 11, 18, z=16))])
        elif name == "clutch_arbor":
            parts.extend([rod(c.iron, "z", 10, base), rod(c.brass, "z", 6, base - 12, z=10)])
        elif name == "test_arbor":
            parts.extend([B(c.iron, base, base, 16), *c.feet(c.brass, 134, 134, 16, 13, z=16)])
        elif name == "flange_arbor":
            parts.extend(
                [rod(c.steel, "z", 16, base), *row(2, 76, rod(c.iron, "z", 6, 12, z=16), "y")]
            )
        else:
            parts.append(rod(c.iron, "z", 16, base))
        g.product(name, int(base**2 * 0.091 + h * 4.4), *parts, target=("drive", 0, (0, 0, 1)))
    for name, w, levels in (
        ("spindle_blank", 68, ((95, 45), (62, 32), (18, 22))),
        ("stepped_axle", 75, ((55, 42), (18, 60), (75, 35), (39, 25))),
        ("camshaft_blank", 64, ((40, 30), (25, 56), (36, 30), (28, 56), (44, 30))),
        ("shoulder_pin", 50, ((96, 24), (18, 15))),
        ("drawbar", 54, ((190, 21), (22, 32), (16, 18))),
        ("clamp_stud", 44, ((38, 19), (7, 27), (54, 16))),
    ):
        stock = [rod(c.steel, "z", 14, w)]
        z = 14
        for i, (h, d) in enumerate(levels):
            stock.append(rod(c.iron if i % 2 else c.steel, "z", h, d, z=z))
            z += h
        g.product(name, round(sum(b.width**2 * b.height * 0.0061 for b in stock)), *stock, grip=1)
    return g.arrange()


def _hubs():
    g = Display("square_drive_hubs", "machine_shop")
    for name, layers in (
        ("drive_spacer", ((44, 12),)),
        ("thrust_plate", ((57, 7), (41, 8))),
        ("jaw_clutch", ((46, 26), (60, 8))),
        ("chain_driver", ((41, 13), (60, 8), (41, 10))),
        ("timing_drum", ((62, 5), (48, 27), (62, 5))),
        ("belt_sheave", ((59, 6), (42, 12), (59, 5), (42, 12), (59, 6))),
        ("drive_collar", ((43, 34),)),
        ("pump_rotor", ((47, 24), (62, 7))),
        ("output_flange", ((62, 11), (44, 18))),
        ("drive_dog", ((42, 31),)),
    ):
        parts = []
        z = 0
        for i, (width, h) in enumerate(layers):
            parts.extend(rim(c.steel if i % 2 else c.iron, width, width, h, (width - 26) / 2, z=z))
            z += h
        if name == "jaw_clutch":
            parts.extend(c.feet(c.orange, 56, 56, 13, 12, z=z))
        if name == "chain_driver":
            parts.extend(row(2, 70, B(c.steel, 10, 24, 8, z=13)))
            parts.extend(row(2, 70, B(c.steel, 24, 10, 8, z=13), "y"))
        if name == "drive_collar":
            parts.extend(row(2, 51, rod(c.brass, "x", 8, 12, z=11)))
        if name == "pump_rotor":
            parts.extend(row(2, 51, B(c.brass, 9, 57, 18, z=z)))
        if name == "output_flange":
            parts.extend(c.feet(c.brass, 58, 58, 10, 7, z=11))
        if name == "drive_dog":
            parts.extend(row(2, 52, B(c.iron, 10, 15, 28, z=3)))
        g.product(name, round(sum(p.width * p.depth * p.height * 0.007 for p in parts)), *parts)
    return g.arrange()


GROUPS = (_shafts(), _hubs())
