"""Rally knockdown targets. Score by laying disks flat on the landing pads."""

from math import pi

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    oak = Finish((174, 113, 53), 0.45, 0, "oak_cross")
    ink = Finish((26, 53, 62), 0.37)
    cream = Finish((237, 222, 185), 0.35)
    tomato = Finish((187, 50, 29), 0.26, 0.13)
    jade = Finish((23, 123, 116), 0.31, 0.2)
    sun = Finish((225, 143, 24), 0.29, 0.17)
    b("board", oak, (0, 66, 15), (406, 235, 20), 7, solid=True)
    for k, x in enumerate((-162, 162)):
        b(f"sole_{k}", RUBBER, (x, 67, 3), (43, 204, 6), 2.9, solid=True)
    b("badge", ink, (0, -34, 26), (131, 24, 3), 1.43)
    marks = [Marking("maker", "badge", "R A L L Y", "top", (0.91, 0.8), style="badge")]
    for i, x in enumerate((-122, 122)):
        b(f"pinstripe_{i}", tomato, (x, -34, 25.3), (93, 5, 1), 0.47)
        b(f"line_{i}", ink, (x, -41, 25.2), (93, 2, 0.7), 0.34)
    b("rod", NICKEL, (0, 0, 38), (400, 9, 9), 2, axis="x")
    for i, x in enumerate(range(-190, 191, 76)):
        b(f"pillow_{i}", ink, (x, 0, 35), (13, 28, 21), 5, solid=True)
        b(f"crown_{i}", ink, (x, 0, 42), (13, 25, 16), 5)
        b(f"bolt_{i}", BRASS, (x, 0, 50), (4, 2), 0.93)
    joints = []
    sites = []
    for i, (x, h, r, col, score) in enumerate(
        [
            (-152, 72, 33, jade, 2),
            (-76, 101, 30, tomato, 3),
            (0, 139, 26, sun, 5),
            (76, 101, 30, tomato, 3),
            (152, 72, 33, jade, 2),
        ]
    ):
        name = "target_" + str(i + 1)
        z = h + 38
        b(name + "_pad", RUBBER, (x, h, 28.5), (r + 1, 7), 3.4, solid=True)
        b(name + "_foot", BRASS, (x, 0, 38), (57, 19, 19), 2, axis="x", link=name)
        d.round_contact(name, BRASS, (x, 0, 38), 9.5, 57, 0, 42)
        b(name + "_arm", ink, (x, 0, 38 + h / 2), (17, 9, h), 4, link=name, grams=h * 0.4)
        b(name + "_inlay", BRASS, (x, -4.5, 38 + (h - r) / 2), (5, 2, h - r - 9), 0.9, link=name)
        b(name + "_disk", col, (x, 0, z), (2 * r, 12, 2 * r), 3, axis="y", link=name, grams=2 * r)
        b(name + "_ring", cream, (x, -6, z), (2 * r - 9, 3, 2 * r - 9), 1.49, axis="y", link=name)
        b(
            name + "_center",
            col,
            (x, -8, z),
            (2 * r - 16, 3, 2 * r - 16),
            1.43,
            axis="y",
            link=name,
            grams=10,
        )
        marks.append(
            Marking(
                name + "_score", name + "_center", str(score), "front", (0.51, 0.66), style="key"
            )
        )
        for j, sign in enumerate((-1, 1)):
            b(
                f"{name}_cap_{j}",
                BLACK,
                (x + sign * 26, 0, 38),
                (3, 20, 20),
                1.3,
                axis="x",
                link=name,
            )
        joints.append(
            Joint(
                name,
                (-1, 0, 0),
                pi / 2,
                metres((x, -9.5, z)),
                metres((x, 0, 38)),
                damping=0.036,
                resistance=0.067,
            )
        )
        sites.append(Site(name + "_hit", name + "_center", ("push", "raise"), (0, -1, 0)))
    return Asset("rally_knockdown_game", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "rally_knockdown_game",
    build,
    family="table_games",
    environment="playroom",
    interactions=("push", "raise", "score"),
    materials=("wood", "steel", "rubber"),
    mechanisms=("hinge",),
    mapped=True,
    fine_turning=True,
    coated_parts=("board", "badge"),
    notes="Rally tabletop knockdown game. Push the numbered targets down to score 2, 3 or 5. Stand them back up to remove points. Studio counts the lower stops. Each target moves independently on a shared axis. No projectiles or automatic impact detection.",
)
