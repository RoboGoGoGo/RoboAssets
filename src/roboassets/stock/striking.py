"""Adjustable striking tool. All dimensions in mm, masses in grams."""

from dataclasses import replace

from .. import construction as c
from ..model import Finish, Site
from ..series import RECIPES
from .parts import grip, lathe, rounded, shaped

ASH = c.Stock("wood", Finish((215, 168, 109), 0.48, pattern="oak_cross"), 0.54)
WALNUT = c.Stock("wood", Finish((121, 70, 42), 0.46, pattern="oak_cross"), 0.54)
URETHANE = c.Stock("polymer", Finish((217, 74, 24), 0.58), 0.72)
HIDE = c.Stock("leather", Finish((179, 103, 47), 0.7), 0.64)
HIDE_EDGE = c.Stock("leather", Finish((156, 87, 42), 0.74), 0.64)
PREFIX = "study_"


def _turned(stock, diameter, length, x, y, height, name, *, axis="y", edge=0.065):
    """Ease the perimeter, preserving a flat contact patch at each end."""
    return lathe(
        stock,
        diameter,
        length,
        (
            (0, 0),
            (0, 0.91),
            (edge * 0.35, 0.97),
            (edge, 1),
            (1 - edge, 1),
            (1 - edge * 0.35, 0.97),
            (1, 0.91),
            (1, 0),
        ),
        x,
        y,
        (height - diameter) / 2,
        name,
        axis=axis,
    )


def _handle(length, height, stock=ASH, *, stem=None, square=False, end_scale=1):
    # Rounded oval butt with a straight grasp section. Place the maximum
    # width at the grasp, so the L1 contact box reaches the same lateral sites.
    wide = min(height * 0.84, 25 * (length / 225) ** 0.27)
    tall = min(height * 0.94, wide * 1.21)
    hand = min(0.61 * length, 120)
    corner = 0.19 if square else 0.44
    ribs = []
    if stock == c.rubber:
        # Recessed moulded bands leave a broad, uninterrupted contact patch.
        for middle in (0.13, 0.185, 0.24, 0.295, 0.35, 0.405, 0.755, 0.81, 0.865):
            ribs.extend(
                (
                    (middle - 0.016, 0.99, 0.96, corner),
                    (middle, 0.945, 0.91, corner),
                    (middle + 0.016, 0.99, 0.96, corner),
                )
            )
    yield from grip(
        shaped(
            stock,
            hand,
            wide,
            tall,
            (
                (0, 0.78, 0.76, corner),
                (0.035, 0.95, 0.96, corner),
                (0.08, 1, 1, corner),
                *ribs[:18],
                (0.46, 1, 0.97, corner),
                (0.7, 1, 0.96, corner),
                *ribs[18:],
                (0.96, 0.8, 0.77, corner),
                (1, 0.78, 0.76, corner),
            ),
            x=hand / 2,
            z=(height - tall) / 2,
            axis="x",
        )
    )
    neck = length - hand
    # Match the last section of the grip, including its corner radius.
    join_y, join_z = 0.78 / 0.94, 0.76 / 0.91
    yield shaped(
        stem or stock,
        neck,
        wide * 0.94,
        tall * 0.91,
        (
            (0, join_y, join_z, corner),
            (0.36, 0.68, 0.67, corner),
            (0.69, 0.72, 0.7, corner),
            (0.91, 0.93 * end_scale, 0.95 * end_scale, corner),
            (1, end_scale, end_scale, corner),
        ),
        x=length - neck / 2,
        z=(height - tall * 0.91) / 2,
        name="haft",
        axis="x",
    )


def _faces(front, back):
    yield Site("strike_front", front, ("strike",), (0, -1, 0))
    yield Site("strike_back", back, ("strike",), (0, 1, 0))


def rubber_mallet(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.39 * h, h)
    yield lathe(
        c.rubber,
        h,
        d,
        (
            (0, 0),
            (0, 0.91),
            (0.015, 0.97),
            (0.04, 1),
            (0.105, 1),
            (0.13, 0.935),
            (0.16, 0.92),
            (0.28, 0.96),
            (0.5, 0.975),
            (0.72, 0.96),
            (0.84, 0.92),
            (0.87, 0.935),
            (0.895, 1),
            (0.96, 1),
            (0.985, 0.97),
            (1, 0.91),
            (1, 0),
        ),
        x=x,
        name="drum",
        axis="y",
    )
    yield _turned(c.iron, h * 0.3, h * 0.06, w - h * 0.036, 0, h, "eye_plug", axis="x")
    yield from _faces("drum", "drum")


def carving_mallet(w, d, h):
    # The striking surface runs around the axis of the handle.
    diameter = round((d + h) / 2)
    length = 1.24 * diameter
    start = w - length
    yield from grip(
        lathe(
            WALNUT,
            0.4 * diameter,
            start,
            (
                (0, 0),
                (0, 0.74),
                (0.02, 0.93),
                (0.05, 1),
                (0.09, 1),
                (0.13, 0.91),
                (0.27, 0.96),
                (0.46, 1),
                (0.57, 1),
                (0.76, 0.83),
                (0.85, 0.78),
                (0.92, 0.84),
                (0.96, 0.98),
                (1, 0.98),
                (1, 0),
            ),
            start / 2,
            0,
            diameter * 0.3,
            axis="x",
        )
    )
    yield _turned(c.brass, diameter * 0.405, 6, start - 2, 0, diameter, "ferrule", axis="x")
    yield lathe(
        ASH,
        diameter,
        length,
        (
            (0, 0),
            (0, 0.42),
            (0.07, 0.68),
            (0.14, 0.85),
            (0.2, 0.91),
            (0.79, 1),
            (0.88, 1),
            (0.9, 0.98),
            (0.92, 0.98),
            (0.94, 1),
            (0.97, 0.97),
            (1, 0.87),
            (1, 0),
        ),
        start + length / 2,
        name="bell",
        axis="x",
    )
    for name, sign in (("front", -1), ("back", 1)):
        yield Site("strike_" + name, "bell", ("strike",), (0.65, sign, 0))


def dead_blow_mallet(w, d, h):
    x = w - h / 2
    end = x - 0.35 * h
    yield from _handle(end, h, c.rubber, stem=URETHANE)
    yield rounded(
        URETHANE,
        0.64 * h,
        0.64 * h,
        h * 0.78,
        x=x - 0.44 * h,
        z=h * 0.11,
        name="gusset",
        corner=0.24,
    )
    yield rounded(
        URETHANE, h * 0.92, d * 0.72, h * 0.9, x=x, z=0.05 * h, name="shot_housing", corner=0.34
    )
    for side, label in ((-1, "front"), (1, "back")):
        yield _turned(URETHANE, h, 0.16 * d, x, side * 0.42 * d, h, label)
        yield _turned(c.rubber, 0.934 * h, 0.032 * d, x, side * 0.345 * d, h, label + "_seal")
    yield from _faces("front", "back")


def soft_face_hammer(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.3 * h, h, c.rubber, stem=c.steel)
    yield _turned(c.iron, 0.91 * h, d * 0.58, x, 0, h, "barrel")
    for side, label, stock in ((-1, "nylon", c.white), (1, "rubber", c.rubber)):
        yield _turned(c.steel, h * 0.97, 0.075 * d, x, side * 0.315 * d, h, label + "_socket")
        yield _turned(stock, h, 0.16 * d, x, side * 0.42 * d, h, label)
    yield from _faces("nylon", "rubber")


def joiners_mallet(w, d, h):
    # Through-tenon and dark wedge on the crown. The two striking faces
    # flare towards the crown, following the swinging arc.
    length = h * 1.18
    x = w - length / 2 - 5
    yield from _handle(x - 0.42 * length, h, ASH, square=True)
    yield shaped(
        c.wood,
        length,
        d,
        h,
        (
            (0, 0.8, 0.91, 0.07),
            (0.045, 0.84, 1, 0.065),
            (0.87, 0.985, 1, 0.065),
            (0.96, 1, 0.96, 0.07),
            (1, 0.96, 0.9, 0.075),
        ),
        x=x,
        name="beech",
        axis="x",
    )
    yield rounded(ASH, 7, h * 0.4, h * 0.49, x=w - 4, z=h * 0.255, name="tenon")
    yield rounded(WALNUT, 3, 3, h * 0.42, x=w - 1.5, z=0.29 * h, name="wedge")
    for name, sign in (("front", -1), ("back", 1)):
        yield Site(
            "strike_" + name,
            "beech",
            ("strike",),
            (0.4, sign * (0.840 + (0.7 - 0.045) / (0.87 - 0.045) * 0.145), 0),
        )


def brass_hammer(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.34 * h, h, WALNUT)
    yield lathe(
        c.brass,
        h,
        d,
        (
            (0, 0),
            (0, 0.84),
            (0.032, 1),
            (0.16, 1),
            (0.2, 0.94),
            (0.26, 0.92),
            (0.31, 0.92),
            (0.35, 1),
            (0.65, 1),
            (0.69, 0.92),
            (0.74, 0.92),
            (0.8, 0.94),
            (0.84, 1),
            (0.968, 1),
            (1, 0.84),
            (1, 0),
        ),
        x=x,
        name="billet",
        axis="y",
    )
    yield _turned(ASH, h * 0.49, h * 0.08, w - h * 0.05, 0, h, "end_grain", axis="x")
    yield _turned(c.iron, h * 0.21, h * 0.05, w - h * 0.025, 0, h, "ring_wedge", axis="x")
    yield from _faces("billet", "billet")


def panel_hammer(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.25 * h, h, end_scale=0.71)
    yield rounded(c.iron, h * 0.71, 0.33 * d, h * 0.68, x=x, z=h * 0.16, name="eye", corner=0.29)
    for side, label in ((-1, "round"), (1, "square")):
        yield _turned(c.iron, h * 0.43, 0.31 * d, x, side * 0.305 * d, h, label + "_neck")
    yield _turned(c.steel, h, d * 0.07, x, -0.465 * d, h, "planishing")
    yield rounded(
        c.steel,
        h * 0.96,
        d * 0.075,
        h * 0.96,
        x=x,
        y=0.4625 * d,
        z=h * 0.02,
        name="dressing",
        corner=0.085,
    )
    yield from _faces("planishing", "dressing")


def hide_mallet(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.4 * h, h)
    yield _turned(HIDE, h, d * 0.957, x, 0, h, "rawhide", edge=0.025)
    # Rolled hide layers are visible on both ends. Leave the centre proud.
    for side, name in ((-1, "front"), (1, "back")):
        for i in range(6):
            length = d * (0.018 + 0.003 * i)
            yield _turned(
                HIDE if i % 2 else HIDE_EDGE,
                h * (0.94 - 0.16 * i),
                length,
                x,
                side * (0.467 * d + length / 2),
                h,
                name + str(i),
                edge=0.12,
            )
        yield replace(c.rod(c.brass, "z", 4, 6, x, side * 0.23 * d, h - 4), name=name + "_rivet")
    yield from _faces("front5", "back5")


def bench_mallet(w, d, h):
    x = w - h / 2
    yield from _handle(x - 0.31 * h, h, WALNUT)
    yield rounded(
        c.iron, 0.96 * h, 0.49 * d, 0.82 * h, x=x, z=h * 0.09, name="split_head", corner=0.22
    )
    yield replace(c.rod(c.brass, "z", 5, 8, x, 0.12 * d, 0.91 * h - 3), name="clamp_screw")
    yield _turned(HIDE, h, 0.27 * d, x, -0.365 * d, h, "leather")
    yield _turned(c.brass, h * 0.74, 0.27 * d, x, 0.365 * d, h, "brass")
    yield from _faces("leather", "brass")


def paving_mallet(w, d, h):
    length = h * 1.09
    x = w - length / 2
    yield from _handle(x - 0.41 * length, h, c.rubber, stem=c.yellow)
    yield rounded(
        c.iron, 0.54 * h, 0.46 * d, 0.61 * h, x=x - 0.56 * length, z=0.195 * h, name="overstrike"
    )
    yield rounded(c.rubber, length, d * 0.68, h, x=x, name="block", corner=0.19)
    for side, label, stock in ((-1, "black", c.rubber), (1, "white", c.white)):
        yield shaped(
            stock,
            length * 0.97,
            0.18 * d,
            h,
            ((0, 0.91, 0.91, 0.21), (0.09, 1, 1, 0.22), (0.91, 1, 1, 0.22), (1, 0.91, 0.91, 0.21)),
            x=x,
            y=side * 0.41 * d,
            name=label,
            axis="y",
        )
    yield from _faces("black", "white")


BUILDERS = {
    fn.__name__: fn
    for fn in (
        rubber_mallet,
        carving_mallet,
        dead_blow_mallet,
        soft_face_hammer,
        joiners_mallet,
        brass_hammer,
        panel_hammer,
        hide_mallet,
        bench_mallet,
        paving_mallet,
    )
}


def _design(spec):
    members = tuple(BUILDERS[spec.product](*spec.size))
    return c.Design(
        "mallets",
        "workshop",
        ("grasp", "strike"),
        spec.grams,
        tuple(b for b in members if isinstance(b, c.Block)),
        (),
        None,
        sites=tuple(s for s in members if isinstance(s, Site)),
    )


def study_design(name):
    """Resolve both stock and intermediate widths for inline GGG and GLB exports."""
    name = name.removeprefix(PREFIX)  # Support previously saved review models.
    if not name.endswith("mm"):
        return None
    key, _, number = name[:-2].rpartition("_")
    if key not in BUILDERS or len(number) > 3 or not number.isdecimal():
        return None
    line = RECIPES.lines[key]
    width = int(number)
    if line.widths[0] <= width <= line.widths[-1]:
        return _design(line.at(width))
    return None


GRIP_MATERIALS = {"ash": ASH, "walnut": WALNUT, "rubber": c.rubber, "leather": c.leather}


def striking_tool(*, head, width_mm=None, grip_material=None):
    """One adjustable tool. The grip cover does not change the estimated total mass."""
    if head not in BUILDERS:
        raise ValueError(f"Unknown striking head {head}")
    line = RECIPES.lines[head]
    spec = line.at(line.middle if width_mm is None else width_mm)
    design = _design(spec)
    if grip_material is not None:
        if grip_material not in GRIP_MATERIALS:
            raise ValueError(f"Choose a grip from {tuple(GRIP_MATERIALS)}")
        stock = GRIP_MATERIALS[grip_material]
        design = replace(
            design,
            members=tuple(
                replace(b, stock=stock) if b.name == "grip" else b for b in design.members
            ),
        )
    identifier = f"{line.name}_{spec.size[0]}mm"
    return replace(design.build(identifier), compound=True)


def candidate(name, *, width_mm=None):
    """Build a striking tool at any integer length in its product line.

    Accept a design key such as mallets/rubber_mallet or a saved size ID.
    A saved size is preserved unless width_mm overrides it.
    """
    if name in RECIPES.aliases:
        line, default = RECIPES.aliases[name]
    else:
        key = name.removeprefix("mallets/")
        if key not in BUILDERS:
            raise ValueError(f"Unknown striking tool {name}")
        line = RECIPES.lines[key]
        default = line.middle
    if line.family != "mallets":
        raise ValueError(f"Unknown striking tool {name}")
    return striking_tool(head=line.name, width_mm=default if width_mm is None else width_mm)
