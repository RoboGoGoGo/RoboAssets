"""Produce, baked goods and support equipment for the growing bench."""

from math import cos, pi, sin

from ..construction import Block as B
from ..construction import Stock, brass, green, rim, rod, row, steel, wood
from ..model import Finish, Site
from ..robots.bodywork import panel
from .parts import grip, label, lathe, oval, rounded, shaped, slate, target, tube


def _food(rgb, roughness=0.61):
    return Stock("food", Finish(rgb, roughness), 0.5)


def chocolate_slabs(w, d, h, coat, n):
    # Each tile has a draft angle for release from the mold and a flat crown.
    colors = {
        3: (181, 104, 51),
        4: (246, 222, 182),
        5: (126, 69, 39),
        6: (68, 37, 29),
        7: (202, 109, 103),
        8: (87, 48, 33),
    }
    chocolate = _food(colors[n], 0.37)
    columns = 2 if n in (3, 4) else (4 if n == 8 else 3)
    yield from grip(rounded(chocolate, w, d, 0.31 * h, corner=0.032), "x")
    pitch = w / columns
    for j in range(n):
        y = ((j + 0.5) / n - 0.5) * d
        tablet = shaped(
            chocolate,
            0.963 * pitch,
            0.965 * d / n,
            0.69 * h,
            (
                (0, 1, 1, 0.071),
                (0.76, 0.89, 0.87, 0.122),
                (0.96, 0.8, 0.77, 0.147),
                (1, 0.74, 0.72, 0.154),
            ),
            y=y,
            z=0.31 * h,
        )
        yield from row(columns, pitch, tablet)


def egg_cartons(w, d, h, coat, n):
    pitch = (w - 5) / n
    dia = min(pitch * 0.886, d * 0.411)
    egg = _food((222, 174, 129) if n in (3, 5) else (246, 238, 210), 0.49)
    # Point up. The shoulder is above the equator and the blunt end is fuller.
    profile = (
        (0, 0),
        (0.022, 0.347),
        (0.087, 0.636),
        (0.189, 0.845),
        (0.317, 0.969),
        (0.437, 1),
        (0.55, 0.985),
        (0.704, 0.884),
        (0.842, 0.708),
        (0.941, 0.454),
        (0.987, 0.224),
        (1, 0),
    )
    yield from grip(rounded(coat, w, d, 0.081 * h, corner=0.107))
    for y in (-0.232 * d, 0.232 * d):
        yield from row(n, pitch, lathe(egg, dia, 0.919 * h, profile, y=y, z=0.081 * h))
        cup = (
            (0, 0.691),
            (0.74, 0.924),
            (0.92, 1),
            (1, 0.974),
            (1, 0.89),
            (0.07, 0.599),
            (0, 0.691),
        )
        yield from row(n, pitch, lathe(coat, dia * 1.099, 0.407 * h, cup, y=y, z=0.081 * h))
    yield from row(
        n - 1,
        pitch,
        lathe(
            coat,
            0.61 * dia,
            0.608 * h,
            ((0, 0), (0, 1), (0.94, 0.314), (1, 0.21), (1, 0)),
            z=0.081 * h,
        ),
    )
    yield from row(2, d - 3, B(coat, w - 8, 3, 0.393 * h, z=0.081 * h), "y")
    yield from row(2, w - 3, B(coat, 3, d, 0.393 * h, z=0.081 * h))
    yield from row(2, 0.53 * w, B(coat, 0.127 * w, 3, 0.081 * h, y=1.5 - d / 2, z=0.474 * h))


def produce_punnets(w, d, h, coat, n):
    varieties = {
        2: ("PLUMS", (100, 46, 79)),
        3: ("APRICOTS", (249, 160, 57)),
        4: ("TOMATOES", (206, 47, 33)),
        5: ("CHERRIES", (150, 23, 48)),
        6: ("BLUEBERRIES", (65, 73, 118)),
        7: ("GRAPES", (152, 180, 68)),
    }
    name, rgb = varieties[n]
    yield from grip(rounded(coat, w - 5, d - 5, 0.105 * h, corner=0.131))
    yield from rim(coat, w - 5, d - 5, 0.461 * h, 3, z=0.105 * h)
    yield from rim(coat, w, d, 0.063 * h, 6, z=0.566 * h)
    yield B(coat, w * 0.521, 1.8, 0.331 * h, y=1.6 - d / 2, z=0.173 * h, name="produce_band")
    yield label("produce_band", name, face="front", style="paper")
    pitch = (w - 13) / n
    rows = max(2, round((d - 13) / pitch))
    row_pitch = (d - 13) / rows
    dia = 0.956 * min(pitch, row_pitch)
    base = 0.105 * h
    # Reserve space for the cherry stems. Narrower punnets of berries need
    # more layers to reach the same fill height without elongating the fruit.
    ceiling = 0.758 * h if n == 5 else h
    # A half-pitch offset nests the fruit in the gaps in the layer below.
    # Keep both edge columns supported on the widest two-column trays.
    stagger = pitch < 1.22 * dia
    spacing = 0.762 if stagger else 0.974
    layers = 1 + max(0, round(((ceiling - base) / dia - 1) / spacing))
    step = (ceiling - base) / (1 + spacing * (layers - 1))
    deck = ceiling - step
    for layer in range(layers - 1):
        count = n - 1 if stagger and (layers - layer) % 2 == 0 else n
        for j in range(rows):
            y = row_pitch * (j - (rows - 1) / 2)
            fruit = oval(_food(rgb), dia, dia, step, y=y, z=base + spacing * layer * step)
            yield from row(count, pitch, fruit)
    skin = (
        (0, 0),
        (0.048, 0.466),
        (0.134, 0.719),
        (0.338, 0.963),
        (0.49, 1),
        (0.719, 0.928),
        (0.866, 0.735),
        (0.963, 0.487),
        (1, 0.261),
        (0.937, 0.105),
        (0.929, 0),
    )
    for i in range(n):
        for j in range(rows):
            x = pitch * (i - (n - 1) / 2 + 0.018 * cos(7 * j + i))
            y = row_pitch * (j - (rows - 1) / 2 + 0.017 * sin(5 * i + j))
            shade = ((i * 3 + 2 * j) % 5 - 2) * 6
            tint = tuple(min(255, c + shade) for c in rgb)
            top = ceiling - 0.052 * step * ((3 * i + j) % 4)
            length = top - deck
            if n == 7:
                yield oval(_food(tint, 0.45), dia, 0.935 * dia, length, x, y, deck)
                continue
            yield lathe(_food(tint, 0.4), dia, length, skin, x, y, deck)
            if n == 4:
                for angle in (0, 60, 120):
                    yield panel(
                        _food(green.finish.rgb),
                        0.376 * dia,
                        0.088 * dia,
                        0.039 * dia,
                        x,
                        y,
                        top - 0.024 * dia,
                        0.015 * dia,
                        yaw=angle,
                    )
            elif n in (2, 3):
                yield rod(
                    _food((142, 82, 42)), "z", 0.105 * step, 0.065 * dia, x, y, top - 0.105 * step
                )
            elif n == 5:
                stalk = _food((91, 110, 51))
                dx = (-1 if i % 2 else 1) * 0.188 * dia
                elbow = (x + dx, y * 0.81, top + 0.106 * h)
                yield tube(stalk, (x, y, top - 0.109 * step), elbow, 1.1)
                yield tube(stalk, elbow, (x + 1.18 * dx, y * 0.539, top + 0.233 * h), 0.94)
            elif n == 6:
                yield rod(
                    _food((48, 50, 72)), "z", 0.056 * step, 0.177 * dia, x, y, top - 0.095 * step
                )


def sushi_trays(w, d, h, coat, n):
    nori = _food((39, 51, 41), 0.45)
    rice = _food((247, 240, 217))
    salmon = _food((242, 127, 79))
    avocado = _food((151, 178, 75))
    tamago = _food((250, 192, 64))
    cucumber = _food((197, 218, 123))
    peel = _food((57, 115, 66))
    yield from grip(rounded(coat, w, d, 0.151 * h, corner=0.173))
    yield from rim(coat, w - 3, d - 3, 0.197 * h, 3, z=0.151 * h)
    # The larger assortments form two staggered rows. The odd row has one
    # fewer roll and is centered between its neighbors in front.
    cols = (n + 1) // 2 if n >= 7 else n
    pitch = (w - 12) / cols
    dia = min(0.911 * pitch, (0.389 if n >= 7 else 0.73) * d)
    # Pack the rolls together. Where space permits, separate a dipping cup
    # from the rice with a molded divider.
    extra = w - 12 - cols * 1.095 * dia
    shift = 0
    if extra > 0.34 * d:
        pitch = 1.095 * dia
        shift = -extra / 2
        x = (w - 12 - extra) / 2
        yield B(coat, 2, d - 9, 0.223 * h, x=x - extra / 2, z=0.151 * h)
        cup = min(0.819 * extra, 0.734 * d)
        yield lathe(
            coat,
            cup,
            0.512 * h,
            (
                (0, 0),
                (0, 0.684),
                (0.097, 0.756),
                (0.91, 1),
                (1, 1),
                (1, 0.905),
                (0.14, 0.675),
                (0.14, 0),
            ),
            x=x,
            z=0.151 * h,
        )
        yield lathe(
            _food((84, 41, 24), 0.15),
            cup,
            0.251 * h,
            ((0, 0), (0, 0.677), (1, 0.809), (1, 0)),
            x=x,
            z=0.222 * h,
        )
    for i in range(n):
        row_id, col = divmod(i, cols)
        count = cols if not row_id else n - cols
        x = shift + pitch * (col - (count - 1) / 2)
        y = (row_id - 0.5) * 0.42 * d if n >= 7 else 0
        inside_out = n == 3 or (n >= 7 and i % 2)
        yield rod(rice if inside_out else nori, "z", 0.809 * h, dia, x, y, 0.151 * h)
        if inside_out:
            yield rod(nori, "z", 0.027 * h, 0.536 * dia, x, y, 0.953 * h)
        else:
            yield rod(rice, "z", 0.034 * h, 0.872 * dia, x, y, 0.946 * h)
        if n == 6 or (n == 7 and i % 3 == 0):
            # Cucumber batons retain a strip of dark peel on their cut ends.
            yield rounded(peel, 0.313 * dia, 0.349 * dia, 0.032 * h, x, y, 0.964 * h)
            yield rounded(
                cucumber, 0.229 * dia, 0.295 * dia, 0.014 * h, x + 0.024 * dia, y, 0.986 * h
            )
        else:
            filling = (salmon, avocado, tamago) if n != 4 else (salmon, salmon, cucumber)
            for k, fill in enumerate(filling):
                angle = (k * 2 * pi / 3) + i * 0.51
                yield rounded(
                    fill,
                    0.19 * dia,
                    0.161 * dia,
                    0.036 * h,
                    x + 0.123 * dia * cos(angle),
                    y + 0.123 * dia * sin(angle),
                    0.964 * h,
                )
        # Short scattered grains break up the cut surface of the rice.
        for j in range(7):
            angle = j * 2 * pi / 7 + 1.17 * i
            r = (0.34 + 0.026 * sin(3 * angle)) * dia
            z = (0.955 if inside_out else 0.975) * h
            yield panel(
                _food((231, 219, 189)),
                0.081 * dia,
                0.037 * dia,
                0.014 * h,
                x + r * cos(angle),
                y + r * sin(angle),
                z,
                0.004 * h,
                yaw=(j * 47 + i * 33) % 180,
            )


def bakery_loaves(w, d, h, coat, n):
    crust = _food(
        {
            4: (125, 70, 38),
            5: (189, 96, 36),
            6: (186, 112, 54),
            7: (188, 121, 65),
            8: (145, 88, 45),
            9: (221, 155, 88),
        }[n]
    )
    yield from grip(rounded(crust, w * 0.905, d, 0.46 * h, corner=0.091), "x")
    # Pan loaves bulge above the rim, with a rounded crown on each section.
    segment = shaped(
        crust,
        w,
        0.993 * d / n,
        0.608 * h,
        (
            (0, 0.903, 1, 0.096),
            (0.29, 1, 1, 0.156),
            (0.64, 0.963, 0.953, 0.235),
            (0.866, 0.764, 0.813, 0.349),
            (0.965, 0.477, 0.596, 0.422),
            (1, 0.204, 0.29, 0.464),
        ),
        z=0.392 * h,
    )
    yield from row(n, d / n, segment, "y")
    if n in (6, 7, 8):
        grain = _food((228, 192, 136))
        for i in range(n):
            y = ((i + 0.5) / n - 0.5) * d
            yield from row(3, 0.117 * w, oval(grain, 4, 9, 2.9, y=y, z=h - 2.9))


def seed_trays(w, d, h, coat, n):
    # Shared dividers keep the cells open and join the tapered tray to the lip.
    yield shaped(
        coat,
        w - 12,
        d - 12,
        0.27 * h,
        ((0, 0.87, 0.83, 0.041), (0.09, 0.895, 0.871, 0.041), (1, 1, 1, 0.032)),
    )
    pitch, depth = (w - 15) / n, (d - 15) / 3
    yield from rim(coat, w - 12, d - 12, 0.651 * h, 2, z=0.27 * h)
    left, right, front, back = rim(coat, w, d, 0.079 * h, 8, z=0.921 * h)
    yield left
    yield right
    yield from grip(front, opposite=back)
    yield from row(n - 1, pitch, B(coat, 2, d - 16, 0.719 * h, z=0.27 * h))
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        yield from row(2, depth, B(coat, pitch - 2, 2, 0.719 * h, x=x, z=0.27 * h), "y")
        yield from row(
            3, depth, rod(slate, "z", 1, 0.163 * min(pitch, depth), x=x, z=0.27 * h), "y"
        )


def garden_forks(w, d, h, coat, n):
    handle = (
        (0, 0),
        (0, 0.56),
        (0.029, 0.84),
        (0.1, 1),
        (0.249, 0.97),
        (0.65, 0.763),
        (0.837, 0.747),
        (0.944, 0.86),
        (1, 0.84),
        (1, 0),
    )
    yield from grip(lathe(wood, h, 0.437 * d, handle, y=-0.2815 * d, axis="y"), "x")
    yield rod(brass, "y", 0.062 * d, 0.859 * h, y=-0.032 * d, z=0.0705 * h)
    yield rod(steel, "y", 0.209 * d, 0.324 * h, y=0.1035 * d, z=0.338 * h)
    yield rounded(coat, w, 0.091 * d, 0.383 * h, y=0.25 * d, z=0.31 * h, corner=0.311)
    # The tines turn downward toward the tip.
    yield from row(
        n,
        0.89 * w / n,
        shaped(
            coat,
            0.659 * w / n,
            0.211 * d,
            0.694 * h,
            (
                (0, 1, 0.489, 0.173, 0, 0.255),
                (0.405, 0.953, 0.469, 0.238, 0, 0.22),
                (0.815, 0.76, 0.366, 0.255, 0, -0.112),
                (1, 0.179, 0.164, 0.224, 0, -0.418),
            ),
            y=0.3945 * d,
            z=0.013 * h,
            axis="y",
        ),
    )


def plant_labels(w, d, h, coat, n):
    sign = rounded(coat, w, 0.428 * d, h - 0.32, y=0.286 * d, corner=0.115)
    yield from row(2, 0.861 * w, B(coat, 0.023 * w, 0.318 * d, 0.32, y=0.286 * d, z=h - 0.32))
    yield from grip(sign, "x")
    yield label(
        "grip",
        {2: "BASIL", 3: "APPLE", 4: "THYME", 5: "MINT", 6: "SALVIA", 7: "PEAS"}[n],
        style="paper",
        size=(0.721, 0.354),
        offset=(0, 0.151),
    )
    yield from row(
        n,
        0.107 * d / n,
        B(slate, 0.635 * w, 0.022 * d / n, 0.051 * h, y=0.192 * d, z=0.949 * h - 0.32),
        "y",
    )
    yield from target(
        shaped(
            coat,
            0.204 * w,
            0.576 * d,
            0.73 * h,
            (
                (0, 0.043, 0.213, 0.14),
                (0.273, 0.739, 0.91, 0.134),
                (0.927, 0.846, 1, 0.128),
                (1, 1, 1, 0.16),
            ),
            y=-0.212 * d,
            z=0.135 * h,
            axis="y",
        ),
        "insert",
        (0, -1, 0),
    )


def watering_cans(w, d, h, coat, n):
    y = 0.304 * d - w / 2
    yield lathe(
        coat,
        w,
        0.808 * h,
        (
            (0, 0),
            (0, 0.826),
            (0.04, 0.963),
            (0.116, 1),
            (0.796, 0.967),
            (0.883, 0.915),
            (0.946, 0.746),
            (0.983, 0.547),
            (1, 0.533),
            (1, 0.472),
            (0.897, 0.472),
            (0.793, 0.885),
            (0.123, 0.911),
            (0.095, 0),
        ),
        y=y,
        name="reservoir",
    )
    # Roll the reinforcing ribs around the wall without blocking the fill port.
    rib = ((0, 0.951), (0, 0.982), (0.31, 1), (0.69, 1), (1, 0.982), (1, 0.951), (0, 0.951))
    for i in range(n):
        yield lathe(coat, w, 0.016 * h, rib, y=y, z=(0.141 + 0.443 * i / n) * h)
    yield Site("fill", "reservoir", ("fill",), (0, 0, 1))
    # The rose is vertical at the end of the angled spout.
    yield tube(coat, (0, y - 0.411 * w, 0.221 * h), (0, -0.427 * d, 0.691 * h), 0.122 * w)
    yield rod(coat, "y", 0.058 * d, 0.204 * w, y=-0.447 * d, z=0.691 * h - 0.102 * w)
    yield from target(
        rod(steel, "y", 0.025 * d, 0.29 * w, y=-0.486 * d, z=0.691 * h - 0.145 * w),
        "pour",
        (0, -1, 0),
    )
    for i in range(6):
        a = i * pi / 3
        yield rod(
            slate,
            "y",
            0.003 * d,
            0.023 * w,
            x=0.09 * w * cos(a),
            y=-0.4985 * d,
            z=0.691 * h + w * (0.09 * sin(a) - 0.0115),
        )
    yield from grip(
        shaped(
            coat,
            0.128 * w,
            0.231 * d,
            0.721 * h,
            (
                (0, 0.91, 0.237, 0.426, 0, -0.337),
                (0.41, 1, 0.309, 0.477, 0, -0.32),
                (0.793, 1, 0.304, 0.476, 0, -0.18),
                (0.916, 1, 0.617, 0.479, 0, -0.047),
                (1, 0.85, 0.547, 0.445, 0, 0.034),
            ),
            y=0.3845 * d,
            z=0.173 * h,
            axis="y",
        ),
        "x",
    )
    yield tube(coat, (0, 0.46 * d, 0.637 * h), (0, 0.262 * d, 0.673 * h), 0.107 * w)
    yield from row(2, 0.767 * w, rod(coat, "z", 0.279 * h, 0.096 * w, y=y, z=0.681 * h))
    yield rod(coat, "x", 0.862 * w, 0.087 * h, y=y, z=0.913 * h)


def bird_feeders(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.081 * h, corner=0.085)
    yield from rim(coat, w - 5, d - 5, 0.045 * h, 5, z=0.081 * h)
    yield B(wood, 0.825 * w, 0.618 * d, 0.511 * h, y=0.069 * d, z=0.081 * h)
    pitch = 0.769 * w / n
    dia = min(0.67 * pitch, 0.193 * h)
    yield from row(n, pitch, rod(brass, "y", 4, dia, y=-0.24 * d - 2, z=0.221 * h))
    yield from row(
        n, pitch, rod(slate, "y", 2, dia * 0.819, y=-0.24 * d - 5, z=0.221 * h + 0.091 * dia)
    )
    yield from row(n, pitch, rod(wood, "y", 0.188 * d, 0.042 * h, y=-0.334 * d, z=0.153 * h))
    yield shaped(
        coat,
        w,
        d,
        0.214 * h,
        (
            (0, 1, 1, 0.044),
            (0.097, 1, 1, 0.044),
            (0.978, 0.097, 0.95, 0.197),
            (1, 0.07, 0.94, 0.238),
        ),
        z=0.592 * h,
    )
    yield B(wood, 0.091 * w, 0.975 * d, 0.048 * h, z=0.792 * h)
    yield from row(2, 0.131 * d, rod(steel, "z", 0.129 * h, 5, z=0.84 * h), "y")
    yield from grip(rod(steel, "y", 0.197 * d, 0.031 * h, z=0.969 * h), "x")
