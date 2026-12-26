"""Workstation cabinetry and fixed countertop equipment, dimensions in mm."""

from dataclasses import replace
from math import pi

from .casework import Cabinet
from .living_cases import PULLS, WOODS
from .motion200 import Design
from .originals import bay
from .parts import orbit

SIDES = (-1, 1)
BASES = (
    ("supply", 390, "left2 drawer1", 448, "drawer1 open1"),
    ("flat_file", 478, "drawer1 drawer1 drawer1", 413, "right1"),
    ("thread", 413, "split1 drawer2 open1", 475, "open2 drawer1"),
    ("tool", 431, "open1 left2", 593, "pair1"),
    ("book", 538, "drawer1 open1", 380, "open1 open1"),
    ("double", 544, "left1", 516, "right1 drawer1"),
    ("cubby", 445, "open1 drawer1", 486, "right2 open1"),
    ("archive", 470, "drawer2 split1", 421, "drawer1 drawer1"),
    ("stock", 555, "pair1", 520, "open1 right2"),
    ("locker", 410, "left1", 401, "right1"),
)


class SewingDesign(Design):
    mechanisms = ("hinge", "slide")
    interactions = ("sew", "feed", "turn", "open", "close", "pull", "place")


PACKS = {}
FIXTURES = {}
OPTIONS = {}
for pack, group, setting, kind, depth, height, options in (
    (
        "sewing100",
        "sewing_desks",
        "home",
        "sewing_desk",
        683,
        754,
        "spool_tree quilting_arm sewing_light notions_box twin_spool pattern_board fabric_bar thread_shelf hoop_rack bobbin_board",
    ),
    (
        "musicians100",
        "production_desks",
        "office",
        "music_desk",
        762,
        735,
        "nearfield twin_display mixing_board rack_bays booth_speakers laptop stand_mic wide_display sound_panel meter_bridge",
    ),
    (
        "florists100",
        "floral_counters",
        "shop",
        "floral_counter",
        615,
        852,
        "bouquet twin_buckets trough vase_trio shelf_stand basket_tier flower_cart corner_display window_box tall_stem",
    ),
    (
        "baristas100",
        "coffee_counters",
        "kitchen",
        "coffee_counter",
        672,
        889,
        "cup_rail bean_mill twin_mills menu_board cup_shelves hot_water pod_tower syrup_rack cafe_sign serving_shelf",
    ),
):
    names = []
    for i, (base, u, left, v, right) in enumerate(BASES):
        for j, option in enumerate(options.split()):
            name = f"{option}_{base}_{kind}"
            names.append(name)
            OPTIONS[name] = (kind, j)
            desk = kind.endswith("_desk")
            middle = bay(
                808 if desk else 369,
                "empty1"
                if desk
                else "open1 drawer1"
                if kind == "coffee_counter"
                else "open1 open1",
            )
            bays = (bay(u, left), middle, bay(v, right))
            spec = (SewingDesign if kind == "sewing_desk" else Design)(
                u + v + middle.share,
                depth,
                height,
                110 if desk else 61,
                WOODS[i],
                "flat" if desk else "counter",
                PULLS[i],
                bays,
            )
            FIXTURES[name] = (group, setting, spec)
    PACKS[pack] = tuple(names)


class Workstation(Cabinet):
    machine = ()

    def asset(self, name):
        asset = super().asset(name)
        if not self.machine:
            return asset
        parts = tuple(
            replace(p, name="machine_" + p.name) if i in self.machine else p
            for i, p in enumerate(asset.parts)
        )
        return replace(asset, parts=parts)

    def bay(self, x, w, h, z, tiers):
        if tiers == (("empty", 1),):
            # The joint-free center spans the two pedestals. Keep the floor clear.
            self.box(self.c, x, self.d - 38, h - 116, w + 2, 24, 199, 3)
        else:
            super().bay(x, w, h, z, tiers)


def sewing(m, w, d, h, j):
    b, c = m.box, m.cylinder
    y = 286
    paint = ("opal", "mint", "azure", "white", "blackmetal")[j % 5]
    first = len(m.shapes)
    b(paint, 0, y, h + 42, 516, 227, 84, 17)
    b(paint, 152, y, h + 211, 164, 188, 287, 27)
    b(paint, 4, y, h + 342, 442, 175, 117, 32)
    b(paint, -157, y, h + 271, 106, 157, 142, 25)
    m.badge("screen", (145, y - 95, h + 280), (112, 14, 66), "A  3.5")
    b("iron", 0, y - 113, h + 22, 482, 4, 7)
    for k, control in enumerate(("tension", "stitch_length", "stitch_width")):
        x = 103 + 44 * k
        m.link = control
        c("iron", x, y - 105, h + 183, 13, 22, "y")
        b("opal", x, y - 116, h + 191, 3, 3, 7)
        m.joint((x, y - 117, h + 194), (0, -1, 0), pi, (x, y, h + 183))
    m.link = "handwheel"
    c("chrome", 251, y, h + 319, 54, 34, "x")
    c("black", 270, y, h + 319, 30, 14, "x")
    c("opal", 269, y, h + 360, 6, 5, "x")
    m.joint((271, y, h + 360), (1, 0, 0), 2 * pi, (251, y, h + 319))
    m.link = "needle"
    c("steel", -157, y, h + 197, 5, 98)
    c("chrome", -157, y, h + 132, 1.7, 35)
    b("iron", -157, y, h + 153, 16, 13, 13)
    # Upper rod and foot shank telescope into bores in the head.
    m.trim.add(len(m.shapes) - 3)
    m.joint((-157, y, h + 116), (0, 0, -1), 0.0305)
    m.link = "presser_foot"
    for x in (-167, -147):
        b("steel", x, y, h + 89, 8, 42, 4)
    b("steel", -157, y + 16, h + 90, 26, 9, 6)
    m.trim.add(c("chrome", -157, y + 16, h + 153, 4, 126))
    m.joint((-147, y - 19, h + 89), (0, 0, 1), 0.016)
    m.link = "fabric_feed"
    # Leave a 4 mm piercing channel in the collision proxy only.
    for x in (-201.5, -112.5):
        b("denim", x, y - 30, h + 85.5, 85, 144, 3)
    m.trim.add(b("denim", -157, y - 30, h + 85.5, 4, 144, 3))
    b("flax", -237, y - 30, h + 86.0, 7, 143, 3)
    m.joint((-201, y - 101, h + 86), (0, 1, 0), 0.06)
    for k, x in enumerate([61, 147] if j == 4 else [93]):
        m.link = "thread_spool" if not k else "second_spool"
        c("iron", x, y, h + 436, 8, 71)
        c("plum", x, y, h + 433, 27, 53)
        b("flax", x + 21, y, h + 460, 9, 6, 3)
        m.joint((x + 24, y, h + 460), (0, 0, 1), pi, (x, y, h + 436))
    m.machine = range(first, len(m.shapes))
    if j in (0, 7, 9):
        x = -w * 0.337
        b(m.c, x, d - 73, h + 241, 410, 34, 486)
        for row in range(2 + j // 5):
            level = h + 65 + row * 145
            b(m.c, x, d - 153, level, 410, 157, 18)
            for k in range(3 + j % 3):
                m.begin("supply_spool")
                u = x + (k - (2 + j % 3) / 2) * 73
                c(
                    ("denim", "plum", "canvas", "sage", "flax")[k],
                    u,
                    d - 156,
                    level + 54.5,
                    28,
                    84,
                )
                for off in (12, 97):
                    c("maple", u, d - 156, level + off, 31, 6)
                m.joint((u, d - 183, level + 54), (0, -1, 0), 0.063)
        if j == 9:
            b(m.c, x, d - 156, h + 486, 442, 192, 24)
    if j in (1, 5, 6):
        for s in SIDES:
            b("iron", w * 0.36 * s, d - 47, h + 332, 28, 28, 666)
        if j == 6:
            m.link = "fabric_roll"
            c("oak", 0, d - 47, h + 649, 19, w * 0.72 - 28, "x")
        else:
            c("oak", 0, d - 47, h + 649, 19, w * 0.74, "x")
        if j == 6:
            c("denim", 0, d - 47, h + 649, 68, w * 0.49, "x")
            b("flax", 0, d - 111, h + 649, w * 0.48, 12, 15)
            m.joint((0, d - 111, h + 649), (1, 0, 0), pi, (0, d - 47, h + 649))
        if j == 5:
            b("cork", 0, d - 53, h + 411, w * 0.71, 28, 482)
        if j == 1:
            b("ash", -w * 0.36, d - 222, h + 640, 47, 380, 45)
    if j == 2:
        c("iron", -468, y, h + 264, 16, 528)
        c("iron", -336, y, h + 527, 16, 264, "x")
        m.link = "lamp_shade"
        c("brass", -204, y, h + 486, 79, 50)
        c("opal", -204, y, h + 458, 67, 11)
        b("iron", -138, y, h + 464, 15, 15, 17)
        m.joint((-138, y, h + 464), (0, 0, 1), pi, (-204, y, h + 486))
    if j == 3:
        b(m.c, 479, y, h + 6, 321, 267, 12)
        b(m.c, 479, y, h + 188, 321, 267, 12)
        for side in (-1, 1):
            b(m.c, 479 + side * 154, y, h + 97, 13, 267, 174)
        for k in range(3):
            z = h + 40 + 56 * k
            m.begin("notions")
            b(m.c, 479, y - 127, z, 290, 15, 52)
            b("ash", 479, y, z - 20, 284, 246, 10)
            for side in (-1, 1):
                b("ash", 479 + 137 * side, y, z, 10, 246, 44)
            b("ash", 479, y + 119, z, 280, 10, 44)
            b("brass", 479, y - 143, z, 76, 21, 14)
            m.joint((479, y - 152, z), (0, -1, 0), 0.184)
    if j == 8:
        for k in range(3):
            r = 101 + 18 * k
            m.begin("hoop")
            m.ring("oak", 427 + 82 * k, y + k * 42, h + r, r, 32, r - 12, "y")
            m.joint((427 + 82 * k, y + k * 42, h + 2 * r), (0, 0, 1), 0.21)


def music(m, w, d, h, j):
    b, c = m.box, m.cylinder
    n = 21 + 7 * (j % 3)
    b("powder", 0, 136, h + 35, n * 22 + 85, 229, 72, 12)
    for k in range(n):
        x = (k - (n - 1) / 2) * 22
        b("white", x, 101, h + 75, 21, 153, 17)
        if k % 7 not in (2, 6):
            b("black", x + 11, 129, h + 86, 13, 98, 20)
    level = h + 179 if j in (0, 1, 3, 7, 9) else h
    if level > h:
        for s in SIDES:
            b(m.c, s * w * 0.331, d - 206, h + 89, 38, 310, 181)
        b(m.c, 0, d - 206, level - 12, w * 0.86, 342, 26)
    if j in (0, 1, 4, 5, 7, 8):
        for s in SIDES:
            x = s * w * 0.334
            ht = 491 if j == 4 else 318
            b("blackmetal", x, 512, level + ht / 2, 207, 221, ht + 2, 14)
            for k in range(3 if j == 4 else 2):
                r = 46 if not k else 78
                z = level + ht - 74 - 158 * k
                c("powder", x, 398, z, r, 21, "y")
                c("black", x, 386, z, r * 0.41, 15, "y")
    if j in (0, 1, 5, 7):
        for x in [-223, 223] if j == 1 else [0]:
            t = 271 if j == 5 else 327
            width = {0: 510, 1: 440, 5: 392, 7: 732}[j]
            b("iron", x, 586, level + 81, 55, 38, 168)
            b("black", x, 558, level + t * 0.65, width, 39, t, 12)
            b("screen", x, 537, level + t * 0.65, width - 23, 9, t - 27)
            if j == 5:
                b("steel", x, 426, level + 12, width, 296, 25)
    if j in (2, 3, 9):
        for x in [-328, 328] if j == 3 else [0]:
            b("iron", x, 457, level + 66, 512, 288, 136, 9)
            for k in range(8):
                a = x - 210 + 60 * k
                b("black", a, 435, level + 134, 9, 133, 9)
                b("opal", a, 405 + 27 * (k % 3), level + 143, 32, 16, 17)
                c("chrome", a, 538, level + 143, 16, 24)
        if j == 9:
            m.badge("blackmetal", (0, 592, level + 194), (679, 74, 161), "L     -20  -10  0     R")
    if j == 6:
        c("black", 440, 446, h + 16, 111, 33)
        c("chrome", 440, 446, h + 240, 13, 470)
        m.oval("mesh", 440, 446, h + 498, 97, 92, 162)
    if j == 8:
        for k in range(9):
            b("denim", (k - 4) * 82, 666, h + 297, 81, 88, 596, 27)


def floral(m, w, d, h, j):
    b = m.box
    n = (1, 2, 3, 3, 4, 4, 2, 3, 5, 2)[j]
    if j in (2, 8):
        b("oak", 0, 275, h + 96, 1120, 284, 194, 6)
    if j in (4, 5, 6, 7):
        height = (249, 317, 169, 232)[j - 4]
        span = w * 0.85 if j != 7 else w * 0.53
        for s in SIDES:
            b(m.c, s * span * 0.44, 416, h + height / 2, 33, 241, height + 2)
        b(m.c, 0, 416, h + height, span, 255, 28)
        if j == 6:
            for s in SIDES:
                m.ring("blackmetal", s * span * 0.42, 278, h + 106, 111, 36, 79, "y")
    for k in range(n):
        raised = j in (4, 5, 6, 7) and (k % 2 or j in (4, 6))
        x = (k - (n - 1) / 2) * (w * 0.66 / max(2, n - 1))
        y = 416 if raised else 171 if j in (5, 7) else 275
        z = h + height + 12 if raised else h + 185 if j in (2, 8) else h
        r = 144 if j == 0 else 83 if j in (3, 8) else 111
        t = 413 if j == 9 else 228 + 43 * (k % 2)
        m.turn(
            ("steel", "celadon", "terracotta", "brass")[j % 4],
            x,
            y,
            z - 1,
            [(0, 0), (r * 0.66, 0), (r, t), (r - 6, t), (r * 0.68, 15), (0, 15)],
        )
        for a, u in orbit(5 if j == 0 else 3, r * 0.93):
            top = z + t + 102 + (81 if k % 2 else 0) + a * 0.34
            m.tube("moss", 6, (x, y, z + 8), (x + a, y + u, top))
            m.oval("leaf", x + a * 0.86, y + u * 0.86, top - 68, 66, 27, 94)
            m.oval(
                ("blush", "umber", "white", "e5a029")[(k + j) % 4],
                x + a,
                y + u,
                top,
                94,
                94,
                92,
                6,
                0.17,
            )


def coffee(m, w, d, h, j):
    b, c = m.box, m.cylinder
    x = -w * 0.19
    b("blackmetal", x, 275, h + 39, 522, 424, 81, 17)
    b("steel", x, 416, h + 243, 517, 159, 416, 22)
    b("iron", x, 288, h + 415, 548, 416, 158, 31)
    b("chrome", x, 78, h + 407, 489, 18, 85)
    for s in SIDES:
        u = x + s * 122
        c("black", u, 192, h + 317, 72, 57)
        c("chrome", u, 192, h + 276, 49, 37)
        c("walnut", u, 100, h + 298, 16, 178, "y")
        c("black", u, 66, h + 408, 24, 19, "y")
        c("opal", u, 179, h + 135, 49, 114)
        m.loop("opal", u + 49, 179, h + 141, 60, 72, 8, "y")
    c("opal", x, 64, h + 408, 36, 18, "y")
    if j in (0, 3, 4, 7, 8, 9):
        for s in SIDES:
            b(m.c, w * 0.43 * s, d - 58, h + 403, 41, 48, 812)
        b(m.c, 0, d - 106, h + 795, w * 0.91, 192, 32)
        if j in (3, 8):
            m.badge(
                "powder",
                (0, d - 68, h + 657),
                (w * 0.862, 28, 253),
                "COFFEE" if j == 3 else "ESPRESSO   /   TEA",
            )
        if j in (0, 4, 8):
            for k in range(5 if j == 0 else 3):
                u = (k - (2 if j == 0 else 1)) * 202
                c("brass", u, d - 152, h + 731, 7, 102)
                c("ceramic", u, d - 152, h + 652, 54, 105)
                m.loop("ceramic", u + 54, d - 152, h + 652, 68, 57, 9, "y")
        if j in (4, 7, 9):
            b(m.c, w * 0.245, d - 161, h + 384, w * 0.4, 286, 28)
            b(m.c, w * 0.421, d - 161, h + 191, 33, 253, 387)
            if j != 9:
                for k in range(4):
                    u = w * 0.11 + 113 * k
                    c("opal" if j == 4 else "oliveglass", u, d - 166, h + 471, 47, 149)
                    if j == 7:
                        c("brass", u, d - 166, h + 569, 14, 57)
    if j in (1, 2, 5, 6):
        for u in [211, 451] if j == 2 else [316]:
            c("black", u, 299, h + 23, 115, 49)
            c("steel", u, 299, h + 182, 79 if j != 5 else 109, 306)
            if j in (1, 2):
                m.turn(
                    "smoke", u, 299, h + 326, [(0, 0), (41, 0), (116, 136), (116, 218), (0, 218)]
                )
                c("black", u, 299, h + 545, 121, 17)
                b("iron", u, 214, h + 216, 65, 123, 83, 12)
            elif j == 5:
                c("black", u, 162, h + 213, 23, 123, "y")
            else:
                for k in range(5):
                    c("copper", u, 299, h + 349 + k * 28, 90, 29)


def fixture(name):
    m = Workstation(FIXTURES[name][2])
    kind, j = OPTIONS[name]
    builder = {
        "sewing_desk": sewing,
        "music_desk": music,
        "floral_counter": floral,
        "coffee_counter": coffee,
    }[kind]
    builder(m, m.spec.width, m.d, m.spec.height, j)
    return m


def sewing_setup(name, *, sideways_mm=0, forward_mm=0):
    """Place the machine on the worktop before starting a native simulation.

    Offsets are absolute from the named desk's rest pose. The tool remains
    anchored in the selected position while its links and storage operate.
    """
    if name not in OPTIONS or OPTIONS[name][0] != "sewing_desk":
        raise ValueError("Expected a Craft sewing desk")
    right = {3: 40, 8: 60}.get(OPTIONS[name][1], 140)
    if not -140 <= sideways_mm <= right or not 0 <= forward_mm <= 145:
        raise ValueError("Machine outside the clear work area")
    asset = fixture(name).asset(name)

    def move(xyz):
        x, y, z = xyz
        return x + sideways_mm / 1000, y - forward_mm / 1000, z

    def machine(part):
        return part.name.startswith("machine_")

    links = {p.link for p in asset.parts if machine(p)}
    return replace(
        asset,
        parts=tuple(replace(p, center=move(p.center)) if machine(p) else p for p in asset.parts),
        joints=tuple(
            replace(j, handle=move(j.handle), pivot=move(j.pivot) if j.pivot else None)
            if j.name in links
            else j
            for j in asset.joints
        ),
    )
