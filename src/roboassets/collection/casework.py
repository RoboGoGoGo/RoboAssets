"""Anchored case furniture with independent moving links. Local front faces -Y.

Coordinates are millimetres from the front of the carcass. Positive Z is up.
Every link uses the same rest frame as the fixed structure.
"""

import numpy as np

from ..model import Asset, Joint, Part
from .housewares import board, corners, rail, rim, slab, vessel
from .motion200 import Design
from .parts import Model, finish

STEEL = "steel"
DARK = "blackmetal"
PALE = "edece5"
OVENS = {"oven", "convection", "induction", "gas", "ceramic", "radiant", "burners"}
MICROS = {"keypad", "dials", "under", "inset", "convectionwave"}
WASHERS = {"washer", "washpanel"}
VANITIES = {"basin", "basinframe", "vessel"}


class Cabinet(Model):
    def __init__(self, design: Design):
        super().__init__()
        self.spec = design
        self.c = design.finish
        self.style = design.style
        self.d = design.depth - 24
        self.joints = []
        self.links = []
        self.link = "fixed"
        self.trim = set()
        self.build()

    def add(self, *args):
        self.links.append(self.link)
        return super().add(*args)

    def asset(self, name):
        # Convert once, keeping the visual node suffix aligned with the mesh recipe.
        parts = []
        for i, (shape, link) in enumerate(zip(self.shapes, self.links, strict=True)):
            size = np.asarray(shape.size) / 1000
            pos = np.asarray(shape.center) / 1000
            pos[1] -= self.d / 2000
            bevel = shape.data[0] / 1000 if shape.kind == "box" else min(size) * 0.18
            # Coarse effective densities include voids in panel stock and upholstery.
            density = 440 if shape.material not in ("glass", "mirror", STEEL) else 825
            if shape.material in ("sage", "flax"):
                density = 48
            mass = (
                max(0.004, float(np.prod(size)) * density)
                if link != "fixed" and i not in self.trim
                else 0
            )
            parts.append(
                Part(
                    f"{shape.kind}_{i}",
                    pos,
                    size,
                    finish(shape.material),
                    link,
                    mass,
                    collision=i not in self.trim,
                    bevel=bevel,
                    round_axis=shape.data[0] if shape.kind == "cylinder" else None,
                )
            )
        return Asset(name, parts, tuple(self.joints))

    def begin(self, action):
        self.link = f"{action}_{len(self.joints) + 1}"

    def joint(self, point, axis, travel, pivot=None):
        def metric(v):
            x, y, z = v
            return x / 1000, (y - self.d / 2) / 1000, z / 1000

        self.joints.append(
            Joint(
                self.link,
                axis,
                travel,
                metric(point),
                metric(pivot) if pivot else None,
                damping=1.8 if pivot else 6,
                resistance=0.28 if pivot else 1.4,
            )
        )
        self.link = "fixed"

    def detail(self, *args):
        self.trim.add(board(self, *args))

    def build(self):
        spec = self.spec
        w, h, z, c, d, s = spec.width, spec.height, spec.base, self.c, self.d, self.style
        if z:
            if s == "wheels":
                for x, y in corners(w - 85, d - 85):
                    self.cylinder("rubber", x, d / 2 + y, 22, 22, 32, "x")
                    self.cylinder(STEEL, x, d / 2 + y, 22, 11, 34, "x")
                    board(self, DARK, x, y + d / 2, (z + 26) / 2, 28, 21, z - 24)
            elif (z > 96 and s not in WASHERS) or s in ("glass", "metal", "table", "upholstered"):
                metal = s in ("metal", "glass") or c == "black_walnut"
                a = 21 if metal else 37
                for x, y in corners(w - 2 * a, d - 2 * a):
                    board(self, DARK if metal else c, x, y + d / 2, (z + 1) / 2, a, a, z + 1, 4)
                if s == "table" and z > 340:
                    board(self, c, 0, d / 2, 78, w - 38, d - 38, 19)
            else:
                board(
                    self,
                    DARK if s in WASHERS or s in OVENS else c,
                    0,
                    d * 0.55,
                    z / 2,
                    w - 36,
                    d * 0.84,
                    z,
                    2,
                )
        if s in VANITIES:
            h -= 128 if s == "vessel" else 47
        if s == "upholstered":
            h -= 96
        if s in ("gas", "burners"):
            h -= 37
        x = -w / 2
        total = sum(b.share for b in spec.bays)
        for bay in spec.bays:
            width = w * bay.share / total
            self.bay(x + width / 2, width, bay.height or h, z, bay.tiers)
            x += width
        if s in VANITIES:
            self.sink(w, h)
        if s in OVENS and s not in ("oven", "convection"):
            self.cooktop(w, h)
        if s in ("fridge", "wine") or s in WASHERS:
            board(self, DARK, 0, d * 0.1, z / 2, w - 40, d * 0.12, z - 5)
            for i in range(1, 5):
                self.detail("iron", 0, d * 0.04, z * i / 5, w - 56, 6, min(7, z * 0.1))
        if s == "light":
            self.detail("opal", 0, -21, h - 5, w - 12, 38, 12)
        if s in ("rim", "slats"):
            board(self, c, 0, d / 2 - 7, h - 1, w + 20, d + 42, 17, 4)
        if s == "slats":
            for i in range(8):
                board(self, c, 0, 43 + i * (d - 87) / 7, z + 35, w - 28, 37, 15)
        if s == "upholstered":
            board(self, c, 0, 1, (z + h) / 2, w, 25, h - z, 9)
            self.begin("lid")
            board(self, c, 0, d / 2 - 8, h + 48, w + 10, d + 42, 95, 39)
            board(self, "stained_wood", 0, d / 2 - 5, h + 8, w - 6, d + 15, 15, 6)
            self.detail(c, 0, d / 2 - 8, h + 28, w + 12, d + 44, 12, 6)
            self.joint((0, -25, h + 48), (-1, 0, 0), 1.34, (0, d, h))

    def bay(self, x, w, h, z, tiers):
        d, c, s = self.d, self.c, self.style
        t = 13 if w < 400 or d < 170 else 18
        top = 0 if s == "upholstered" else 19
        if s == "counter":
            top = 31
        side_height = h - z - top - 18
        center = z + 18 + side_height / 2
        for sign in (-1, 1):
            side = x + sign * (w - t) / 2
            board(self, "glass" if s == "glass" else c, side, d / 2, center, t, d, side_height)
            if s == "glass":
                for y in (6, d - 6):
                    self.detail(c, side, y, center, t + 1, 14, side_height)
        back = "glass" if s == "glass" else "screen" if s in OVENS or s == "wine" else c
        board(self, back, x, d - 7, center, w - 2 * t + 2, 12, side_height)
        board(self, c, x, d / 2, z + 9, w, d, 18)
        if top:
            cap = "white_oak" if s in ("counter", "mesh") else c
            if (
                not isinstance(self.spec, Design)
                or len(self.spec.bays) == 1
                or any(b.height for b in self.spec.bays)
            ):
                board(self, cap, x, d / 2 - 8, h - top / 2, w, d + 18, top, 3)
            elif abs(x - w / 2 + self.spec.width / 2) < 0.001:
                board(self, cap, 0, d / 2 - 8, h - top / 2, self.spec.width, d + 18, top, 3)
        free = h - z - 18 - top
        height = free / sum(weight for _, weight in tiers)
        bottom = z + 18
        for i, (kind, weight) in enumerate(tiers):
            span = weight * height
            if i:
                board(self, c, x, d / 2, bottom, w - 2 * t + 2, d - 3, 12)
            self.tier(kind, x, w - 2 * t, bottom + span / 2, span)
            bottom += span

    def tier(self, kind, x, w, z, h):
        s, c, d = self.style, self.c, self.d
        if kind == "fascia":
            self.controls(x, w, z, h)
            return
        if kind in ("drawer", "split", "pullout"):
            if kind == "split":
                for side in [-1, 1]:
                    self.drawer(x + side * w / 4, w / 2, z, h, False)
            else:
                self.drawer(x, w, z, h, kind == "pullout")
            return
        if kind == "bench":
            return
        if s in OVENS | MICROS | WASHERS or s == "wine":
            self.interior(x, w, z, h)
        elif kind != "tilt":
            glass = kind in ("glazed", "glass", "window") or s in ("glass", "fridge", "wire")
            wardrobe = self.spec.height > 1500 and d >= 455 and h > 1250 and s != "fridge"
            count = 1 if wardrobe else max(0, int(h / (243 if d < 190 or s == "fridge" else 365)))
            for i in range(count):
                level = z + h * 0.34 if wardrobe else z - h / 2 + (i + 1) * h / (count + 1)
                board(
                    self,
                    "glass" if glass else c,
                    x,
                    d / 2 + 6,
                    level,
                    w + 1,
                    d - 33,
                    8 if glass else 15,
                )
                if glass:
                    self.detail(STEEL, x, 22, level, w, 5, 9)
            if wardrobe:
                self.cylinder(STEEL, x, d / 2, z + h * 0.28, 12, w + 1, "x")
        if kind == "open":
            return
        if kind == "bypass":
            for sign in (-1, 1):
                self.begin("slider")
                xp = x + sign * (w / 4 - 3)
                y = -14 if sign == 1 else -78
                self.panel(xp, y, z, w / 2 + 4, h - 6, "glass" if s == "panes" else "plain")
                point = self.pull(xp + sign * (w / 4 - 55), y, z, w / 2, True)
                self.joint(point, (-sign, 0, 0), w * 0.44 / 1000)
            for level in [z - h / 2 + 3, z + h / 2 - 3]:
                self.detail("iron", x, -41, level, w + 8, 99, 5)
        elif kind in ("tilt", "drop", "lift", "window"):
            up = kind in ("lift", "window")
            self.begin({"window": "lift"}.get(kind, kind))
            self.panel(
                x,
                -13,
                z,
                w - 4,
                h - 6,
                "glass" if kind == "window" or s in OVENS | MICROS else "plain",
            )
            if kind == "tilt":
                depth = min(d - 30, h * 0.46)
                low = z - h / 2 + 18
                board(self, c, x, depth / 2 - 2, low, w - 26, depth + 4, 12)
                board(self, c, x, depth - 6, low + h * 0.17, w - 26, 12, h * 0.36)
                for sign in (-1, 1):
                    board(
                        self,
                        c,
                        x + sign * (w / 2 - 18),
                        depth / 2,
                        low + h * 0.18,
                        10,
                        depth,
                        h * 0.37,
                    )
            point = self.pull(x, -13, z + (-1 if up else 1) * (h / 2 - min(52, h * 0.22)), w)
            self.joint(
                point,
                (-1 if up else 1, 0, 0),
                0.68 if kind == "tilt" else 1.52,
                (x, -24, z + (1 if up else -1) * (h / 2 - 3)),
            )
        else:
            pair = kind in ("pair", "glazed")
            width = w / 2 if pair else w
            for sign in (-1, 1) if pair else (1,) if kind == "right" else (-1,):
                self.begin("door")
                xp = x + sign * w / 4 if pair else x
                self.panel(xp, -13, z, width - 4, h - 6, kind)
                if s not in MICROS and s != "fridge":
                    for height in (z - h * 0.34, z + h * 0.34):
                        self.trim.add(
                            self.cylinder(
                                "steel",
                                xp + sign * (width / 2 - 3),
                                -16,
                                height,
                                4,
                                min(43, h * 0.13),
                            )
                        )
                point = self.pull(
                    xp - sign * (width / 2 - min(48, width * 0.27)), -13, z, width, True
                )
                self.joint(point, (0, 0, sign), 1.48, (xp + sign * (width / 2 - 2), -24, z))

    def drawer(self, x, w, z, h, tall):
        d = self.d - 35
        self.begin("pullout" if tall else "drawer")
        self.panel(x, -13, z, w - 4, h - 6, "drawer")
        low = z - h / 2 + 16
        box = "white_oak" if self.c in ("pine_board", "white_oak", "black_walnut") else "dedbd3"
        for i in range(3 if tall else 1):
            level = low + i * h * 0.31
            board(self, box, x, d / 2 - 3, level, w - 26, d + 6, 11)
            rise = min(h * 0.58, 124 if tall else 260)
            board(self, box, x, d - 6, level + rise / 2, w - 26, 12, rise)
            for sign in (-1, 1):
                board(self, box, x + sign * (w / 2 - 19), d / 2, level + rise / 2, 12, d, rise)
                self.detail(STEEL, x + sign * (w / 2 - 11), d / 2, level + 8, 5, d - 12, 12)
                for at in (26, d - 32):
                    self.trim.add(
                        self.cylinder("iron", x + sign * (w / 2 - 9), at, level + 8, 3, 3, "x")
                    )
        if tall:
            board(self, box, x, d - 6, z, w - 26, 12, h - 30)
        point = self.pull(
            x, -13, z if self.spec.hardware not in ("edge", "scoop", "slot") else z + h / 2 - 23, w
        )
        self.joint(point, (0, -1, 0), d * 0.82 / 1000)

    def panel(self, x, y, z, w, h, kind):
        c, s = self.c, self.style
        if s == "glazed" and kind == "drawer":
            kind = "glass"
        if s == "port":
            board(self, c, x, y, z, w, 20, h)
            self.cylinder("iron", x, y - 11, z + h * 0.27, 67, 5, "y")
            self.loop("chrome", x, y - 15, z + h * 0.27, 135, 135, 5, "y")
            return
        mirror = kind == "mirror"
        glass = kind in ("glazed", "glass") or s in MICROS or s == "wine"
        if s in OVENS and kind != "drawer":
            glass = True
        if s == "panels" and h > 1900 and self.spec.depth < 400:
            glass = True
        if mirror and s == "round":
            board(self, c, x, y, z, w, 20, h, 9)
            self.cylinder("mirror", x, y - 12, z, min(w, h) * 0.45, 7, "y", 80)
        elif mirror or glass or s in ("frame", "panels", "basinframe", "bead", "panes"):
            frame = min(51, w * 0.18, h * 0.2)
            if mirror:
                frame = 8 if s in ("light", "flat") else 31
            if s in ("wire", "glass", "reeded"):
                frame = 19
            if s in MICROS | OVENS:
                frame = min(h * 0.24, w * 0.18, 91)
            edge = DARK if s in OVENS | MICROS and (s != "inset") else c
            for sign in [-1, 1]:
                board(self, edge, x + sign * (w - frame) / 2, y, z, frame, 20, h, 2)
                board(self, edge, x, y, z + sign * (h - frame) / 2, w - 2 * frame + 1, 20, frame, 2)
            inner = "mirror" if mirror else "glass" if glass else c
            board(self, inner, x, y + 3, z, w - 2 * frame + 3, 8, h - 2 * frame + 3)
            if s in ("panes", "panels", "bead"):
                for i in range(1, 4):
                    self.detail(c, x, y - 4, z + h * (i / 4 - 0.5), w - 2 * frame + 1, 12, 22)
            if s in OVENS | MICROS:
                self.detail(STEEL, x, y - 10, z - h * 0.44, w, 5, h * 0.09)
                self.detail("iron", x, y - 10, z + h * 0.447, w, 6, h * 0.1)
            if s == "reeded":
                for i in range(-10, 11):
                    self.detail("glass", x + i * (w - 45) / 22, y - 1, z, 7, 7, h - 34)
        else:
            board(self, c, x, y, z, w, 20, h, 5 if s in ("flat", "fridge") else 2)
            if s in ("line", "office", "metal"):
                self.detail("iron" if s == "office" else c, x, y - 10, z + h / 2 - 11, w - 6, 4, 9)
            if s == "metal":
                for i in range(3):
                    self.detail("iron", x, y - 10, z + h * 0.35 - 10 * i, w * 0.33, 3, 4)
            if s in ("ribs", "slat", "mesh"):
                for i in range(15):
                    self.detail(
                        c if s != "mesh" else "iron",
                        x + (i - 7) * w / 16,
                        y - 12,
                        z,
                        w / 36 if s != "mesh" else 4,
                        8,
                        h - 13,
                    )
                if s == "mesh":
                    for i in range(6):
                        self.detail(DARK, x, y - 15, z + (i - 2.5) * h / 7, w - 11, 5, 4)
            if s == "mosaic":
                for i, mat in enumerate(["white_oak", "mirror", "mirror", PALE]):
                    self.detail(mat, x, y - 11, z + h * (i - 1.5) / 4, w - 8, 5, h / 4 - 7)
            if s == "glazed":
                self.detail("glass", x, y - 11, z, w - 35, 6, h - 30)
            if s == "office" or s == "wheels":
                self.cylinder(STEEL, x + w * 0.35, y - 11, z + h * 0.25, 9, 6, "y")
                self.detail(DARK, x + w * 0.35, y - 15, z + h * 0.25, 2, 3, 8)

    def pull(self, x, y, z, w, vertical=False):
        mode = self.spec.hardware
        if mode == "touch":
            return x, y - 11, z
        coat = {
            "silver": "chrome",
            "wood": "maple",
            "gold": "brass",
            "disc": PALE,
            "dot": "steel",
        }.get(mode, DARK)
        if mode in ("slot", "edge", "scoop", "hole"):
            coat = "iron" if mode != "edge" else self.c
            length = min(w * 0.52, 128 if mode == "scoop" else 200)
            if mode == "hole":
                self.cylinder(DARK, x, y - 11, z, 23, 8, "y")
            elif mode == "scoop":
                self.oval(coat, x, y - 11, z, length, 14, 25)
            else:
                board(
                    self,
                    coat,
                    x,
                    y - 10,
                    z,
                    11 if vertical else length,
                    23,
                    length if vertical else 10,
                    4,
                )
            return (x, y - 14, z)
        if mode in ("knob", "wood", "dot", "silver", "gold", "disc"):
            for shift in [0] if vertical or w < 610 else [-w * 0.25, w * 0.25]:
                xp = x + shift
                self.cylinder(coat, xp, y - 14, z, 7, 30, "y")
                self.cylinder(coat, xp, y - 29, z, 17 if mode == "disc" else 13, 10, "y")
            return (xp, y - 29, z)
        length = min(w * 0.58, 370 if self.style in OVENS | WASHERS else 143)
        if self.style in MICROS:
            length = 134
        if self.style == "fridge":
            length = 276
        for sign in (-1, 1):
            self.cylinder(
                STEEL,
                x + (0 if vertical else sign * length / 2),
                y - 20,
                z + (sign * length / 2 if vertical else 0),
                7,
                43,
                "y",
            )
        self.cylinder(
            STEEL if self.style in OVENS | MICROS | WASHERS or self.style == "fridge" else coat,
            x,
            y - 40,
            z,
            9,
            length + 22,
            "z" if vertical else "x",
        )
        return (x, y - 40, z)

    def sink(self, w, h, centers=None, countertop="ceramic"):
        d = self.d
        raised = self.style == "vessel"
        board(self, countertop, 0, d / 2 - 7, h + 9, w + 10, d + 39, 22, 6)
        xs = centers or (
            [-w * 0.17]
            if len(self.spec.bays) > 1 and self.spec.bays[0].share == 2
            else [-w * 0.25, w * 0.25]
            if w > 1200
            else [0]
        )
        for x in xs:
            r = min(184, d * 0.35, w * 0.33)
            vessel(
                self,
                "ceramic",
                [(r * 0.79, 13), (r, 106 if raised else 45)],
                base=24,
                gauge=10,
                pos=(x, d * 0.41, h),
                power=1 if raised else 0.36,
                aspect=0.81,
            )
            slab(self, "chrome", h + 24, 19, 4, x=x, y=d * 0.41)
            height = h + (162 if raised else 129)
            rail(
                self,
                "chrome",
                12,
                (x, d * 0.86, h + 17),
                (x, d * 0.86, height),
                (x, d * 0.57, height),
                (x, d * 0.57, height - 23),
            )
            self.cylinder("chrome", x, d * 0.86, height - 14, 15, 39)
            self.detail("chrome", x, d * 0.86 - 18, height + 6, 18, 60, 7)

    def controls(self, x, w, z, h):
        s = self.style
        if s in MICROS:
            board(self, self.c, x, -10, z, w + 6, 27, h - 4)
            if s == "dials":
                for sign in [-1, 1]:
                    self.cylinder("iron", x, -26, z + sign * h * 0.21, 23, 21, "y")
            else:
                horizontal = w > h
                self.badge(
                    "screen",
                    (x, -22, z if horizontal else z + h * 0.29),
                    (min(117, w * 0.85), 7, 42),
                    "12:35",
                )
                for i in range(12):
                    dx = (
                        (i % 3 - 1) * min(22, w / 4)
                        if not horizontal
                        else (i % 6 - 2.5) * 29 + (-104 if i < 6 else 104)
                    )
                    self.detail(
                        "iron", x + dx, -23, z if horizontal else z + 17 - (i // 3) * 28, 14, 7, 12
                    )
        elif s in OVENS | WASHERS:
            board(self, STEEL if s != "washpanel" else self.c, x, -11, z, w + 6, 29, h - 3)
            self.badge("screen", (x, -24, z), (w * 0.25, 8, h * 0.57), "12:30")
            n = 2 if s in ("induction", "oven", "washpanel") else 4 if s == "convection" else 6
            for i in range(n):
                dx = (-1 if i % 2 else 1) * w * (0.21 + 0.105 * (i // 2))
                self.cylinder("iron", x + dx, -28, z, 17, 17, "y")
                self.cylinder("chrome", x + dx, -38, z, 15, 8, "y")
                self.detail(DARK, x + dx, -42, z + 8, 2, 2, 9)
        else:
            board(self, self.c, x, -12, z, w + 6, 32, h - 6)

    def cooktop(self, w, h):
        d = self.d
        gas = self.style in ("gas", "burners")
        board(self, "iron" if gas else "screen", 0, d / 2, h, w - 6, d - 5, 7)
        for i, (x, y) in enumerate(corners(w * 0.51, d * 0.49)):
            y += d / 2
            r = w * (0.13 if i % 3 else 0.16)
            if gas:
                slab(self, "blackmetal", h + 9, r * 0.66, 13, x=x, y=y)
                rim(self, "iron", h + 19, r, 6, x=x, y=y)
                for a in [-1, 1]:
                    self.detail("iron", x + a * r * 0.88, y, h + 15, r * 0.73, 12, 28)
                    self.detail("iron", x, y + a * r * 0.88, h + 15, 12, r * 0.73, 28)
            else:
                rim(self, "steel", h + 3, r, 2, x=x, y=y)
                if self.style == "induction":
                    self.detail("steel", x, y, h + 3, 38, 2, 2)
                elif i % 2:
                    rim(self, "iron", h + 3, r * 0.66, 2, x=x, y=y)
        if self.style == "burners":
            slab(self, "iron", h + 10, 58, 16, y=d / 2)

    def interior(self, x, w, z, h):
        d = self.d
        if self.style in MICROS:
            slab(self, "glass", z - h / 2 + 15, min(w, d) * 0.39, 14, x=x, y=d / 2)
            self.detail("iron", x, d / 2, z - h / 2 + 6, w + 4, d - 23, 12)
            return
        count = (
            6
            if self.style == "wine"
            else 3
            if self.style in ("oven", "convection", "washer")
            else 2
        )
        for i in range(count):
            level = z - h * 0.38 + h * 0.78 * i / count
            for y in [56, d - 52]:
                board(
                    self, "acacia" if self.style == "wine" else "chrome", x, y, level, w + 4, 15, 17
                )
            for j in range(12):
                xp = x + w * (j - 5.5) / 13
                rail(self, STEEL, 3, (xp, 49, level + 8), (xp, d - 47, level + 8))
                if self.style in WASHERS:
                    rail(self, STEEL, 3, (xp, 55, level + 7), (xp, 55, level + 80))
        if self.style in OVENS:
            self.cylinder("iron", x, d - 16, z, 84, 18, "y")
            for radius in [32, 55, 78]:
                self.loop("chrome", x, d - 8, z, 2 * radius, 2 * radius, 3, "y")
