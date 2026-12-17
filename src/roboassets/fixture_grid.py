"""Reusable 40 mm pitch fixture system. All openings are explicit in the L1 model."""

from dataclasses import replace

from . import construction as c
from .construction import Block as B
from .construction import Motion, rim, rod, row
from .displays import Display
from .model import Site

# Tile indices define the actual through-holes, including non-rectangular plates.
PATTERNS = {
    "link_plate": ((0, 0), (1, 0)),
    "splice_plate": ((0, 0), (1, 0), (2, 0), (3, 0)),
    "angle_plate": ((0, 0), (1, 0), (0, 1)),
    "inside_corner": ((0, 0), (1, 0), (2, 0), (0, 1), (0, 2)),
    "tee_plate": ((-1, 0), (0, 0), (1, 0), (0, 1)),
    "cross_plate": ((-1, 0), (0, 0), (1, 0), (0, 1), (0, -1)),
    "return_plate": ((-1, 0), (0, 0), (1, 0), (-1, 1), (1, 1)),
    "offset_plate": ((-1, 0), (0, 0), (0, 1), (1, 1)),
    "four_hole_plate": ((0, 0), (0, 1), (1, 0), (1, 1)),
    "bridge_plate": tuple((x, y) for x in range(3) for y in range(2)),
    "grid_plate": tuple((x, y) for x in range(3) for y in range(3)),
    "frame_plate": tuple((x, y) for x in range(-1, 2) for y in range(-1, 2) if x or y),
}


def _plates():
    g = Display("fixture_plates", "assembly")
    for name, pattern in PATTERNS.items():
        blocks = []
        sites = []
        for i, (x, y) in enumerate(pattern):
            # Left wall's inner face is at x=-7. The site points into the hole.
            walls = list(rim(c.steel, 40, 40, 8, 13, x=x * 40, y=y * 40))
            walls[0] = replace(walls[0], name=f"land_{i}")
            blocks.extend(walls)
            sites.append(Site(f"hole_{i}", walls[0].name, ("align",), (1, 0, 1)))
        g.add(name, 88 * len(pattern), None, *blocks, grip=1, sites=tuple(sites))
    return g.arrange()


def _studs():
    g = Display("fixture_studs", "assembly")
    # 12 mm square posts leave 1 mm either side, supported on 32 mm pads.
    for name, h, base in (
        ("locating_stud", 16, c.steel),
        ("tower_stud", 48, c.iron),
        ("flush_stud", 8, c.brass),
        ("pivot_stud", 24, c.steel),
        ("index_stud", 32, c.teal),
        ("guide_stud", 40, c.steel),
        ("strap_stud", 24, c.iron),
        ("stop_stud", 32, c.steel),
        ("clamp_stud_base", 40, c.brass),
        ("leveling_stud", 16, c.iron),
        ("sensor_stud", 24, c.teal),
        ("coupling_stud", 32, c.steel),
    ):
        pad = B(base, 32, 32, 6)
        body = [pad, B(c.steel, 12, 12, h, z=6, name="post")]
        z = h + 6
        if name == "pivot_stud":
            body.append(rod(c.brass, "z", 22, 10, z=z))
        if name == "index_stud":
            body.extend([B(c.brass, 9, 9, 8, z=z), rod(c.red, "z", 4, 8, z=z + 8)])
        if name == "guide_stud":
            body.extend([rod(c.steel, "z", 15, 11, z=z), rod(c.iron, "z", 10, 7, z=z + 15)])
        if name == "strap_stud":
            body.extend(row(2, 8, B(c.steel, 3, 11, 18, z=z)))
        if name == "stop_stud":
            body.append(B(c.rubber, 12, 12, 10, z=z))
        if name == "clamp_stud_base":
            body.append(rod(c.iron, "z", 30, 9, z=z))
        if name == "leveling_stud":
            body.insert(0, rod(c.rubber, "z", 4, 32, z=-4))
        if name == "sensor_stud":
            body.extend([B(c.iron, 12, 12, 14, z=z), B(c.glass, 9, 9, 3, z=z + 14)])
        if name == "coupling_stud":
            body.extend([B(c.brass, 7, 7, 6, z=z), B(c.steel, 11, 11, 8, z=z + 6)])
        if name == "tower_stud":
            body[0] = rod(c.iron, "z", 6, 35)
        g.product(
            name,
            round(sum(b.width * b.depth * b.height * 0.007 for b in body)),
            *body,
            target=("insert", 2 if name == "leveling_stud" else 1, (0, 0, 1)),
        )
    return g.arrange()


def _hardware():
    g = Display("fixture_hardware", "assembly")
    for name, w, h in (
        ("square_washer", 26, 3),
        ("square_nut", 25, 12),
        ("flange_nut", 24, 14),
        ("split_collar", 28, 16),
        ("eye_nut", 28, 9),
        ("wing_nut", 23, 13),
        ("bearing_block", 35, 23),
        ("spacer_sleeve", 21, 24),
        ("thrust_washer", 33, 5),
        ("clamp_knob", 28, 20),
    ):
        blocks = list(rim(c.iron, w, w, h, (w - 14) / 2))
        if name == "flange_nut":
            blocks.extend(rim(c.brass, 34, 34, 4, 10, z=h))
        if name == "split_collar":
            blocks.pop()
            blocks.extend(row(2, 9, B(c.iron, 5, 7, h, y=10.5)))
        if name == "eye_nut":
            blocks.extend(
                [*row(2, 21, B(c.steel, 7, 10, 28, z=h)), B(c.steel, 28, 10, 6, z=h + 28)]
            )
        if name == "wing_nut":
            blocks.extend(row(2, 37, B(c.brass, 14, 7, 19, z=5)))
        if name == "bearing_block":
            blocks.extend(rim(c.brass, 25, 25, 5, 5.5, z=h))
        if name == "thrust_washer":
            blocks.extend(rim(c.brass, 27, 27, 2, 6.5, z=h))
        if name == "clamp_knob":
            blocks.extend([*row(2, 35, B(c.iron, 7, 14, h)), *row(2, 35, B(c.iron, 14, 7, h), "y")])
        g.product(name, round(sum(b.width * b.depth * b.height * 0.007 for b in blocks)), *blocks)
    return g.arrange()


def _slide_tables():
    designs = {}
    add = c.register(designs, "machine_shop", "positioning_stages")
    for name, w, d, travel in (
        ("cross_feed_table", 360, 185, 142),
        ("vise_slide", 255, 155, 96),
        ("linear_actuator", 435, 105, 220),
        ("optical_stage", 196, 114, 74),
        ("pneumatic_slide", 310, 115, 128),
        ("travel_stop", 238, 105, 86),
        ("rack_feed", 315, 127, 152),
        ("roller_saddle", 272, 155, 114),
    ):
        width = w - travel - 44
        x = -travel / 2
        base = [
            B(c.iron, w, d, 18),
            *row(2, d - 38, B(c.steel, w, 24, 14, z=18), "y"),
            *row(2, w - 15, B(c.teal, 15, d - 64, 38, z=18)),
        ]
        moving = [B(c.orange, 32, 22, 17, x, -d / 2 - 11, 33), B(c.teal, width, d, 20, x, 0, 32)]
        if name == "cross_feed_table":
            moving.extend(row(5, 35, B(c.steel, width - 10, 28, 12, x=x, z=52), "y"))
        if name == "vise_slide":
            moving.extend(
                [B(c.iron, 26, 135, 56, x + 32, 0, 52), B(c.steel, 6, 135, 40, x + 48, 0, 68)]
            )
            base.append(B(c.steel, 15, d - 64, 53, w / 2 - 7.5, 0, 56))
        if name == "linear_actuator":
            moving.extend(
                [
                    B(c.steel, 32, 78, 92, x, 0, 52),
                    *row(2, 42, rod(c.brass, "x", 20, 22, x + 26, 0, 97), "y"),
                ]
            )
        if name == "optical_stage":
            moving.extend(
                [rod(c.iron, "z", 20, 70, x=x, z=52), rod(c.glass, "z", 5, 60, x=x, z=72)]
            )
        if name == "pneumatic_slide":
            moving.extend(row(2, 65, B(c.iron, 26, 88, 35, x=x, z=52)))
            moving.append(rod(c.steel, "x", 39, 31, x=x, z=54))
        if name == "travel_stop":
            moving.extend(
                [B(c.steel, 22, 85, 52, x=x, z=52), B(c.rubber, 9, 78, 42, x + 15.5, 0, 60)]
            )
        if name == "rack_feed":
            moving.extend(row(10, 11, B(c.steel, 6, 95, 18, x=x, z=52)))
        if name == "roller_saddle":
            moving.extend(
                [
                    *row(2, 118, B(c.steel, 88, 14, 65, x=x, z=52), "y"),
                    rod(c.iron, "y", 104, 64, x=x, z=64),
                ]
            )
        add(
            name,
            0,
            "slide position",
            *base,
            Motion("slide", (1, 0, 0), travel, 870, tuple(moving), 0.35),
        )
    return designs


GROUPS = (_plates(), _studs(), _hardware())
FIXTURES = _slide_tables()
