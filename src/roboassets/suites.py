"""Bedroom and living room furniture. Dimensions in mm, front faces -Y."""

from . import construction as c
from .construction import Block as B
from .construction import Motion, feet, rod, row
from .displays import Display


def _beds():
    # Mattress deck runs from -1000 to 1000, with the headboard outside the deck.
    frames = {}
    add = c.register(frames, "bedroom", "bed_frames")
    for name, w, style, material in (
        ("spindle_single", 900, "spindles", c.wood),
        ("cabin_single", 900, "cabin", c.wood),
        ("iron_single", 900, "rail", c.iron),
        ("wingback_queen", 1600, "wings", c.linen),
        ("panel_queen", 1600, "panel", c.wood),
        ("tufted_queen", 1600, "tufts", c.fabric),
        ("canopy_king", 1800, "canopy", c.wood),
        ("floating_king", 1800, "floating", c.wood),
        ("hotel_king", 1800, "hotel", c.leather),
    ):
        width = w + 60
        base = [B(material, width, 2000, 110, z=170), B(c.wood, w, 2000, 20, z=280, name="top")]
        if style == "floating":
            base.extend(
                [B(c.iron, w - 450, 1550, 170), B(c.wood, w + 420, 65, 740, y=1032.5, z=180)]
            )
        else:
            base.extend(feet(material, width, 2000, 170, 68))
        if style in ("rail", "spindles", "canopy"):
            h = 2050 if style == "canopy" else 950
            base.extend(row(2, width - 60, B(material, 60, 60, h, y=1030)))
            base.extend([B(material, w - 60, 48, 64, y=1030, z=z) for z in (350, 840)])
            if style == "canopy":
                base.extend(row(2, width - 60, B(material, 60, 60, h, y=-1030)))
                base.extend(c.rim(material, width, 2120, 60, 60, z=h))
                base.append(B(c.linen, w - 60, 28, 426, y=1030, z=414))
            else:
                base.extend(
                    row(
                        9, 88, rod(material, "z", 426, 18 if style == "rail" else 32, y=1030, z=414)
                    )
                )
                if style == "rail":
                    base.extend(row(2, width - 60, rod(c.brass, "z", 32, 58, y=1030, z=h)))
                    base.append(B(c.iron, width, 42, 330, y=-1021, z=200))
        if style == "cabin":
            base.extend(
                (
                    B(c.wood, width, 50, 760, y=1025),
                    B(c.wood, width, 50, 600, y=-1025),
                    B(c.wood, 30, 2000, 370, x=-465, z=280),
                )
            )
        if style in ("wings", "panel", "tufts", "hotel"):
            base.append(B(material, width, 64, 930, y=1032))
            n = {"wings": 5, "panel": 3, "tufts": 8, "hotel": 4}[style]
            pitch = w / n
            for z in [510, 720] if style == "tufts" else [510]:
                base.extend(
                    row(
                        n,
                        pitch,
                        B(material, pitch - 8, 48, 202 if style == "tufts" else 420, y=976, z=z),
                    )
                )
            if style == "wings":
                base.extend(row(2, w + 40, B(c.linen, 40, 220, 640, y=890, z=290)))
            if style == "hotel":
                base.extend(row(2, w + 340, B(c.wood, 280, 64, 880, y=1032)))
                base.append(B(c.brass, w + 640, 64, 24, y=1032, z=930))
                base.extend(row(2, w + 340, B(c.wood, 280, 64, 50, y=1032, z=880)))
        add(name, 0, "support rest", *base)
    return frames


def _bedding():
    g = Display("bedding", "bedroom")
    for size, w, h, stock in (
        ("single", 890, 142, c.teal),
        ("queen", 1590, 180, c.fabric),
        ("king", 1790, 205, c.leather),
    ):
        g.product(
            size + "_mattress",
            int(w * h * 0.095),
            B(c.linen, w, 1990, h),
            B(stock, w + 4, 1994, 10, z=h),
            B(c.linen, w, 1990, 10, z=h + 10, name="cover"),
            *row(2, w * 0.65, B(c.fabric, 170, 6, 36, y=-998, z=h * 0.45)),
            target=("rest", 2, (0, 0, 1)),
        )
        g.product(
            size + "_quilt",
            w * 2,
            B(c.fabric, w, 1400, 36),
            B(c.linen, w, 185, 32, y=607.5, z=36),
            *row(
                5 if size == "single" else 9,
                w / (5 if size == "single" else 9),
                B(c.fabric, w / (5 if size == "single" else 9) - 6, 1205, 12, y=-92.5, z=36),
            ),
        )
    g.product(
        "sleep_pillow",
        910,
        B(c.linen, 660, 425, 92),
        B(c.linen, 615, 386, 28, z=92),
        B(c.fabric, 52, 425, 4, x=247, z=120, name="band", y=0),
    )
    g.product(
        "neck_roll",
        620,
        rod(c.fabric, "x", 520, 155),
        *row(2, 540, rod(c.linen, "x", 20, 144, z=5.5)),
    )
    g.product(
        "bed_scarf", 830, B(c.leather, 1560, 325, 12), *row(2, 1470, B(c.linen, 30, 325, 4, z=12))
    )
    g.product(
        "folded_throw",
        1050,
        *row(4, 23, B(c.linen, 425, 380, 23, z=34.5), "z"),
        *row(12, 32, B(c.fabric, 16, 40, 14, y=-210, z=65)),
    )
    return g.arrange()


def _sections():
    g = Display("sofa_sections", "living_room")
    for name, w, d, n, arms, back, stock in (
        ("armless_seat", 720, 880, 1, "", True, c.fabric),
        ("left_chaise", 900, 1510, 1, "L", True, c.fabric),
        ("right_chaise", 900, 1510, 1, "R", True, c.fabric),
        ("corner_seat", 880, 880, 1, "C", True, c.fabric),
        ("foot_section", 720, 610, 1, "", False, c.fabric),
        ("loveseat", 1520, 900, 2, "LR", True, c.linen),
        ("club_settee", 1980, 940, 3, "LR", True, c.leather),
        ("backless_settee", 1690, 620, 2, "LR", False, c.leather),
        ("window_seat", 1350, 560, 3, "", False, c.linen),
        ("cinema_sofa", 2120, 980, 2, "LR", True, c.fabric),
    ):
        a = 150 if name == "cinema_sofa" else 100
        left = a * ("L" in arms or "C" in arms)
        right = a * ("R" in arms)
        span = w - left - right
        x = (left - right) / 2
        depth = d - 170 * back
        pitch = span / n
        parts = [B(stock, w, d, 200, z=85), *feet(c.wood, w - 90, d - 90, 85, 55)]
        for i in range(n):
            cx = x + pitch * (i - (n - 1) / 2)
            parts.append(B(stock, pitch - 8, depth, 150, cx, (depth - d) / 2, 285, f"seat_{i}"))
            if back:
                parts.append(B(stock, pitch - 5, 170, 550, cx, (d - 170) / 2, 285))
                if name == "cinema_sofa":
                    parts.append(B(c.leather, 550, 165, 168, cx, (d - 170) / 2, 835))
        for side, t in ((-1, left), (1, right)):
            if t:
                parts.append(
                    B(stock, t, d, 550 if arms == "C" else 340, x=side * (w - t) / 2, z=285)
                )
                if name == "cinema_sofa":
                    parts.append(rod(c.iron, "z", 12, 90, x=side * (w - t) / 2, y=-325, z=625))
        g.product(name, int(w * d * 0.028), *parts, target=("sit", 5, (0, 0, 1)))
    return g.arrange()


def _chests():
    designs = {}
    add = c.register(designs, "bedroom", "bedroom_storage")
    for name, cols, rows, w, d, material, handle in (
        ("bedside_drawer", 1, 1, 460, 390, c.wood, c.brass),
        ("campaign_chest", 1, 3, 830, 480, c.leather, c.brass),
        ("lingerie_chest", 1, 6, 420, 455, c.wood, c.iron),
        ("double_dresser", 2, 3, 1360, 500, c.white, c.wood),
        ("low_credenza", 3, 2, 1680, 450, c.wood, c.iron),
        ("apothecary_chest", 4, 4, 1160, 400, c.wood, c.brass),
        ("night_drawers", 1, 2, 415, 405, c.white, c.brass),
        ("wide_tallboy", 2, 5, 1060, 510, c.wood, c.steel),
    ):
        shelf = 220 if rows == 1 else 0
        h = rows * 190 + shelf
        pitch = (w - 20) / cols
        parts = [
            *feet(c.iron, w - 40, d - 30, 98, 38),
            B(material, w, d, 20, z=98),
            B(material, w + 20, d + 20, 28, z=118 + h, name="top"),
            B(material, w - 40, 12, h, y=d / 2 - 6, z=118),
            *row(2, w - 20, B(material, 20, d, h, z=118)),
        ]
        if shelf:
            parts.append(B(material, w - 40, d - 12, 18, y=-6, z=320))
        for col in range(cols):
            for level in range(rows):
                x = pitch * (col - (cols - 1) / 2)
                z = 122 + 190 * level
                width = pitch - 25
                y = -d / 2
                drawer = (
                    B(handle, min(138, width / 2), 25, 26, x, y - 12.5, z + 80),
                    B(material, width, 18, 182, x, y + 9, z),
                    B(c.wood, width - 10, d - 44, 12, x, -4, z + 6),
                    *row(2, width - 22, B(c.wood, 12, d - 44, 120, x, -4, z + 18)),
                    B(c.wood, width - 34, 12, 120, x, d / 2 - 32, z + 18),
                )
                parts.append(
                    Motion(f"drawer_{col}_{level}", (0, -1, 0), d * 0.7, 2200, drawer, 0.6)
                )
        add(name, 0, "pull store", *parts)
    return designs


FIXTURES = {**_beds(), **_chests()}
GROUPS = (_bedding(), _sections())
