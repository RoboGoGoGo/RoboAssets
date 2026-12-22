"""Alarm cases, inset dials, speaker grilles and lamp diffusers."""

from .housewares import board, rail, shell, slab
from .parts import orbit

K, W, G = "black", "white", "gold"


def front(m, c, r, d, z=0, y=0, p=1, aspect=1):
    return shell(
        m,
        c,
        [(r * 0.94, -d / 2), (r, -d * 0.38), (r, d * 0.38), (r * 0.96, d / 2)],
        pos=(0, y, z),
        axis=(0, -1, 0),
        power=p,
        aspect=aspect,
    )


def build(m, key):
    digital = {
        "rodstrafse_pill_clock": ("ded2b8", 171, 57, 83, 0.56),
        "rodbena_weather_clock": (W, 102, 51, 108, 0.1),
        "klockis_cube_clock": (W, 70, 32, 70, 0.23),
        "kupong_bridge_clock": (K, 70, 38, 42, 0.14),
        "ljungpipare_speech_clock": ("218f61", 83, 19, 55, 0.25),
    }
    if key in digital:
        c, w, d, h, p = digital[key]
        front(m, c, w / 2, d, p=p, aspect=h / w)
        if key == "kupong_bridge_clock":
            for x in (-29, 29):
                board(m, c, x, 0, -24, 12, d, 24, 3)
        if key == "ljungpipare_speech_clock":
            m.plate(c, [(6, -22), (30, -43), (30, -22)], 0, 16, side=True)
        if key == "rodbena_weather_clock":
            board(m, W, 0, 0, -50, 102, 52, 12)
        s = 0.58 if key in ("klockis_cube_clock", "kupong_bridge_clock") else 0.82
        board(m, "powder", 0, -d / 2, 0, w * s, 2, h * s * 0.83, 1)
        board(
            m,
            "screen" if key == "kupong_bridge_clock" else "cdd1c4",
            0,
            -d / 2 - 1,
            0,
            w * s - 2,
            1.5,
            h * s * 0.83 - 2,
        )
        u = min(w * s / 12, h * s / 8)
        ink = W if key == "kupong_bridge_clock" else "253135"
        for x, segments in zip((-4, -1.8, 1.8, 4), ("bc", "bc", "abcdg", "abcdef"), strict=True):
            for name, dx, dz in zip(
                "abcdefg",
                [0, 0.8, 0.8, 0, -0.8, -0.8, 0],
                [1.6, 0.8, -0.8, -1.6, -0.8, 0.8, 0],
                strict=True,
            ):
                if name in segments:
                    board(
                        m,
                        ink,
                        (x + dx) * u,
                        -d / 2 - 1.8,
                        dz * u,
                        u * (0.25 if dx else 1.41),
                        0.25,
                        u * (1.4 if dx else 0.25),
                        0.1,
                    )
        for z in (-0.73, 0.73):
            m.cylinder(ink, 0, -d / 2 - 1.8, z * u, 0.18 * u, 0.26, "y")
        if key == "klockis_cube_clock":
            for x, z in orbit(4, 26):
                m.cylinder("steel", x, -16, z, 2, 1, "y")
        else:
            for x in (-0.2 * w, 0, 0.2 * w):
                board(m, c, x, 0, h * 0.496, w * 0.13, d * 0.42, 6, 2)
        return
    dials = {
        "tjinga_dial_alarm": ("e2cb9c", 41, 51, 31),
        "flodkrafta_ribbon_clock": ("26976a", 41, 44, 35),
        "tallsparv_numeral_clock": (K, 139, 29, 135),
        "pugg_chrome_clock": ("chrome", 159, 45, 138),
        "skogssvala_oak_clock": ("maple", 120, 57, 110),
        "skarig_midnight_clock": ("24354c", 130, 38, 120),
        "kuttersmycke_pendant_clock": (G, 202, 64, 191),
        "bravur_railway_clock": (K, 295, 52, 265),
        "ikea_ps_1995_keyhole_clock": ("ed7229", 41, 51, 24),
        "svartgok_cork_clock": ("cork", 190, 40, 92),
        "ikea_ps_2026_pipe_clock": ("be202e", 70, 132, 58),
        "rotblota_wire_clock": ("brass", 209, 51, 198),
    }
    if key in dials:
        c, r, d, a = dials[key]
        front(m, c, r, d, p=0.23 if key in ("tjinga_dial_alarm", "skogssvala_oak_clock") else 1)
        if key == "tjinga_dial_alarm":
            front(m, "enamel", 6, 8, 32, -24)
        if key in ("flodkrafta_ribbon_clock", "ikea_ps_1995_keyhole_clock"):
            h = 105 if key == "flodkrafta_ribbon_clock" else 99
            m.plate(
                c,
                [
                    (-41, -h),
                    (0, -h + 32 if key == "flodkrafta_ribbon_clock" else -h),
                    (41, -h),
                    (31, 0),
                    (-31, 0),
                ],
                0,
                d - 1,
                edge=2,
                side=True,
            )
        if key == "ikea_ps_2026_pipe_clock":
            rail(m, c, 67, (0, 74, -305), (0, 74, 0), (0, 0, 0))
        if key == "kuttersmycke_pendant_clock":
            m.loop(G, 0, 0, 224, 56, 56, 5, "y")
        y = -d / 2
        m.ring(
            c,
            0,
            y,
            0,
            r * 0.99 if key not in ("tjinga_dial_alarm", "skogssvala_oak_clock") else a + 1,
            5,
            a - 1,
            "y",
            96,
        )
        color = G if key in ("skarig_midnight_clock", "rotblota_wire_clock") else K
        front(
            m,
            {
                "flodkrafta_ribbon_clock": "f2c6c4",
                "skarig_midnight_clock": "1e2e45",
                "skogssvala_oak_clock": "maple",
                "tallsparv_numeral_clock": "eee5ce",
            }.get(key, "opal"),
            a,
            2,
            y=y,
        )
        for i, (x, z) in enumerate(orbit(60, a * 0.91)):
            if i % 5 and key not in (
                "tallsparv_numeral_clock",
                "pugg_chrome_clock",
                "bravur_railway_clock",
                "kuttersmycke_pendant_clock",
                "tjinga_dial_alarm",
            ):
                continue
            q = 0.89 if i % 5 == 0 else 0.966
            rail(
                m,
                color,
                a * (0.015 if i % 5 == 0 else 0.004),
                (x, y - 0.95, z),
                (q * x, y - 0.95, q * z),
            )
            if i % 5 == 0 and key in (
                "tallsparv_numeral_clock",
                "pugg_chrome_clock",
                "bravur_railway_clock",
                "kuttersmycke_pendant_clock",
                "tjinga_dial_alarm",
            ):
                m.badge(
                    "eee5ce" if key == "tallsparv_numeral_clock" else "opal",
                    (0.79 * x, y - 1.18, 0.79 * z),
                    (0.24 * a, 1, 0.22 * a),
                    str((3 - i // 5) % 12 or 12),
                )
        for i, (x, z) in enumerate([(-0.49, 0.31), (0.68, 0.39), (-0.21, -0.81)]):
            rail(
                m,
                "enamel" if i == 2 else color,
                a * (0.026, 0.015, 0.006)[i],
                (-a * x * 0.18, y - 2 - i, z * a * -0.18),
                (a * x, y - 2 - i, z * a),
            )
        m.cylinder("brass", 0, y - 2, 0, a * 0.05, 7, "y")
        return
    if key in ("kallsup_cube_speaker", "vappeby_shower_speaker", "nattbad_speaker"):
        c, w, d, h = {
            "kallsup_cube_speaker": (W, 70, 70, 73),
            "vappeby_shower_speaker": ("e8a6a4", 76, 51, 76),
            "nattbad_speaker": ("e7bb55", 124, 92, 178),
        }[key]
        board(m, c, 0, 0, h / 2, w, d, h, 14 if key == "vappeby_shower_speaker" else 4)
        z = h - w / 2
        front(
            m,
            "flax" if key == "nattbad_speaker" else "mesh",
            w * 0.43,
            4,
            z,
            -d / 2,
            p=0.4 if key == "vappeby_shower_speaker" else 1,
        )
        if key == "nattbad_speaker":
            m.cylinder(c, 36, -48, 30, 13, 12, "y")
            m.cylinder("brass", 36, -54, 30, 10, 2, "y")
        else:
            for i in range(-6, 7):
                board(m, c, i * 4, -d / 2 - 2, z, 1.8, 1.5, 2 * (800 - (4 * i) ** 2) ** 0.5, 1)
            for x in [-12, 0, 12]:
                slab(m, c, h, 4, 2, x=x)
            if key == "vappeby_shower_speaker":
                rail(m, "blush", 2, (35, 0, 31), (68, 0, -38), (77, 0, -48), (40, 0, 32))
    elif key == "starkvind_purifier":
        front(m, K, 254, 146)
        front(m, "mesh", 250, 15, y=-75)
        m.loop("powder", 0, -79, 0, 496, 496, 6, "y")
        for s in (-1, 1):
            rail(
                m,
                "blackmetal",
                9,
                (s * 147, 0, -162),
                (s * 217, -40, -273),
                (s * 217, 55, -273),
                (s * 148, 30, -165),
            )
        board(m, K, 145, -82, 173, 35, 14, 19, 6)
    elif key == "vastmarke_charging_stand":
        slab(m, "cork", 39, 41, 78, 6)
        shell(m, "cork", [(40, -32), (41, 17), (38, 21)], axis=(0, -0.84, 0.54), pos=(0, -13, 89))
        shell(m, W, [(37, 20), (37, 23), (35, 24)], axis=(0, -0.84, 0.54), pos=(0, -13, 89))
    elif key == "blomprakt_horn_speaker":
        slab(m, "9c4431", 55, 49, 110, 9)
        for c, p in [
            ("973b27", [(54, -50), (90, -42), (113, -19), (114, 4), (106, 16), (97, 17)]),
            ("leather", [(99, 15), (96, 19), (85, 21)]),
        ]:
            shell(m, c, p, axis=(0, -0.56, 0.83), pos=(0, 0, 151), aspect=0.88)
        m.cylinder("copper", 0, -49, 50, 13, 10, "y")
    else:
        lamp = key == "kulglass_lamp_speaker"
        c = "82342a" if lamp else W
        r = 90 if lamp else 61
        slab(m, c, 67 if lamp else 36, r, 134 if lamp else 72, 9)
        m.cylinder(c, 0, -r, 42, 14, 20, "y")
        if lamp:
            shell(
                m,
                "blush",
                [(79, 115), (124, 128), (136, 150), (128, 235), (110, 283), (72, 312), (31, 320)],
                flutes=18,
                relief=0.033,
            )
        else:
            slab(m, "mesh", 85, 60, 32)
            shell(m, c, [(85, 94), (89, 101), (75, 187), (63, 205), (43, 211)])
            m.loop("steel", 0, 0, 169, 164, 165, 3, "y")
