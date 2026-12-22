"""Work surfaces, storage racks and sliding bins. Local dimensions are millimetres."""

from .access200 import Desk, Vanity
from .casework import DARK, PALE, STEEL, Cabinet
from .housewares import board, rail
from .motion200 import BASKETS


class Access(Cabinet):
    def build(self):
        s = self.style
        a = self.spec
        w, d, h = a.width, self.d, a.height
        if isinstance(a, Desk):
            if a.stroke:
                self.lifting_desk(w, d, h)
            else:
                self.writing_desk(w, d, h)
        elif s in ("rack", "capped", "uprights", "toy"):
            self.rack(w, d, h)
        else:
            super().build()
            if s == "linen":
                for side in (-1, 1):
                    board(self, self.c, side * (w / 2 - 37), d / 2, 76, 25, d - 52, 21)
                for i in range(8):
                    board(self, self.c, 0, 43 + i * (d - 87) / 7, 92, w - 28, 37, 15)
            if s == "grill":
                board(self, STEEL, 0, d / 2 - 12, h + 5, w + 8, d + 35, 14)
                for i in range(12):
                    board(self, DARK, (i - 5.5) * w / 12, d / 2, 85, w / 15, d - 56, 18)
                for y in (38, d - 38):
                    board(self, DARK, 0, y, 76, w - 34, 20, 19)
            if s == "book":
                for i in range(3):
                    board(self, self.c, 0, 44 + i * d / 4, h * (0.5 + i * 0.15), w - 34, 18, 96)
                    board(
                        self,
                        self.c,
                        0,
                        d / 2 + i * d / 8,
                        h * (0.45 + i * 0.15),
                        w - 34,
                        d - 80 - i * d / 4,
                        14,
                    )
            if s == "dual":
                self.cylinder(STEEL, 0, d / 2, h * 0.41, 12, w - 34, "x")
            if s == "green":
                for side in (-1, 1):
                    self.detail("108253", side * (w / 2 - 9), d / 2, h - 187, 20, d + 4, 342)
                self.detail("108253", 0, d - 11, h - 187, w - 30, 7, 345)
                self.detail("108253", 0, d / 2 - 8, h - 9, w + 3, d + 21, 22)
                self.detail("108253", 0, d / 2, h - 352, w, d + 4, 15)

    def sink(self, w, h):
        if isinstance(self.spec, Vanity):
            return super().sink(w, h, self.spec.centers, self.spec.countertop)
        super().sink(w, h)

    def pull(self, x, y, z, w, vertical=False):
        if self.spec.hardware == "touch":
            return (x, y, z)
        if self.style == "labels":
            self.detail(STEEL, x, y - 10, z + 24, 86, 7, 25)
            self.detail("fff9eb", x, y - 14, z + 24, 74, 2, 17)
            z -= 11
        return super().pull(x, y, z, w, vertical)

    def tier(self, kind, x, w, z, h):
        if kind == "empty":
            return
        if kind == "rail":
            length = w + 2
            level = z + h * 0.31
            self.cylinder(STEEL, x, self.d / 2, level, 13, length, "x")
            for sign in (-1, 1):
                self.detail(self.c, x + sign * (w / 2 - 6), self.d / 2, level, 14, 39, 44)
            board(self, self.c, x, self.d / 2, z + h * 0.4, length, self.d - 11, 17)
            return
        super().tier(kind, x, w, z, h)

    def rack(self, w, d, h):
        spec = self.spec
        # Bins ride between uprights on side runners. Keep the mouths of
        # the trays open and leave the front clear throughout their stroke.
        toy = self.style == "toy"
        closet = self.style == "uprights"
        c = self.c
        inset = 17 if toy or closet else 21
        n = len(spec.bays)
        for i, bay in enumerate(spec.bays):
            x = w * ((i + 0.5) / n - 0.5)
            height = bay.height or h
            inner = w / n - 2 * inset
            for side in [-1, 1]:
                xp = x + side * (inner + inset) / 2
                if toy:
                    board(self, c, xp, d / 2, height / 2, inset, d, height - 34)
                elif closet:
                    board(self, c, xp, d - 12, height / 2, inset, 24, height, 3)
                else:
                    for y in (11, d - 11):
                        board(self, c, xp, y, height / 2, inset, 21, height, 3)
                        self.detail(DARK, xp, y, 5, 22, 22, 8)
                    for level in (18, height - 16):
                        board(self, c, xp, d / 2, level, 17, d - 33, 19)
            if toy:
                for level in (8.5, height - 8.5):
                    board(self, c, x, d / 2, level, w / n, d, 17)
            else:
                for level in (22, height - 21):
                    board(self, c, x, d - 10, level, w / n, 16, 18)
                    if not closet:
                        board(self, c, x, 10, level, w / n - 24, 16, 18)
                if self.style == "capped":
                    board(self, c, x, d / 2, height - 5, w / n + 3, d + 2, 11)
            base = max(27, spec.base)
            unit = (height - base - 34) / sum(v for _, v in bay.tiers)
            for kind, weight in bay.tiers:
                span = unit * weight
                if kind in BASKETS:
                    self.basket(kind, x, inner, base, span)
                else:
                    level = base + span - 11
                    board(self, c, x, d / 2, level, inner + 7, d - 12, 15)
                    if kind == "rail":
                        for sign in (-1, 1):
                            board(
                                self, c, x + sign * (inner / 2 - 10), d / 2, level - 38, 11, 28, 65
                            )
                        self.cylinder(STEEL, x, d / 2, level - 63, 12, inner, "x")
                base += span

    def basket(self, kind, x, w, low, h):
        d = self.d
        height = h - 35
        wire = kind in ("wire", "mesh")
        lip = low + h - 20
        half = w / 2 - 14
        for side in (-1, 1):
            board(self, self.c, x + side * (w / 2 - 5), d / 2, lip - 12, 16, d - 8, 10)
        self.begin("basket" if wire else "bin")
        color = {"blue": "84c7dc", "lilac": "b6a5d6", "crate": "pine_board"}.get(
            kind, self.c if wire else PALE
        )
        if wire and self.style == "toy":
            color = "powder"
        thick = 5 if wire else 10
        board(self, color, x, d / 2, lip - height, half * 2, d - 32, thick, 3)
        for sign in (-1, 1):
            y = d / 2 + sign * (d / 2 - 19)
            board(self, color, x, y, lip, w - 12, 15, 12, 5)
            board(self, color, x + sign * (w / 2 - 11), d / 2, lip, 11, d - 32, 10, 4)
            if wire:
                # Cross wires are visual detail. A thin clear panel behind
                # them represents the contact envelope of the fine grid.
                pitch = 16 if kind == "mesh" else 32
                for i in range(1, int(half * 2 / pitch) + 1):
                    xx = x + half * (2 * i / (int(half * 2 / pitch) + 1) - 1)
                    self.detail(color, xx, y + sign * 2, lip - height / 2, 3, 4, height + 1)
                for i in range(1, int(height / pitch) + 1):
                    self.detail(
                        color,
                        x,
                        y + sign * 3,
                        lip - height * i / (int(height / pitch) + 1),
                        half * 2,
                        3,
                        3,
                    )
                for k in range(1, 10):
                    self.detail(
                        color,
                        x + sign * (half - 1),
                        16 + (d - 32) * k / 10,
                        lip - height / 2,
                        4,
                        3,
                        height + 2,
                    )
            panel = "glass" if wire else color
            board(self, panel, x, y, lip - height / 2, half * 2, thick, height, 2)
            board(
                self,
                panel,
                x + sign * (half - thick / 2),
                d / 2,
                lip - height / 2,
                thick,
                d - 35,
                height,
                2,
            )
            if kind == "crate":
                self.detail("maple", x, y + sign * 5, lip - height / 2, half * 2, 6, 26)
            elif not wire:
                self.detail(color, x, y + sign * 6, lip - 11, half * 1.3, 15, 21, 7)
        self.joint((x, 14, lip), (0, -1, 0), (d - 60) * 0.00086)

    def lifting_desk(self, w, d, h):
        spec = self.spec
        s = spec.style
        c = spec.frame
        single = s in ("mobile", "laptop")
        crank = s in ("crank", "books", "pad", "library")
        posts = [0] if single else [-w / 2 + 91, w / 2 - 91]
        y = d * (0.72 if single else 0.55)
        start = 62 if s == "mobile" else 16
        end = h - 60
        # Keep the inner column guided at the top stop.
        if end - (start + 37 + spec.stroke) < 25:
            raise ValueError("Less than 25 mm of sleeve engagement at full extension")
        for x in posts:
            board(self, c, x, d / 2, start + 15, 96 if single else 72, d - 27, 30, 10)
            for yp in (48, d - 48):
                if s == "mobile":
                    board(self, c, 0, yp, 74, w - 70, 44, 30, 7)
                    for side in (-1, 1):
                        xx = side * (w / 2 - 72)
                        self.cylinder("rubber", xx, yp, 26, 26, 33, "x")
                        self.cylinder(STEEL, xx, yp, 26, 13, 36, "x")
                        board(self, c, xx, yp, 53, 24, 22, 25)
                elif single:
                    board(self, c, 0, yp, 19, w - 100, 36, 31, 9)
                    for side in (-1, 1):
                        self.cylinder("rubber", side * (w / 2 - 85), yp, 5, 13, 10)
                else:
                    self.cylinder("rubber", x, yp, 9, 21, 18)
            # Hollow four-sided sleeves allow the inner legs to slide vertically.
            bottom = start + 29
            for side in (-1, 1):
                board(self, c, x + side * 32, y, (end + bottom) / 2, 7, 82, end - bottom)
                board(self, c, x, y + side * 38, (end + bottom) / 2, 59, 8, end - bottom)
                self.detail("iron", x + side * 32, y, end - 6, 9, 84, 13)
                self.detail("iron", x, y + side * 38, end - 6, 60, 10, 13)
                if s in ("trestle", "angled"):
                    self.trim.add(
                        rail(
                            self,
                            c,
                            15,
                            (x, y + side * 37, end * 0.49),
                            (x, d / 2 + side * (d / 2 - 64), start + 24),
                        )
                    )
        if len(posts) == 2:
            board(self, c, 0, y + 45, end - 52, w - 144, 18, 46, 4)
            if s == "brace":
                board(self, c, 0, y + 51, h * 0.4, w - 160, 22, 36, 5)
        self.begin("desktop")
        for x in posts:
            bottom = start + 37
            board(self, c, x, y, (bottom + h - 25) / 2, 51, 63, h - 25 - bottom, 5)
            board(self, c, x, d / 2, h - 38, 80, d - 75, 29, 6)
        if s == "underframe":
            for yp in (20, d - 20):
                board(self, c, 0, yp, h - 13, w, 64, 26, 4)
            board(self, c, 0, y, h - 19, w - 144, 72, 38, 4)
        else:
            board(self, spec.finish, 0, d / 2, h - 13, w, d + 24, 26, 9 if single else 5)
        if s in ("electric", "monitor", "gamer"):
            board(self, c, 0, d - 38, h - 51, w - 245, 55, 52, 7)
            for k in (-1, 1):
                self.cylinder("rubber", k * w * 0.31, d - 64, h - 1, 24, 5)
        if crank:
            self.cylinder(STEEL, w / 2 + 28, 84, h - 34, 7, 92, "x")
            board(self, c, w / 2 - 25, 84, h - 28, 35, 28, 26)
            board(self, c, w / 2 + 71, 84, h - 70, 15, 17, 80, 6)
            self.cylinder(c, w / 2 + 91, 84, h - 106, 12, 49, "x")
        else:
            xp = w * 0.32
            board(self, DARK, xp, 5, h - 34, 111, 47, 20, 6)
            self.detail("screen", xp - 23, -18, h - 34, 46, 4, 13)
            for i in range(3):
                self.detail(STEEL, xp + 12 + 14 * i, -18, h - 34, 9, 5, 9, 4)
        if s == "monitor":
            board(self, DARK, 0, d - 31, h + 375, w - 56, 29, 54, 5)
            for sign in (-1, 1):
                board(self, DARK, sign * (w / 2 - 41), d - 26, h + 347, 40, 43, 698)
                board(self, DARK, sign * w / 4, d - 120, h + 374, 240, 24, 139)
                self.cylinder(STEEL, sign * w / 4, d - 77, h + 375, 25, 92, "y")
            board(self, DARK, 0, d - 30, h + 609, w - 50, 27, 189)
            for k in range(-6, 7):
                self.detail("iron", k * 119, d - 44, h + 610, 71, 4, 121)
        if s in ("riser", "books", "library"):
            span = w - 75 if s == "riser" else 419
            xp = 0 if s == "riser" else -w / 4
            frame = c if s == "riser" else "729889"
            for side in (-1, 1):
                board(self, frame, xp + side * (span / 2 - 42), d - 65, h + 65, 22, 86, 134)
            board(
                self, spec.finish if s == "riser" else frame, xp, d - 78, h + 132, span, 182, 21, 6
            )
            if s != "riser":
                board(self, frame, xp, d - 12, h + 226, span, 18, 181)
                board(self, frame, xp, d - 74, h + 312, span, 144, 12)
        if s in ("pad", "library"):
            board(self, "729889", w * 0.23, d - 25, h + 151, 410, 19, 307, 9)
            board(self, "c6dad1", w * 0.23, d - 34, h + 155, 394, 6, 282)
            board(self, "729889", w * 0.22, d * 0.36, h + 1, 460, d * 0.61, 4)
        self.joint((w * 0.32, -10, h - 15), (0, 0, 1), spec.stroke / 1000)

    def writing_desk(self, w, d, h):
        s = self.style
        c = self.spec.frame
        vanity = s in ("oval", "round")
        top = 760 if vanity else h - 72 if s == "rim" else h
        board(self, self.c, 0, d / 2 - 8, top - 14, w, d + 31, 28, 6)
        if s in ("pedestals", "combo", "pedestal", "shared", "cupboard"):
            for side in (-1, 1):
                if s == "shared" or (side == 1 and s in ("cupboard", "pedestal")):
                    for y in (43, d - 40):
                        self.cylinder(c, side * (w / 2 - 43), y, (top - 27) / 2, 21, top - 27)
                        self.cylinder("rubber", side * (w / 2 - 43), y, 8, 22, 13)
                    continue
                xp = 0 if s == "shared" else side * (w / 2 - 185)
                self.c = c
                if s == "combo" and side == -1:
                    tiers = [("left", 1)]
                elif s == "cupboard":
                    tiers = [("left", 5), ("drawer", 1)]
                else:
                    tiers = [("drawer", weight) for weight in (3, 3, 3, 2, 2)]
                self.bay(xp, 356, top - 28, 0, tiers)
            if s == "shared":
                self.bay(0, 356, top - 28, 0, [("drawer", i) for i in (3, 3, 3, 2, 2)])
            if s == "cupboard":
                self.drawer(155, w - 454, top - 91, 112, False)
            return
        for side in (-1, 1):
            xp = side * (w / 2 - 28)
            for y in (23, d - 23):
                board(self, c, xp, y, (top - 27) / 2, 36, 37, top - 27, 4)
            if s in ("long", "steel", "tray", "twin"):
                board(self, c, xp, d / 2, 20 if s in ("long", "steel") else 185, 29, d - 34, 28)
        if s == "rim":
            board(self, c, 0, d - 10, h - 38, w, 21, 78)
            for side in (-1, 1):
                board(self, c, side * (w / 2 - 9), d / 2, h - 38, 18, d - 25, 78)
        if s == "twin":
            for side in (-1, 1):
                self.bay(
                    side * (w / 2 - 194),
                    273,
                    top - 27,
                    top - 305,
                    [("left" if side < 0 else "right", 1)],
                )
            return
        if s in ("long", "steel", "rim"):
            for side in (-1, 1):
                self.drawer(side * (w - 104) / 4, (w - 104) / 2, top - 94, 115, False)
        else:
            self.drawer(0, w - 110, top - 96, 116, False)
        if vanity:
            radius = (h - top) / 2 - 34
            width = min(460, 2 * radius)
            z = h - radius
            for side in (-1, 1):
                board(
                    self,
                    c,
                    side * (width / 2 + 7),
                    d - 49,
                    (top + z + 60) / 2,
                    29,
                    30,
                    z - top + 123,
                )
            self.oval(c, 0, d - 49, z, width, 39, radius * 2)
            self.oval("mirror", 0, d - 63, z, width - 34, 21, 2 * radius - 42)
            if s == "oval":
                for side in (-1, 1):
                    board(self, c, side * w * 0.37, d - 87, top + 62, 194, 156, 125)
                    self.detail(c, side * w * 0.37, d - 165, top + 62, 177, 16, 105)
                    self.cylinder("brass", side * w * 0.37, d - 175, top + 62, 13, 23, "y")
