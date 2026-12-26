"""Selvedge. Two long wings and a short hem plate for folding garments."""

from math import radians

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    mint = Finish((69, 152, 152), 0.38)
    sea = Finish((26, 73, 83), 0.43)
    cream = Finish((235, 227, 198), 0.41)
    orange = Finish((204, 89, 44), 0.31)
    b("core", sea, (0, 157, 9), (246, 295, 9), 4, solid=True)
    for i, x in enumerate((-96, 96)):
        b(f"mat_{i}", RUBBER, (x, 150, 2.5), (32, 270, 5), 2, solid=True)
        b(f"guide_{i}", cream, (x, 154, 13.55), (2, 244, 0.5), 0.24)
    for i in range(3):
        b(f"center_{i}", mint, (0, 246 + 12 * i, 14), (77 - i * 24, 5, 1.5), 0.7)
    marks = []
    joints = []
    sites = []
    for name, s, index, color in (
        ("left", -1, "1", mint),
        ("right", 1, "2", mint),
        ("hem", 0, "3", cream),
    ):
        # Local u runs across each leaf and v along its length.
        width, length = (200, 604) if s else (234, 274)
        x, y = (s * 239, 0) if s else (0, -148)

        def piece(tag, u, v, w, h, weight, *, key=name, cx=x, cy=y, mat=color):
            b(
                key + "_" + tag,
                mat,
                (cx + u, cy + v, 9),
                (w, h, 8),
                min(3.8, w * 0.46, h * 0.46),
                link=key,
                grams=weight,
            )

        for i, sign in enumerate((-1, 1)):
            piece(f"rail_{i}", sign * (width / 2 - 19), 0, 38, length, 42 if s else 17)
            piece(f"end_{i}", 0, sign * (length / 2 - 27), width - 72, 54, 27)
        # Smaller internal bridges leave long slots through the panel.
        n = 5 if s else 2
        pitch = (length - 94) / n
        for i in range(1, n):
            piece(f"rung_{i}", 0, i * pitch - (length - 94) / 2, width - 72, 20, 13)
        for i in range(3):
            piece(f"web_{i}", (i - 1) * (width - 55) / 4, 0, 16, length - 104, 16 if s else 7)
        if s:
            hx, hy = x + 80 * s, -109
            origin = (s * 131, 0, 19)
            axis = (0, -s, 0)
        else:
            hx, hy = 0, -259
            origin = (0, 0, 19)
            axis = (-1, 0, 0)
        grip = (31, 81, 6) if s else (83, 32, 6)
        b(name + "_grip", sea, (hx, hy, 14), grip, 2.9, link=name, grams=17)
        b(name + "_tag", orange, (hx, hy, 17), (25, 25, 2), 0.9, link=name)
        marks.append(
            Marking(name + "_step", name + "_tag", index, "top", (0.65, 0.74), style="key")
        )
        for k, t in enumerate((53, 175, 261) if s else (-72, 72)):
            a, bx = (origin[0], t) if s else (t, 0)
            pivot_axis = "y" if s else "x"
            b(
                f"{name}_pin_{k}",
                NICKEL,
                (a, bx, 19),
                (9, 54, 9) if s else (54, 9, 9),
                2,
                axis=pivot_axis,
            )
            b(
                f"{name}_eye_{k}",
                sea,
                (a, bx, 19),
                (14, 27, 14) if s else (27, 14, 14),
                3,
                axis=pivot_axis,
                link=name,
                grams=8,
            )
            b(
                f"{name}_root_{k}",
                color,
                (a + s * 10, bx if s else -10, 14),
                (19, 23, 10) if s else (23, 19, 10),
                4,
                link=name,
                grams=6,
            )
            for j, sign in enumerate((-1, 1)):
                b(
                    f"{name}_lug_{k}_{j}",
                    sea,
                    (a - s * 6, bx + 21 * sign, 15) if s else (a + 21 * sign, 7, 15),
                    (22, 12, 17) if s else (12, 24, 17),
                    4,
                )
        joints.append(
            Joint(
                name,
                axis,
                radians(176),
                metres((hx, hy, 16)),
                metres(origin),
                damping=0.1,
                resistance=0.19,
            )
        )
        sites.append(Site(name + "_fold", name + "_grip", ("fold", "unfold"), (0, 0, 1)))
    return Asset("selvedge_folding_board", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "selvedge_folding_board",
    build,
    family="garment_care",
    environment="laundry",
    interactions=("fold", "unfold"),
    materials=("polymer", "steel", "rubber"),
    mechanisms=("hinge",),
    mapped=True,
    coated_parts=("core", "left_grip", "right_grip", "hem_grip"),
    notes="Selvedge folding board. Fold and return each wing in numbered order, then the hem. Studio permits only one leaf off the table at a time. Native hinges are independent. Center panel fixed. No garment or fabric simulation.",
)
