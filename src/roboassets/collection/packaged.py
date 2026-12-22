"""Formed containers, printed sleeves and closures for packaged products."""

from dataclasses import replace

from .housewares import rail, rim, slab
from .parts import orbit


def build(m, v):
    k, c, a = v.form, v.coat, v.accent
    b, cy = m.box, m.cylinder
    bath = v.pack == "bath160"
    if bath and k not in (
        "tube",
        "pump",
        "bottle",
        "spray",
        "dropper",
        "soap",
        "balm",
        "jar",
        "stick",
    ):
        from . import domestic

        domestic.build(m, v)
        return

    def print_on(i):
        s = m.shapes[i]
        m.shapes[i] = replace(s, data=(*s.data, ("sleeve", v.brand, v.label, a, k)))

    def cap(r, z, h, mat, ribs=False):
        slab(m, mat, z + h / 2, r, h, 1.8)
        if ribs:
            for x, y in orbit(24, r - 0.1):
                cy(mat, x, y, z + h / 2, 0.65, h * 0.77)
        rim(m, mat, z + 1, r, 0.7)

    if k in ("box", "carton", "bar", "pizza", "capsule", "tea", "soap"):
        b(c, 0, 0, 111, 146, 61, 222, 5)
        print_on(b(a, 0, -30, 111, 145, 3, 219, 1))
        for z in (2, 219):
            b(a, 0, 0, z, 145, 60, 5, 2)
        b(a, 69, 1, 111, 9, 62, 214)
        if k == "carton":
            cy("white", 39, -2, 226, 21, 13)
            cy("white", 39, -2, 234, 23, 9)
        elif k == "bar":
            for z in (8, 213):
                b(c, 0, -31, z, 142, 3, 6)
        elif k == "capsule":
            slab(m, "gold", 9, 19, 18, x=39, y=-46)
            cy("iron", 39, -46, 18, 21, 3)
    elif k in ("bag", "pouch", "sachet", "tube"):
        tube = k == "tube"
        base = 28 if tube else 2
        if tube:
            cap(39, 0, 31, "white" if sum(bytes.fromhex(c)) > 500 else a)
        # Creased top fin, two edge welds and a filled central pouch.
        m.plate(c, [(-46, base), (46, base), (65, 206), (-65, 206)], 0, 26, edge=5, side=True)
        b(c, 0, 0, 105, 101, 67, 174, 30)
        print_on(b(a, 0, -30, 106, 94, 11, 158, 5))
        for z in [202] if tube else [7, 202]:
            b(c, 0, 0, z, 134, 14, 13, 3)
            for h in (-3, 1, 4):
                b(a, 0, -7, z + h, 127, 2, 1)
        if k == "pouch":
            b("black", 0, 28, 146, 46, 13, 13, 3)
    elif k == "can":
        cy(c, 0, 0, 60, 33, 111)
        print_on(cy(a, 0, 0, 60, 33.3, 101, "z", 64))
        for z in (4, 116):
            slab(m, "steel", z, 30, 7, 3)
            rim(m, "chrome", z + (3 if z > 60 else -3), 28, 1.1)
        cy("iron", 0, -9, 120, 8, 1)
        m.loop("steel", 0, 4, 121, 10, 20, 1.6)
        cy("steel", 0, -2, 121, 3, 4)
    elif k == "jug":
        b(c, 0, 0, 82, 139, 92, 164, 29)
        b(c, -24, 0, 150, 88, 86, 87, 32)
        rail(m, c, 13, (5, 0, 170), (59, 0, 178), (65, 0, 109), (55, 0, 75))
        print_on(b(a, 0, -45, 79, 113, 5, 111))
        cy(c, -33, 0, 190, 25, 23)
        cy("black", -33, 0, 207, 29, 18)
    elif k == "stick":
        b(c, 0, 0, 54, 64, 37, 108, 14)
        b(a, 0, 0, 115, 66, 39, 45, 17)
        print_on(b(c, 0, -18, 51, 49, 4, 72))
        cy("white", 0, 0, 3, 16, 6)
    elif k in ("jar", "shaker", "tub", "mill", "balm"):
        r = 44
        h = 76 if k in ("jar", "tub") else 158
        slab(m, c, h / 2, r, h, 8)
        print_on(cy(a, 0, 0, h * 0.49, r + 0.4, h * 0.79, "z", 64))
        cap(
            45,
            h - 3,
            21 if k != "mill" else 58,
            "steel" if v.brand == "Burlap & Barrel" else a,
            k == "shaker",
        )
        if k == "mill":
            cy("iron", 0, 0, h + 55, 31, 4)
        if k == "tub":
            for z in (12, h - 11):
                rim(m, c, z, 44, 2)
    elif k in ("bottle", "pump", "spray", "dropper", "oil", "sauce", "squeeze", "soda"):
        long = k in ("soda", "oil", "sauce")
        r = 34
        z = 116 if long else 143
        neck = 13 if long else 19
        h = 194 if long else 162
        mat = "tea" if k == "oil" else c
        m.turn(
            mat,
            0,
            0,
            0,
            [
                (0, 0),
                (r - 5, 0),
                (r - 1, 2),
                (r, 6),
                (r, z - 12),
                (r - 1, z - 5),
                (r - 5, z + 1),
                (neck + 3, z + 10),
                (neck, z + 16),
                (neck, h),
                (0, h),
            ],
        )
        print_on(cy(a, 0, 0, z * 0.49, r + 0.4, z * 0.74, "z", 64))
        if long:
            rim(m, mat, 182, neck, 0.9)
            if k == "soda":
                cap(15, h - 2, 7, "steel", True)
            else:
                cap(16, h - 10, 26, a, True)
        else:
            cap(22, 160, 21, "white" if bath else a, k in ("dropper", "pump"))
            if k in ("pump", "spray"):
                cy("iron", 0, 0, 188, 8, 18)
                if k == "pump":
                    b("black", 15, 0, 201, 64, 16, 13, 6)
                    b("black", 42, 0, 197, 12, 15, 13, 5)
                else:
                    cy(a, 0, 0, 200, 13, 23)
                    cy("iron", 0, -13, 203, 4, 3, "y")
            elif k == "dropper":
                cy("white", 0, 0, 192, 11, 31)
                m.oval("white", 0, 0, 205, 22, 22, 23)
            elif k == "squeeze":
                cy("yellow", 0, 0, 188, 8, 18)
                cy(a, 0, 0, 200, 11, 10)
    else:
        raise ValueError(k)
