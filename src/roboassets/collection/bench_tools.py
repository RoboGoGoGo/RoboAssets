"""Hand tools in a flat storage pose, with working ends towards +Y."""

from .housewares import corners, rail, tub


def build(m, v):
    k, c, label = v.form, v.coat, v.label
    b, cy = m.box, m.cylinder
    steel, iron, grip = "steel", "iron", "rubber"
    red = "b61e27" if v.brand == "Wiha" else v.accent
    if k == "driver":
        small = "PICO" in label
        sleeve = "INSULATED" in label
        m.turn(
            "yellow" if sleeve else grip,
            0,
            0,
            0,
            [
                (0, -111),
                (8, -111),
                (14, -106),
                (16, -94),
                (16, -47),
                (12, -28),
                (11, -14),
                (15, -9),
                (14, -4),
                (9, 0),
                (0, 0),
            ],
            "y",
        )
        for y, r, h in [(-94, 16, 6), (-13, 14, 7), (-108, 13, 6)]:
            cy(red, 0, y, 0, r, h, "y")
        cy(red if sleeve else steel, 0, 41, 0, 4 if small else 5, 94, "y")
        if "PENTALOBE" in label:
            cy(iron, 0, 91, 0, 1.6 if "PL3" in label else 2.5, 14, "y", sides=5)
        elif "SLOTTED" in label:
            b(steel, 0, 91, 0, 11, 16, 3, 1)
        else:
            cy(iron, 0, 91, 0, 3, 13, "y", sides=6)
            for a in (-1, 1):
                b(iron, a * 2, 94, 0, 3, 11, 3, 1)
        for x in (-10, 10):
            b(red, x, -68, 11, 4, 43, 3, 1)
    elif k in ("plier", "needle", "channel", "cutter", "stripper", "snips", "shears"):
        sc = k in ("snips", "shears")
        long = k in ("needle", "shears", "snips") or "NOSE" in label
        span = 34 if k == "channel" else 23
        for s in (-1, 1):
            rail(m, iron, 6, (s * span, -108, 0), (s * 13, -29, 0), (0, 0, 0))
            if sc and k == "shears":
                m.loop(c, s * 21, -86, 0, 33, 64, 6)
                rail(m, c, 6, (s * 20, -56, 0), (s * 7, -21, 0))
            elif k != "snips":
                insulated = "INSULATED" in label
                rail(
                    m,
                    "yellow" if insulated else red,
                    9,
                    (s * span, -111, 0),
                    (s * (span - 5), -59, 0),
                    (s * 15, -31, 0),
                )
                if insulated:
                    cy(red, s * 15, -31, 0, 12, 17)
            else:
                cy(steel if "KENSHI" in label else c, s * span, -99, 0, 7, 23, "y")
            if k == "channel":
                rail(
                    m,
                    iron,
                    7,
                    (0, 0, 0),
                    (s * 16, 11, 0),
                    (s * 21 - 13, 43, 0),
                    (-20 + s * 9, 59, 0),
                )
                b(iron, -19 + s * 10, 52, 0, 12, 25, 14)
            elif k == "stripper":
                b(steel, s * 13, 18, 0, 9, 44, 15)
                b(steel, s * 10, 37, 0, 13, 10, 14)
            else:
                h = 69 if "TSUMEHA" in label else 85 if long else 34 if k == "cutter" else 48
                end = 2 if sc or long else 7
                x = 3 if "BENT" in label else 0
                pts = [(0, 0), (15, 4), (15, 16), (x + end, h), (x, h), (0, 19)]
                m.plate(
                    steel,
                    [(a * s, y) for a, y in (pts if s > 0 else reversed(pts))],
                    0,
                    8 if sc else 15,
                )
                if "RING PLIERS" in label:
                    radius = float(label.split("MM TIP")[0].split()[-1])
                    cy(steel, 4 * s, h - 3, 11, radius, 16)
                if "CRIMP" in label or "CUTTER" in label:
                    b(iron, 4 * s, 22, 7, 4, 12, 2)
        cy(iron, 0, 0, 0, 15, 16)
        cy(steel, 0, 0, 8, 6, 4)
        b(iron, 0, 0, 10, 9, 2, 1)
        if "SPRING" in label:
            cy(steel, 0, -44, 0, 4, 37, "x")
    elif k in ("adjust", "spanner", "torque"):
        dark = k == "spanner" and v.brand == "KC Tool" and "HEYCO" in label
        mat = iron if dark else steel
        b(mat, 0, 0, 0, 19, 166, 8, 3)
        b("iron", 0, 0, 4, 12, 107, 1, 0.45)
        for s in (-1, 1):
            if s < 0 and k == "torque":
                cy(grip, 0, -57, 0, 13, 93, "y")
                for j in range(8):
                    cy("iron", 0, -91 + j * 9, 0, 14, 3, "y")
                continue
            if s < 0 and "SINGLE" in label:
                continue
            r = 22 if s > 0 else 19
            if "BOX-END" in label or (k == "adjust" and s < 0):
                m.ring(mat, 0, s * 91, 0, r, 11, r * 0.59)
            elif k == "torque":
                cy(iron, 0, 87, 0, 21, 14)
                cy(steel, 0, 87, 10, 14, 9)
                b(iron, 0, 87, 16, 14, 14, 10)
            else:
                pts = [
                    (-10, 67),
                    (10, 67),
                    (r, 86),
                    (r - 3, 106),
                    (11, 108),
                    (10, 88),
                    (-10, 88),
                    (-11, 108),
                    (-r + 3, 106),
                    (-r, 86),
                ]
                m.plate(mat, [(s * x, s * y) for x, y in pts], 0, 13, edge=1)
        if k == "adjust":
            cy(iron, 0, 79, 0, 9, 29, "x")
            for x in range(-11, 14, 4):
                cy(steel, x, 79, 0, 10, 2, "x")
    elif k in ("knife", "snap", "pocket", "pullsaw"):
        b(grip if k == "snap" else c, 0, -51, 0, 32, 121, 21, 9)
        b(steel, 0, -51, 0, 33, 106, 5, 2)
        for y in (-96, -61, -14):
            cy(steel, 0, y, 10, 4, 4)
        if k == "snap":
            b(iron, 0, -40, 11, 13, 85, 3)
            b(c, 0, -24, 14, 14, 21, 6, 2)
        length = 214 if k == "pullsaw" else 68 if k == "pocket" else 46 if k == "snap" else 112
        wide = 34 if k == "pullsaw" else 14
        m.plate(
            steel,
            [(-9, -1), (10, -1), (wide, 21), (wide, length - 16), (-wide, length), (-wide, 23)],
            0,
            4,
        )
        if k == "pullsaw":
            for i in range(22):
                b(iron, 34, 26 + i * 8, 0, 6, 4, 3, 1)
    elif k in ("chisel", "file", "marker"):
        marker = k == "marker"
        cy(c if marker else "ash", 0, -53, 0, 12, 117, "y")
        for y in (-108, 1):
            cy(steel, 0, y, 0, 13, 8, "y")
        if marker:
            cy(v.accent, 0, 21, 0, 13, 47, "y")
            b(c, 0, 3, 13, 7, 60, 4, 2)
            m.printed("white", (0, -55, 12), (13, 69, 1), "PICA")
        else:
            cy(iron, 0, 29, 0, 6, 55, "y")
            b(steel, 0, 88, 0, 21, 85, 6, 1)
            if k == "file":
                for i in range(23):
                    b(iron, 0, 54 + i * 3, 3, 21, 1, 1)
            else:
                b("chrome", 0, 125, 3, 20, 10, 2)
    elif k in ("hammer", "axe"):
        b("ash", 0, 0, 0, 24, 291, 23, 10)
        wood = "MALLET" in label
        b("maple" if wood else iron, 0, 123, 0, 92, 33, 34, 6)
        if k == "axe":
            m.plate(steel, [(13, 105), (79, 76), (85, 134), (11, 136)], 0, 22, edge=3)
        elif "SHITAHARA" in label:
            cy(steel, -48, 123, 0, 17, 8, "x")
            b(iron, 55, 116, 0, 28, 20, 21)
        elif "BURIKIYA" in label:
            cy(steel, -48, 123, 0, 17, 8, "x")
            b(steel, 54, 123, 0, 27, 32, 7)
        elif not wood:
            for x in (-48, 48):
                cy(steel, x, 123, 0, 17, 8, "x")
        b("oak", 0, 141, 0, 18, 7, 13)
    elif k in ("square", "caliper", "profile"):
        b(steel, 0, 0, 0, 26, 246, 4, 1)
        if k == "square":
            b(red, 82, -115, 0, 191, 31, 15, 4)
            if "SPEED" in label:
                rail(m, iron, 8, (0, 113, 0), (158, -114, 0))
        if k == "profile":
            for i in range(41):
                b(v.accent, 0, i * 5 - 100, 0, 97, 5, 9)
            b(iron, 0, 0, 6, 25, 226, 6)
        for i in range(60):
            b(iron, 8, i * 4 - 117, 2, 9 if i % 5 == 0 else 5, 1, 1)
    elif k == "plane":
        b("maple", 0, 0, 17, 67, 204, 34, 5)
        b(iron, 0, 24, 38, 53, 32, 68, 4)
        cy(steel, 0, 6, 38, 5, 58, "x")
    elif k == "trolley":
        for z in (96, 354, 611):
            tub(m, c, 0, 0, z, 598, 316, 66, 12)
        for x, y in corners(552, 275):
            cy(iron, x, y, 365, 12, 672)
            cy(grip, x, y, 37, 36, 26, "x")
        rail(m, iron, 13, (-275, 137, 698), (-275, -137, 698))
    elif k == "clamp":
        b(steel, 0, 0, 0, 19, 312, 12)
        for y in (-77, 143):
            b(red, 61, y, 0, 139, 25, 31)
        cy(steel, 122, -59, 0, 9, 169, "y")
        cy(red, 122, -154, 0, 18, 102, "y")
    elif k == "tracksaw":
        b(steel, 0, 0, 7, 188, 277, 14)
        cy("iron", 20, 11, 91, 92, 73, "x")
        cy(c, 55, 11, 91, 83, 18, "x")
        cy(steel, 67, 11, 91, 19, 17, "x")
        b("34516c", -43, 1, 79, 97, 148, 119, 18)
        rail(m, grip, 13, (-61, -64, 107), (-61, -31, 198), (-61, 106, 174), (-61, 41, 98))
    else:
        raise ValueError(k)
