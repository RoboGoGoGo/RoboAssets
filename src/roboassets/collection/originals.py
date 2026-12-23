"""Original designs, in millimetres and grams. Keys describe two structural choices.

Cabinets combine independently functional bays. The portable collections pair
different working assemblies and supporting structures. Finish is never a key.
"""

from .housewares import rail, shell, slab, vessel
from .motion200 import Bay, Design
from .parts import Model, orbit

PACKS = {}
FIXTURES = {}
PORTABLE = {}
DESIGNS = {}

# Name, clear width class, tier sequence (bottom to top).
CORE = (
    ("linen", 540, "left4 drawer1"),
    ("display", 740, "drawer1 glazed4"),
    ("stationery", 610, "drawer2 drawer2 split1"),
    ("record", 700, "open3 pair3"),
    ("bureau", 630, "split1 drop3 open2"),
    ("gallery", 510, "glass4 open1"),
    ("pantry", 455, "pullout4 split1"),
    ("library", 730, "pair3 open2 open2"),
    ("shoe", 620, "tilt2 tilt2 drawer1"),
    ("bar", 760, "glazed3 lift2"),
)
WINGS = (
    ("file", 415, "drawer2 drawer1"),
    ("locker", 450, "right1"),
    ("pigeonhole", 380, "open1 open1 open1"),
    ("hutch", 570, "drawer1 window2"),
    ("archive", 525, "drawer1 split1 drawer1 drawer1"),
    ("showcase", 670, "open1 glazed3"),
    ("cupboard", 610, "pair1"),
    ("hamper", 440, "tilt3 open1"),
    ("folio", 490, "drop2 drawer1"),
    ("cubby", 420, "drawer2 open2 drawer1"),
)


def bay(w, tiers, height=0):
    return Bay(tuple((t[:-1], int(t[-1])) for t in tiers.split()), w, height)


for tall in (False, True):
    pack = "towers100" if tall else "consoles100"
    family = "storage_towers" if tall else "storage_consoles"
    names = []
    for i, (left, w, a) in enumerate(CORE):
        for j, (right, v, b) in enumerate(WINGS):
            name = f"{left}_{right}_" + ("tower" if tall else "console")
            # A tall case has additional upper storage and a stepped side return.
            base = (60, 130, 45, 105, 85)[j % 5]
            height = 1540 + 55 * i if tall else 765 + 25 * i
            wing = 825 + j * 38 if tall else 0
            style = ("frame", "flat", "counter", "panes", "rim")[i % 5]
            mat = (
                "white_oak",
                "black_walnut",
                "ebede5",
                "acacia",
                "405d53",
                "pine_board",
                "stained_wood",
                "b96343",
                "fff6da",
                "303743",
            )[i]
            pull = ("bar", "gold", "slot", "dot", "wood", "silver", "knob", "disc", "edge", "bar")[
                j
            ]
            depth = (422, 462, 390, 438, 510)[j % 5]
            upper = ""
            if tall:
                upper = " " + ("window2", "open2", "pair3", "glazed3", "lift2")[j % 5]
                style = ("flat", "frame", "panes", "metal", "counter")[i % 5]
            spec = Design(
                w + v, depth, height, base, mat, style, pull, (bay(w, a + upper), bay(v, b, wing))
            )
            FIXTURES[name] = (family, "home", spec)
            names.append(name)
    PACKS[pack] = tuple(names)


def family(pack, group, room, forms, options):
    def register(builder):
        names = []
        for i, form in enumerate(forms.split()):
            for j, option in enumerate(options.split()):
                name = f"{option}_{form}"
                names.append(name)
                DESIGNS[name] = (group, room, "originals", name)
                PORTABLE[name] = (builder, i, j)
        if len(set(names)) != 100:
            raise ValueError(pack)
        PACKS[pack] = tuple(names)
        return builder

    return register


def recipe(name):
    if name in FIXTURES:
        from .casework import Cabinet

        return Cabinet(FIXTURES[name][2])
    model = Model()
    builder, i, j = PORTABLE[name]
    builder(model, i, j)
    return model


# Foot, shoulder, belly, neck, mouth and height. Profiles include a continuous
# interior, a rolled lip and a separate unglazed foot.
PROFILES = (
    (46, 53, 72, 23, 27, 202),
    (42, 64, 70, 44, 52, 118),
    (44, 47, 51, 14, 19, 252),
    (50, 85, 104, 53, 58, 96),
    (40, 46, 58, 57, 62, 156),
    (53, 64, 80, 40, 82, 198),
    (55, 47, 69, 32, 34, 178),
    (42, 58, 59, 84, 96, 149),
    (50, 68, 95, 66, 62, 120),
    (44, 72, 77, 25, 31, 151),
)
CLAY = (
    "celadon",
    "ceramic",
    "umber",
    "moss",
    "blush",
    "opal",
    "terracotta",
    "dotware",
    "enamel",
    "285261",
)
WOOD = ("white_oak", "black_walnut", "acacia", "pine_board", "stained_wood")
METAL = ("brass", "chrome", "copper", "blackmetal", "steel")
SIGNS = (-1, 1)


@family(
    "pottery100",
    "studio_pottery",
    "home",
    "pear_vase honey_crock stem_bottle moon_jar utensil_pot trumpet_vase baluster_vase orchid_cachepot bean_pot bud_vase",
    "fluted twisted pedestal twin_lug tiered oval scalloped amphora faceted collared",
)
def pottery(m, i, j):
    f, s, b, n, r, h = PROFILES[i]
    glaze = CLAY[(i + 3 * j) % 10]
    foot = [8, 7, 32, 11, 12, 6, 9, 10, 13, 16][j]
    slab(m, "terracotta", foot / 2, f * 0.81, foot)
    if j == 2:
        m.turn(
            glaze,
            0,
            0,
            0,
            [
                (0, 0),
                (f * 1.13, 0),
                (f * 1.18, 5),
                (f, 10),
                (f * 0.88, 18),
                (f * 0.98, foot),
                (0, foot),
            ],
        )
    else:
        slab(m, "umber" if j % 2 else glaze, foot - 2, f * 0.96, 5)
    profile = [
        (f, 0),
        (f + 2, 4),
        (s, h * 0.18),
        (b, h * 0.43),
        (b * 0.98, h * 0.55),
        (n + (b - n) * 0.3, h * 0.74),
        (n, h * 0.84),
        (r - 1, h * 0.95),
        (r, h),
    ]
    vessel(
        m,
        glaze,
        profile,
        pos=(0, 0, foot - 1),
        gauge=3.8,
        base=7,
        aspect=0.71 if j == 5 else 1,
        power=0.62 if j == 8 else 1,
        flutes={0: 18, 1: 9, 6: 6}.get(j, 0),
        relief=0.056 if j in (0, 1, 6) else 0,
        twist=0.47 / h if j == 1 else 0,
    )
    if j in (3, 7):
        for sign in SIGNS:
            z = foot + 0.49 * h
            reach = b + min(39, h * 0.2)
            top = (n * 0.7 + b * 0.3, h * 0.74) if j == 7 else (b * 0.98, h * 0.55)
            rail(
                m,
                glaze,
                6,
                (sign * (top[0] - 1), 0, foot + top[1] - 1),
                (sign * reach, 0, z + h * 0.19),
                (sign * (reach + 2), 0, z + 4),
                (sign * (b - 2), 0, foot + h * 0.43 - 1),
            )
    if j in (4, 9):
        for t in range(3 if j == 4 else 1):
            radius, level = profile[2 + t if j == 4 else 6]
            m.loop(
                "brass" if j == 9 else "ceramic",
                0,
                0,
                foot + level - 1,
                2 * radius,
                2 * radius,
                3.2 if j == 4 else 5,
                n=72,
            )
    m.mass = round(0.046 * (f + b + n) * h)


@family(
    "lights100",
    "reading_lights",
    "home",
    "drum_lamp cone_lamp dome_lamp bell_lamp lantern globe_lamp pagoda_lamp tulip_lamp saucer_lamp lantern_tower",
    "tripod arc column spindle twin_rail anglepoise capsule cantilever baluster hoop",
)
def lighting(m, i, j):
    metal = METAL[j % 5]
    shade = (
        "flax",
        "enamel",
        "mint",
        "brass",
        "canvas",
        "opal",
        "powder",
        "blush",
        "copper",
        "ceramic",
    )[i]
    base = (
        "stone",
        "blackmetal",
        "walnut",
        "celadon",
        "white_oak",
        "iron",
        "white",
        "black_walnut",
        "moss",
        "brass",
    )[j]
    height = (264, 261, 213, 246, 215, 278, 168, 238, 277, 164)[j]
    x = (0, 94, 0, 0, 0, 119, 0, 83, 0, 0)[j]
    if j == 0:
        for a, b in orbit(3, 95):
            rail(m, "oak", 10, (a, b, 10), (0, 0, height))
            m.cylinder(metal, a, b, 7, 11, 14)
    elif j in (4, 7):
        m.box(base, 0, 0, 12, 173, 112, 24, 9)
        if j == 4:
            for sign in SIGNS:
                m.cylinder(metal, sign * 35, 0, height / 2 + 10, 6, height - 18)
            m.box(metal, 0, 0, height - 3, 88, 17, 15, 4)
        else:
            m.box(metal, -65, 0, height / 2 + 10, 15, 16, height - 18, 4)
            m.box(metal, 9, 0, height - 4, 163, 17, 13, 4)
    else:
        slab(m, base, 12, 88, 24, 5)
        m.cylinder(metal, 0, 0, 24, 52, 4)
        if j == 1:
            rail(
                m,
                metal,
                8,
                (0, 0, 24),
                (-45, 0, 106),
                (-24, 0, 205),
                (24, 0, height - 14),
                (x, 0, height),
            )
        elif j == 5:
            pts = [(0, 0, 23), (-50, 0, 150), (x, 0, height)]
            for y in (-9, 9):
                for p, q in zip(pts[:-1], pts[1:], strict=True):
                    rail(m, metal, 5, (p[0], y, p[2]), (q[0], y, q[2]))
            for a, _, b in pts:
                m.cylinder("powder", a, 0, b, 13, 32, "y")
                m.cylinder("brass", a, 0, b, 6, 36, "y")
        elif j == 9:
            m.loop(metal, 0, 0, (height + 24) / 2, 178, height - 24, 9, "y")
        elif j == 8:
            m.turn(
                base,
                0,
                0,
                24,
                [
                    (0, 0),
                    (41, 0),
                    (52, 9),
                    (73, 91),
                    (69, 128),
                    (33, 165),
                    (17, 189),
                    (17, height - 24),
                    (0, height - 24),
                ],
            )
        else:
            m.cylinder(metal, 0, 0, (height + 24) / 2, 12 if j == 2 else 8, height - 22)
            if j == 3:
                for k in range(4):
                    m.oval(base, 0, 0, 57 + 46 * k, 96 - 14 * k, 96 - 14 * k, 52)
            if j == 6:
                m.oval(base, 0, 0, height * 0.48, 121, 121, 203, 12, 0.035)
            if j == 2:
                m.cylinder(base, 0, 0, 97, 37, 144)
    m.cylinder(metal, x, 0, height + 6, 21, 23)
    r, h, top = [
        (124, 143, 122),
        (125, 119, 38),
        (119, 91, 14),
        (126, 166, 54),
        (80, 168, 79),
        (101, 181, 20),
        (152, 99, 47),
        (68, 155, 112),
        (155, 55, 45),
        (66, 203, 64),
    ][i]
    z = height + 16
    if i == 5:
        m.oval(shade, x, 0, z + 85, 194, 194, 182)
    else:
        mid = [123, 83, 108, 76, 82, 0, 76, 77, 135, 62][i]
        power = 0.48 if i == 4 else 1
        # Open wall with inner return and a diffuser held by a central collar.
        shell(
            m,
            shade,
            [(r, 0), (mid, h * 0.5), (top, h), (top - 3, h), (mid - 3, h * 0.5), (r - 3, 0)],
            pos=(x, 0, z),
            power=power,
            closed=True,
        )
        slab(m, "opal", z + 1, r - 1, 4, 1, x=x, power=power)
        slab(m, metal, z + h, top, 4, 1, x=x, power=power)
        if i in (4, 9):
            for a, b in orbit(4, top - 1):
                m.cylinder(metal, x + a, b, z + h / 2, 4, h + 2)
        if i in (0, 3, 6, 8):
            m.ring(metal, x, 0, z + 1, r + 1, 5, r - 4)
        m.oval(metal, x, 0, z + h + 5, 15, 15, 13)
    m.mass = round(780 + height * 3 + r * 2)


# Baffle layouts in units of 100 mm. Each driver is a surround, sloped cone
# and dust cap. The acoustic ports and binding posts are visual details.
DRIVERS = (
    [(0, 0, 75)],
    [(0, -46, 74), (0, 76, 29)],
    [(-72, 0, 61), (72, 0, 61)],
    [(0, -76, 68), (0, 42, 41), (0, 125, 24)],
    [(-96, 0, 64), (0, 0, 24), (96, 0, 64)],
    [(x, z, 48) for x in (-58, 58) for z in (-58, 58)],
    [(0, z, r) for z, r in [(-141, 58), (-13, 58), (85, 31), (154, 23)]],
    [(-74, -30, 66), (68, -30, 66), (0, 64, 30)],
    [(x, z, 39) for x in (-48, 48) for z in (-95, 0, 95)],
    [(0, -48, 100), (-50, 102, 36), (50, 102, 36)],
)


@family(
    "hifi100",
    "loudspeakers",
    "home",
    "subwoofer bookshelf_speaker stereo_monitor three_way_speaker center_channel quad_cabinet floor_speaker nearfield_monitor column_array bass_monitor",
    "plinth recessed touring handle_top tripod finned studio pedestal rack upholstered",
)
def sound(m, i, j):
    layout = DRIVERS[i]
    w = 2 * max(abs(x) + r for x, z, r in layout) + 37
    h = 2 * max(abs(z) + r for x, z, r in layout) + 35
    d = 140 + 10 * (i % 4) + 6 * j
    base = (21, 14, 18, 10, 105, 15, 20, 88, 8, 29)[j]
    b, c = m.box, m.cylinder
    coat = [
        WOOD[1],
        "white",
        "powder",
        "leather",
        "acacia",
        "blackmetal",
        "mint",
        "white_oak",
        "space_gray",
        "navy",
    ][j]
    y = -d / 2
    b(coat, 0, 0, base + h / 2, w, d, h, 12)
    b("black" if j != 9 else "hide", 0, y, base + h / 2, w - 11, 9, h - 11, 4)
    for x, v, r in layout:
        z = base + h / 2 + v
        c("rubber", x, y - 5, z, r, 7, "y")
        m.ring(METAL[(j + i) % 5], x, y - 9, z, r, 4, 0.92 * r, "y")
        m.loop("rubber", x, y - 10, z, r * 1.61, r * 1.61, r * 0.085, "y")
        m.turn(
            ("mesh", "powder", "ceramic", "hide", "iron")[i % 5],
            x,
            y - 11,
            z,
            [(0, 4), (0.74 * r, 0), (0.76 * r, 5), (0, 6)],
            "y",
        )
        m.oval("blackmetal", x, y - 10, z, 0.66 * r, 0.32 * r, 0.66 * r)
        if r > 53:
            for dx, dz in orbit(4, r * 0.96, 0.785):
                c("iron", x + dx, y - 11, z + dz, 2.3, 2, "y", 10)
    # Rear connection plate with insulated polarity collars.
    b("powder", 0, d / 2, base + 42, 62, 6, 45, 3)
    for side in SIGNS:
        c("enamel" if side == 1 else "rubber", side * 14, d / 2 + 6, base + 42, 7, 8, "y")
        c("brass", side * 14, d / 2 + 10, base + 42, 3, 6, "y")
    if j == 0:
        b("iron", 0, 0, base / 2, w + 10, d + 9, base, 6)
    elif j == 4:
        c("brass", 0, 0, base - 5, 38, 13)
        for x, y1 in orbit(3, min(d, w) * 0.44):
            rail(m, "walnut", 9, (x, y1, 9), (0, 0, base - 4))
            c("rubber", x, y1, 6, 10, 12)
    elif j == 7:
        slab(m, "stone", 7, w * 0.52, 14, 3, aspect=d / w)
        c("chrome", 0, 0, 49, 26, 79)
    else:
        for side in SIGNS:
            b("rubber", side * (w / 2 - 28), 0, base / 2, 27, d - 38, base, 4)
            if j == 1:
                b(coat, side * (w / 2 - 4), y, base + h / 2, 12, 43, h, 5)
            if j == 2:
                for z in (base + 6, base + h - 6):
                    for y1 in (y + 5, -y - 5):
                        b("steel", side * (w / 2 - 5), y1, z, 22, 24, 22, 6)
            if j == 5:
                for k in range(8):
                    b("space_gray", side * w / 2, (k - 3.5) * d / 9, base + h / 2, 16, 8, h - 15, 3)
            if j == 6:
                for z in (base + 15, base + h - 15):
                    b("blackmetal", side * w / 2, 0, z, 13, d, 19, 3)
            if j == 8:
                b("steel", side * (w / 2 + 8), y + 4, base + h / 2, 21, 7, h, 2)
                for z in (base + 17, base + h - 17):
                    c("powder", side * (w / 2 + 9), y, z, 5, 4, "y")
            if j == 9:
                b("oak", side * (w / 2 - 5), 0, base + h, 17, d, 11, 4)
        if j == 3:
            z = base + h
            rail(m, "hide", 7, (-53, 0, z - 1), (-45, 0, z + 28), (45, 0, z + 28), (53, 0, z - 1))
    m.mass = round(w * h * d * 0.00038)


@family(
    "mixers100",
    "audio_processors",
    "office",
    "field_recorder broadcast_mixer line_mixer analog_console equalizer mastering_deck monitor_controller sampler drum_machine synth_module",
    "meter_bridge patch_bay wood_cheek flightcase compressor desktop rackmount headphone talkback dual_display",
)
def audio(m, i, j):
    b, c = m.box, m.cylinder
    count = (2, 4, 6, 8, 10, 3, 5, 7, 4, 6)[i]
    width = count * 32 + 87
    depth = 147 + 18 * (i % 3)
    body = (
        "blackmetal",
        "iron",
        "space_gray",
        "powder",
        "black",
        "steel",
        "303e50",
        "walnut",
        "335c54",
        "hide",
    )[i]
    cap = ("enamel", "mint", "white", "yellow", "orange")[j % 5]
    b(body, 0, 0, 32, width, depth, 50, 7)
    b("blackmetal", 0, 0, 57, width - 6, depth - 5, 3, 1)
    for side in SIGNS:
        b("rubber", side * (width / 2 - 22), 0, 4, 17, depth - 29, 8, 3)
        if j in (2, 3, 6):
            b(("walnut" if j == 2 else "steel"), side * width / 2, 0, 34, 18, depth + 3, 65, 5)
            if j != 2:
                for y in (-1, 1):
                    c("iron", side * width / 2, y * (depth / 2 - 13), 67, 4, 3)
            if j == 3:
                for y in (-1, 1):
                    b("powder", side * width / 2, y * depth / 2, 34, 20, 21, 70, 6)
            if j == 6:
                rail(
                    m,
                    "chrome",
                    5,
                    (side * (width / 2 - 3), -depth * 0.35, 64),
                    (side * (width / 2 - 3), -depth * 0.32, 90),
                    (side * (width / 2 - 3), depth * 0.32, 90),
                    (side * (width / 2 - 3), depth * 0.35, 64),
                )

    def knob(x, y, r, mat):
        c("steel", x, y, 59, r + 1, 3)
        c(mat, x, y, 66, r, 13, sides=24)
        b("white" if mat != "white" else "black", x, y + r * 0.55, 72.6, 2, r * 0.7, 1, 0.3)

    for channel in range(count):
        x = channel * 32 - width / 2 + 22
        if i in (7, 8):
            for k in range(4 if i == 8 else 3):
                b(
                    cap if (k + channel) % 5 == 0 else "rubber",
                    x,
                    -depth / 2 + 20 + 27 * k,
                    61,
                    24,
                    22,
                    8,
                    3,
                )
        else:
            b("rubber", x, -depth / 2 + 45, 59, 4, 66, 2, 1)
            b(
                "white" if channel % 2 else "space_gray",
                x,
                -depth / 2 + 22 + ((channel * 19 + i * 13) % 43),
                63,
                20,
                12,
                10,
                2,
            )
            b(cap, x, -depth / 2 + 22 + ((channel * 19 + i * 13) % 43), 68, 20, 2, 1)
        for k in range(1 if i in (4, 7, 8) else 2):
            knob(x, depth / 2 - 16 - 26 * k, 8, cap if k == 0 else "black")
    x = width / 2 - 40
    knob(x, -depth / 2 + 32, 23, "chrome")
    b("screen", x, 18, 59, 57, 36, 3)
    for t in range(2 + (i % 3)):
        b("75deb0", x - 10 + 3 * t, 10 + 6 * t, 60.8, 28 + 6 * t, 2, 1)
    for k in range(2):
        b(cap if k else "white", x - 14 + 28 * k, depth / 2 - 18, 61, 20, 13, 7, 3)
    y = depth / 2
    m.badge(
        "blackmetal",
        (0, -y, 32),
        (width - 16, 3, 25),
        ["REC", "ON AIR", "LINE", "MIX", "EQ", "MASTER", "MONITOR", "SAMPLE", "RHYTHM", "SYNTH"][i]
        + f"  /  {count:02}",
    )
    if j in (0, 9):
        b(body, 0, y + 7, 64, width, 21, 76, 4)
        meters = 3 if j == 0 else 2
        for k in range(meters):
            m.badge(
                "screen" if j == 9 else "ceramic",
                ((k - (meters - 1) / 2) * width / meters, y - 3, 83),
                (width / meters - 9, 3, 26),
                ("48 kHz" if k else "12:08") if j else " -6   0   +6 ",
            )
    elif j == 1:
        b(body, 0, y + 10, 35, width, 30, 51)
        for k in range(count + 1):
            m.ring("chrome", -width / 2 + 20 + 32 * k, y + 13, 62, 8, 7, 5)
    elif j == 4:
        b("space_gray", width / 2 + 17, 0, 34, 38, depth, 53, 4)
        for k in range(4):
            knob(width / 2 + 17, 42 - 28 * k, 10, cap)
    elif j == 5:
        b("leather", 0, -y - 11, 32, width, 27, 49, 10)
    elif j == 7:
        for side in SIGNS:
            m.ring("gold", side * (width / 2 - 25), -y - 2, 33, 10, 8, 6, "y")
    elif j == 8:
        x = width / 2 - 12
        rail(m, "iron", 4, (x, y - 9, 57), (x, y - 7, 120), (x, y - 55, 145))
        m.oval("mesh", x, y - 55, 145, 23, 32, 23)
    m.mass = round(width * depth * 0.031)


@family(
    "coffee100",
    "espresso_machines",
    "kitchen",
    "lever_press double_espresso coffee_pod_machine steam_brewer piston_brewer espresso_bar capsule_brewer pressure_brewer cafe_machine coffee_station",
    "side_tank rail_top built_in_grinder warming_tray double_gauge retro surround boiler_stack timber insulated",
)
def coffee(m, i, j):
    b, c = m.box, m.cylinder
    body = (
        "mint",
        "iron",
        "enamel",
        "steel",
        "ceramic",
        "blackmetal",
        "ced7ce",
        "23515c",
        "8e3344",
        "a59986",
    )[i]
    metal = METAL[j % 5]
    w = (184, 332, 153, 196, 206, 340, 140, 217, 255, 247)[i]
    d = 230 + 12 * (i % 4)
    h = (275, 308, 239, 319, 280, 304, 262, 298, 331, 265)[i]
    rear = d * 0.30
    y = -42
    # Continuous base, slotted drip tray and rear boiler.
    b("rubber", 0, 0, 5, w - 19, d - 24, 10, 5)
    b(body, 0, 0, 21, w, d, 27, 9)
    b("blackmetal", 0, -39, 36, w - 19, d - 104, 9, 4)
    for k in range(8):
        b("steel", 0, -39 + (k - 3.5) * (d - 112) / 8, 41, w - 28, (d - 112) / 10, 4, 1)
    b(body, 0, rear, (h + 26) / 2, w - 14, d * 0.4, h - 26, 19)
    head = (78, 96, 62, 88, 66, 94, 71, 110, 91, 76)[i]
    b(body, 0, 0, h - head / 2, w, d * 0.84, head, min(17, 6 + i))
    front = -d * 0.42
    b("steel", 0, front + 3, h - head + 8, w - 24, 10, 10, 2)
    groups = 2 if i in (1, 5) else 1
    for k in range(groups):
        x = (k - (groups - 1) / 2) * w * 0.4
        c("blackmetal", x, y, h - head - 3, 34, 13)
        c("chrome", x, y, h - head - 14, 29, 15)
        if i in (2, 6):
            m.oval("powder", x, y, h - head - 20, 57, 63, 29)
        else:
            rail(m, "steel", 7, (x, y - 15, h - head - 16), (x + 20, y - 62, h - head - 16))
            rail(
                m,
                "walnut" if j == 8 else "rubber",
                12,
                (x + 18, y - 57, h - head - 16),
                (x + 44, y - 123, h - head - 16),
            )
        for side in SIGNS:
            c("steel", x + side * 7, y, h - head - 30, 4, 24)
        if i in (0, 4):
            c(metal, x, y, h + 14, 24, 39)
            c("chrome", x, y, h + 40, 9, 25)
            rail(m, "iron", 6, (x, y, h + 46), (x - 22, y - 95, h + 116))
            m.oval("wood", x - 22, y - 95, h + 116, 30, 39, 28)
    if i not in (2, 6):
        x = -w / 2 + 21
        rail(m, "chrome", 5, (x, 4, h - head + 3), (x, -4, h - head - 41), (x - 21, -57, 78))
        c("black", x, -7, h - head - 37, 9, 26)
    if i == 5:
        # Bar machines have an elevated cup fence and a second steam wand.
        x = w / 2 - 20
        rail(m, "chrome", 6, (x, 0, h - head + 4), (x, -3, h - head - 55), (x + 24, -65, 80))
        for side in SIGNS:
            rail(
                m,
                "steel",
                5,
                (side * x, -65, h - 3),
                (side * x, -65, h + 35),
                (side * x, 70, h + 35),
                (side * x, 70, h - 3),
            )
            b("steel", side * (w / 2 - 14), rear, h * 0.45, 24, d * 0.28, h * 0.63, 8)
            for t in range(4):
                c("opal", side * (55 + 17 * t), front - 2, h - head + 24, 5, 8, "y")
    elif i == 4:
        # Exposed vertical piston above the group head.
        c("chrome", 0, y, h + 22, 31, 47)
        c("black", 0, y, h + 47, 32, 6)
        for side in SIGNS:
            c("brass", side * 38, y, h + 13, 6, 33)
    elif i == 6:
        b("black", 0, 0, h, 28, 104, 9, 4)
        rail(
            m,
            "steel",
            6,
            (-42, -46, h - 3),
            (-42, -53, h + 26),
            (42, -53, h + 26),
            (42, -46, h - 3),
        )
    elif i == 8:
        for side in SIGNS:
            c("blackmetal", side * (w * 0.5 - 16), front - 1, h - head * 0.5, 13, 20, "y")
            c("brass", side * (w * 0.5 - 16), front - 13, h - head * 0.5, 9, 8, "y")
    # Individual pressure gauges, controls and temperature readouts.
    z = h - head * 0.45
    if i in (4, 7, 8) or j == 4:
        for k in SIGNS:
            x = k * w * 0.21
            c(metal, x, front - 1, z, 22, 8, "y")
            c("ceramic", x, front - 5, z, 19, 4, "y")
            rail(m, "iron", 1.5, (x, front - 7, z), (x + k * 8, front - 7, z + 12))
    else:
        m.badge(
            "screen",
            (0, front - 1, z),
            (w * 0.38, 6, 23),
            ["93 C", "DOUBLE", "LUNGO", "STEAM", "94 C", "BREW", "SHORT", "READY", "93 C", "CAFE"][
                i
            ],
        )
        for side in SIGNS:
            c("chrome", w * 0.32 * side, front - 4, z, 11, 11, "y")
            c("black", w * 0.32 * side, front - 10, z, 8, 4, "y")
    if j == 0:
        b("smoke", w / 2 + 20, rear, 129, 59, d * 0.38, 219, 12)
        b("black", w / 2 + 20, rear, 240, 59, d * 0.38, 10, 4)
    elif j == 1:
        for k in range(3):
            rail(
                m,
                metal,
                4,
                (-w * 0.4, 28 + k * 23, h - 1),
                (-w * 0.4, 28 + k * 23, h + 20),
                (w * 0.4, 28 + k * 23, h + 20),
                (w * 0.4, 28 + k * 23, h - 1),
            )
    elif j == 2:
        x = w / 2 + 48
        b(body, x, 20, h * 0.5, 112, 127, h, 18)
        m.turn("smoke", x, 20, h - 2, [(0, 0), (30, 0), (60, 48), (60, 96), (0, 96)])
        c("iron", x, 20, h + 94, 61, 7)
        c("chrome", x, -45, h * 0.64, 25, 14, "y")
        for k in range(4):
            b("rubber", x, -44, 47 + k * 12, 69, 5, 4, 1)
    elif j == 3:
        for k in range(7):
            b("steel", 0, 11 + k * 13, h + 2, w - 25, 10, 6, 2)
    elif j == 4:
        c("iron", 0, front - 10, z, 10, 23, "y")
    elif j == 5:
        for k in range(3):
            b("chrome", 0, front + 2, h - 9 - 5 * k, w * 0.68, 9, 3, 1)
        for k in SIGNS:
            b("ceramic", k * (w * 0.5 - 5), rear, (h + 25) / 2, 21, d * 0.38, h - 26, 10)
    elif j == 6:
        for k in SIGNS:
            b(metal, k * (w / 2 - 4), 0, h - head / 2, 14, d * 0.77, head + 6, 6)
            b(metal, k * (w / 2 - 4), 0, 22, 14, d * 0.97, 29, 6)
    elif j == 7:
        for k in SIGNS:
            c("copper", k * w * 0.26, 58, h + 20, 34, 46)
            c("brass", k * w * 0.26, 58, h + 44, 16, 7)
    elif j == 8:
        for k in SIGNS:
            for t in range(5):
                b("acacia", k * (w / 2 - 7), rear + 16 * (t - 2), h * 0.48, 17, 13, h * 0.78, 4)
    else:
        for k in SIGNS:
            b("leather", k * (w / 2 - 6), rear, h * 0.47, 25, d * 0.36, h * 0.76, 10)
        b("hide", 0, -d / 2, 20, w - 24, 5, 17, 3)
    m.mass = round(w * d * h * 0.00026)


@family(
    "seating100",
    "dining_chairs",
    "home",
    "windsor_chair ladder_chair upholstered_chair wishbone_chair slat_chair barrel_chair club_chair spindle_chair scoop_chair directors_chair",
    "sled trestle star_base turned_leg waterfall pedestal splayed cafe square_frame rocker",
)
def seat(m, i, j):
    b = m.box
    wood = WOOD[(j + 2 * i) % 5]
    cloth = (
        "flax",
        "denim",
        "sage",
        "leather",
        "navy",
        "plum",
        "canvas",
        "hide",
        "cotton",
        "fabric",
    )[i]
    frame = wood if j not in (0, 2, 5, 7) else "blackmetal"
    w = 445 + 13 * (i % 4)
    x = w / 2 - 39
    z = 430
    slab(m, wood, z, w / 2, 39, 9, aspect=0.94, power=0.46)
    if i not in (0, 1, 4, 7):
        slab(m, cloth, z + 30, w / 2 - 7, 49, 21, aspect=0.92, power=0.54)
    # Mechanical load paths under the seat.
    if j in (2, 5):
        m.cylinder("steel", 0, 0, 394, 119, 39)
        m.cylinder("blackmetal", 0, 0, 207, 33, 358)
        m.cylinder("chrome", 0, 0, 101, 42, 133)
        if j == 5:
            slab(m, "blackmetal", 22, 208, 44, 14)
        else:
            for a, d in orbit(5, 210):
                rail(m, "steel", 15, (0, 0, 69), (a * 0.7, d * 0.7, 51), (a, d, 38))
                m.cylinder("rubber", a, d, 24, 24, 29, "x")
    elif j == 4:
        for sign in SIGNS:
            b(wood, sign * (x - 7), 0, 208, 41, 335, 416, 11)
        b(wood, 0, 0, 162, 2 * x, 32, 74, 5)
    else:
        for sign in SIGNS:
            a = sign * (x - 14)
            if j in (0, 9):
                foot = 22 if j == 0 else 44
                for q in SIGNS:
                    rail(m, frame, 16, (a, q * 135, 425), (a, q * 163, foot))
                if j == 0:
                    rail(m, frame, 16, (a, -163, 16), (a, 163, 16))
                else:
                    rail(
                        m,
                        frame,
                        20,
                        (a, -355, 94),
                        (a, -155, 31),
                        (a, 0, 13),
                        (a, 155, 31),
                        (a, 355, 94),
                    )
            elif j == 1:
                b(wood, a, 0, 222, 55, 84, 387, 7)
                b(wood, a, 0, 25, 64, 397, 50, 7)
                b(wood, a, 0, 399, 57, 306, 42, 8)
            else:
                for q in SIGNS:
                    if j == 3:
                        m.turn(
                            wood,
                            a,
                            q * 146,
                            0,
                            [
                                (0, 0),
                                (15, 0),
                                (19, 15),
                                (12, 47),
                                (22, 109),
                                (13, 132),
                                (18, 150),
                                (15, 203),
                                (25, 321),
                                (18, 358),
                                (22, 420),
                                (0, 420),
                            ],
                        )
                    elif j == 8:
                        b(wood, a, q * 148, 208, 36, 39, 416, 5)
                    else:
                        rail(
                            m,
                            frame,
                            13 if j == 7 else 21,
                            (a * 1.21, q * 205, 16),
                            (a * 0.83, q * 126, 415),
                        )
                if j in (7, 8):
                    rail(m, frame, 10, (a, -169, 171), (a, 169, 171))
        if j in (1, 8):
            b(wood, 0, 0 if j == 1 else -148, 176, 2 * x - 4, 31, 39, 4)
    # Backrest shapes with joinery entering the supporting posts.
    h = (404, 367, 385, 285, 430, 241, 315, 376, 256, 321)[i]
    for s in SIGNS:
        m.cylinder(wood, s * (x - 17), 144, z + h / 2, 18, h + 16)
    if i in (0, 4, 7):
        count = {0: 7, 4: 4, 7: 10}[i]
        for k in range(count):
            a = (x - 20) * (2 * (k + 1) / (count + 1) - 1)
            if i == 4:
                b(wood, a, 144, z + h / 2, 48, 17, h, 6)
            else:
                m.cylinder(wood, a, 144, z + h / 2, 9 if i == 0 else 7, h)
        b(wood, 0, 144, z + h, 2 * x + 35, 43, 58, 16)
        if i == 7:
            b(wood, 0, 144, z + h - 77, 2 * x, 29, 24, 8)
    elif i == 1:
        for k in range(3):
            b(wood, 0, 144, z + h - 48 - k * 89, 2 * x, 27, 57, 8)
    elif i in (3, 5):
        rail(
            m,
            wood if i == 3 else cloth,
            21 if i == 3 else 47,
            (-x, -83, z + h - 64),
            (-x, 144, z + h),
            (0, 185, z + h),
            (x, 144, z + h),
            (x, -83, z + h - 64),
        )
        if i == 3:
            for s in SIGNS:
                rail(m, wood, 15, (0, 143, z + 11), (s * 94, 161, z + h))
        else:
            b(cloth, 0, 153, z + h * 0.54, w - 59, 74, h, 30)
    else:
        b(cloth, 0, 151, z + h * 0.61, w - 44, 67 if i != 9 else 16, h * 0.81, 31)
        if i == 2:
            for k in (-1, 0, 1):
                m.oval("leather", k * 94, 117, z + h * 0.65, 18, 10, 18)
        if i in (6, 9):
            for s in SIGNS:
                b(wood, s * x, -98, 523, 34, 34, 193, 5)
                b(cloth if i == 6 else wood, s * (x - 5), 0, 621, 65, 335, 51, 13)
    m.mass = round(4200 + 84 * (i + j) + 58 * len(m.shapes))


@family(
    "instruments100",
    "photographic_cameras",
    "office",
    "rangefinder slr_camera pocket_camera field_camera studio_camera viewfinder_camera reportage_camera flash_camera cine_camera survey_camera",
    "pancake telephoto macro hooded cine_prime fisheye zoom portrait bellows wide_angle",
)
def camera(m, i, j):
    b, c = m.box, m.cylinder
    w = (138, 151, 115, 161, 166, 131, 153, 125, 172, 168)[i]
    h = (82, 87, 75, 112, 137, 93, 101, 91, 100, 128)[i]
    d = (58, 83, 37, 88, 121, 52, 74, 58, 110, 135)[i]
    case = (
        "leather",
        "black",
        "steel",
        "walnut",
        "iron",
        "space_gray",
        "powder",
        "canvas",
        "blackmetal",
        "mint",
    )[i]
    metal = ("steel", "blackmetal", "brass", "chrome", "space_gray")[i % 5]
    y = -d / 2
    b(case, 0, 0, h / 2, w, d, h, 9)
    b(metal, 0, 0, 5, w + 0.5, d + 0.5, 10, 4)
    b(metal, 0, 0, h - 7, w + 1, d + 1, 15, 4)
    b("screen", 0, -y, h * 0.47, w * 0.65, 6, h * 0.52, 3)
    for x in (-w * 0.33, w * 0.33):
        c(metal, x, 0, h + 5, 11, 12)
        c("black", x, 0, h + 11, 9, 3)
        c(metal, x, 0, h + 13, 5, 2)
    if i in (0, 2, 5, 7):
        b("black", w / 2 - 19, y, h - 9, 23, 4, 11, 1)
        b("smoke", w / 2 - 19, y - 2, h - 9, 16, 3, 8, 1)
    if i in (1, 6, 8):
        b("rubber", w / 2 - 9, y + 5, h * 0.46, 27, 32, h * 0.76, 11)
        c("enamel", w / 2 - 11, y + 6, h * 0.84, 7, 8)
        b("black", 0, -y - 4, h - 3, 43, 22, 25, 8)
    if i in (1, 4):
        m.plate(
            metal,
            [(-31, h - 3), (31, h - 3), (15, h + 20), (-15, h + 20)],
            0,
            d * 0.77,
            edge=1.5,
            side=True,
        )
        b("powder", 0, 0, h + 21, 24, 30, 5)
    elif i == 3:
        for x in SIGNS:
            b("brass", x * w * 0.4, 0, h * 0.5, 9, d + 5, h + 2)
        rail(m, "hide", 5, (-43, 0, h), (-29, 0, h + 25), (29, 0, h + 25), (43, 0, h))
    elif i == 5:
        b("iron", 0, 0, h + 9, 42, 33, 19)
        c("screen", 0, -17, h + 9, 8, 6, "y")
    elif i == 6:
        b("hide", 0, 0, h + 7, 42, 42, 15, 5)
        c("chrome", 0, 0, h + 15, 15, 5)
    elif i == 7:
        b("black", 0, 0, h + 14, 19, 19, 32)
        b("space_gray", 0, 0, h + 40, 64, 33, 33, 6)
        b("opal", 0, -17, h + 40, 56, 4, 23, 1)
    elif i == 8:
        rail(m, "rubber", 6, (-44, 0, h), (-38, 0, h + 38), (38, 0, h + 38), (44, 0, h))
        for x in SIGNS:
            c("chrome", x * 38, -12, 6, 6, d + 32, "y")
    elif i == 9:
        b("iron", 0, 0, h + 17, 70, 66, 35, 7)
        c("black", 0, -34, h + 17, 16, 18, "y")
        c("smoke", 0, -43, h + 17, 12, 6, "y")
    elif i == 0:
        b("chrome", 0, 0, h + 3, 32, 28, 6)
    r = (26, 32, 29, 32, 30, 34, 33, 30, 28, 33)[j]
    z = h * 0.48
    c("steel", 0, y, z, r + 2, 10, "y")
    offset = 4
    stages = (
        [(22, 10)],
        [(26, 26), (25, 42), (33, 36), (37, 18)],
        [(28, 16), (26, 14), (24, 23)],
        [(29, 20), (32, 34), (37, 16)],
        [(31, 21), (35, 9), (32, 18), (35, 7), (31, 16)],
        [(32, 22), (35, 11)],
        [(30, 28), (34, 24), (31, 16), (29, 31)],
        [(32, 29), (31, 18)],
        [(28, 8)] * 8,
        [(30, 15), (37, 20), (38, 12)],
    )[j]
    for k, (radius, length) in enumerate(stages):
        mat = "hide" if j == 8 else ("rubber" if k % 2 else "blackmetal")
        if j == 8:
            b(
                mat,
                0,
                y - offset - length / 2,
                z,
                2 * radius + (k % 2) * 8,
                length + 1,
                2 * radius + (k % 2) * 8,
                2,
            )
        else:
            c(mat, 0, y - offset - length / 2, z, radius, length + 1, "y", 56)
            for v in range(min(4, length // 6)):
                c("iron", 0, y - offset - 3 - 3 * v, z, radius + 1, 1.7, "y", 56)
        offset += length
    r = stages[-1][0]
    c("brass" if j == 4 else "chrome", 0, y - offset, z, r, 3, "y")
    m.ring("black", 0, y - offset - 3, z, r, 6, r - 6, "y")
    m.oval("smoke", 0, y - offset - 3, z, (r - 4) * 2, 27 if j == 5 else 7, (r - 4) * 2)
    if j == 3:
        m.ring("powder", 0, y - offset - 19, z, r + 1, 36, r - 2, "y")
    m.mass = round(w * h * d * 0.00055 + offset * 2)


@family(
    "workshop100",
    "craft_tools",
    "workshop",
    "scratch_awl socket_driver bevel_chisel cabinet_scraper center_punch burnisher marking_knife tack_hammer wood_gouge carving_mallet",
    "palm_grip fluted ratcheting long_reach ball_end twin_ferrule ribbed faceted pear_grip cushioned",
)
def handtool(m, i, j):
    # Tool lies flat with the working end towards +Y.
    wood = WOOD[j % 5]
    handle = (
        "walnut",
        "maple",
        "powder",
        "oak",
        "moss",
        "acacia",
        "rubber",
        "white_oak",
        "leather",
        "black",
    )[j]
    metal = METAL[(j + 2) % 5]
    length = (79, 113, 119, 166, 93, 142, 127, 118, 96, 132)[j]
    profiles = (
        [(11, 0), (20, 5), (25, 22), (22, 37), (13, 60), (14, 79)],
        [(12, 0), (18, 5), (17, 76), (12, 83), (14, 103), (14, 113)],
        [(14, 0), (19, 6), (19, 45), (15, 64), (18, 72), (18, 119)],
        [(12, 0), (16, 13), (12, 42), (14, 129), (17, 145), (13, 166)],
        [(9, 0), (20, 5), (24, 20), (20, 33), (12, 43), (11, 73), (17, 85), (14, 93)],
        [(13, 0), (18, 23), (15, 84), (11, 112), (15, 142)],
        [(15, 0), (19, 15), (17, 82), (14, 106), (21, 113), (15, 127)],
        [(14, 0), (19, 6), (19, 91), (14, 103), (14, 118)],
        [(11, 0), (23, 11), (24, 32), (20, 46), (12, 72), (16, 90), (14, 96)],
        [(13, 0), (18, 6), (18, 32), (13, 67), (16, 85), (17, 95), (14, 110), (19, 122), (14, 132)],
    )
    u, v = profiles[j][0][0], profiles[j][-1][0]
    grip = m.turn(
        handle,
        0,
        -length,
        0,
        [(0, 0), *profiles[j], (0, length)],
        "y",
        sides=8 if j == 7 else 48,
        teeth=8 if j == 1 else 0,
    )
    m.grasp(grip)
    c = m.cylinder
    c("brass" if j != 2 else "steel", 0, -2, 0, v + 1, 10, "y")
    c("steel", 0, 4, 0, 10, 5, "y")
    if j in (2, 5, 9):
        c(metal, 0, -length + 2, 0, u + 4, 9, "y")
    if j == 4:
        c("brass", 0, -length, 0, 10, 6, "y")
        c("blackmetal", 0, -length + 51, 0, 13, 5, "y")
    if j == 6:
        for k in range(7):
            m.ring("powder", 0, -length + 20 + 10 * k, 0, 20 - k * 0.27, 4, 15, "y")
    if j == 2:
        c("enamel", 0, -19, 0, 19, 8, "y")
        m.box("black", 0, -19, 19, 9, 6, 5, 2)
    if j == 9:
        for side in SIGNS:
            m.oval("rubber", side * 11, -64, 0, 14, 85, 21)
    if j == 3:
        for k in range(3):
            c("hide", 0, -length + 8 * k + 6, 0, 16.5, 4, "y")
    if i in (0, 4, 5):
        length2 = 87 if i == 0 else 55 if i == 4 else 127
        radius = 4 if i == 0 else 7 if i == 4 else 6
        m.turn(
            "steel",
            0,
            4,
            0,
            [
                (0, 0),
                (radius, 0),
                (radius, length2 * (0.43 if i == 0 else 0.86)),
                (radius if i == 5 else 0.35, length2),
                (0, length2),
            ],
            "y",
        )
        if i == 5:
            m.oval("chrome", 0, length2 + 4, 0, 12, 14, 12)
    elif i == 1:
        c("chrome", 0, 61, 0, 5, 114, "y")
        c("steel", 0, 119, 0, 10, 12, "y")
        m.ring("chrome", 0, 132, 0, 11, 18, 7, "y", 6)
    elif i in (2, 3, 6):
        c("steel", 0, 20, 0, 6, 32, "y")
        outline = {
            2: [(-7, 30), (7, 30), (14, 60), (14, 140), (-14, 140), (-14, 60)],
            3: [(-6, 30), (6, 30), (46, 82), (46, 106), (-46, 106), (-46, 82)],
            6: [(-6, 30), (6, 30), (10, 59), (10, 92), (-10, 119), (-10, 59)],
        }[i]
        m.plate("steel", outline, 0, 5 if i != 3 else 2, edge=0.32)
        if i != 6:
            m.box(
                "chrome",
                0,
                139 if i == 2 else 105,
                0,
                28 if i == 2 else 92,
                5,
                5.5 if i == 2 else 2.5,
                0.3,
            )
    elif i == 8:
        c("steel", 0, 20, 0, 6, 32, "y")
        m.turn(
            "steel",
            0,
            31,
            0,
            [(0, 0), (7, 0), (13, 16), (13, 82), (11, 84), (10, 22), (0, 21)],
            "y",
        )
    else:
        c(wood, 0, 69, 0, 11, 132, "y")
        if i == 7:
            m.turn(
                "iron",
                0,
                126,
                0,
                [(0, -64), (12, -64), (12, -54), (9, -50), (14, -16), (14, 15), (4, 64), (0, 64)],
                "x",
            )
            c("chrome", -64, 126, 0, 12, 2, "x")
        else:
            c("maple", 0, 116, 0, 35, 105, "x")
            for side in SIGNS:
                c("hide", side * 52, 116, 0, 36, 8, "x")
    m.mass = round(85 + length * 0.6 + (230 if i in (7, 9) else 5 * i))
