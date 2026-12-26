"""Milpa cast tortilla press. Lever and lid pivot at opposite edges."""

from math import radians

from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    cast = Finish((37, 62, 56), 0.48, 0.52)
    face = Finish((132, 142, 140), 0.38, 0.83, "brushed")
    oak = Finish((170, 93, 47), 0.35, 0, "oak")
    brick = Finish((180, 67, 34), 0.32)
    for i, x in enumerate((-64, 64)):
        for j, y in enumerate((-63, 63)):
            b(f"pad_{i}_{j}", RUBBER, (x, y, 4), (15, 8), 2, solid=True)
    b("pan", cast, (0, 0, 17), (114, 19), 6, solid=True)
    b("anvil", face, (0, 0, 26), (104, 7), 2.8, solid=True)
    b("plate", cast, (0, 0, 40), (111, 14), 5, link="lid")
    b("die", face, (0, 0, 34), (104, 5), 2, link="lid")
    d.round_contact("lid", cast, (0, 0, 39.25), 111, 15.5, 2, 1190)
    path = [(108, 44), (108, 49), (107, 50), (102, 50), (101, 49), (101, 44), (108, 44)]
    d.parts.append(Part.revolved("rim", [metres(pair) for pair in path], cast, "lid"))
    b("backbone", cast, (0, 0, 48), (28, 212, 7), 3, link="lid", grams=46)
    for i, x in enumerate((-1, 1)):
        b(f"fin_{i}", cast, (48 * x, 0, 48), (80, 13, 6), 2.9, link="lid", grams=22)
        b(f"badge_{i}", brick, (63 * x, 0, 51), (42, 12, 2), 0.98, link="lid")
        b(f"rear_{i}", cast, (32 * x, 114, 23), (16, 52, 22), 6, solid=True)
        b(f"rear_boss_{i}", cast, (32 * x, 128, 40), (16, 28, 28), 4, axis="x", solid=True)
        b(f"stud_{i}", NICKEL, (41 * x, 128, 40), (7, 17, 17), 2, axis="x")
        b(f"leg_{i}", cast, (30 * x, -128, 23), (16, 75, 26), 6, solid=True)
        b(f"yoke_{i}", cast, (30 * x, -143, 48), (17, 34, 59), 8, solid=True)
        b(f"cap_{i}", NICKEL, (40 * x, -143, 67), (8, 21, 21), 3, axis="x")
    b("tail", cast, (0, 110, 40), (39, 36, 15), 5, link="lid", grams=38)
    b("knuckle", cast, (0, 128, 40), (43, 26, 26), 5, axis="x", link="lid", grams=85)
    b("ear", cast, (104, 0, 41), (42, 27, 9), 4, link="lid", grams=36)
    b("lift", oak, (126, 0, 42), (24, 47, 20), 9, link="lid", grams=26)
    b("stop", NICKEL, (0, -90, 51), (41, 24, 8), 3, link="lid", grams=33)
    b("fulcrum", cast, (0, -143, 67), (39, 33, 33), 6, axis="x", link="lever", grams=122)
    b("bar", cast, (0, 8, 69), (22, 307, 19), 7, link="lever", grams=319)
    b("heel", NICKEL, (0, -90, 67), (32, 24, 24), 5, axis="x", link="lever", grams=51)
    b("ferrule", NICKEL, (0, 157, 69), (27, 25, 27), 3, axis="y", link="lever", grams=31)
    b("handle", oak, (0, 218, 69), (36, 123, 36), 10, axis="y", link="lever", grams=89)
    for i, y in enumerate((176, 258, 264)):
        b(f"grip_{i}", BLACK, (0, y, 69), (37, 3, 37), 1.4, axis="y", link="lever")
    joints = [
        Joint(
            "lever",
            (1, 0, 0),
            radians(111),
            (0, 0.218, 0.069),
            (0, -0.143, 0.067),
            damping=0.23,
            resistance=1.36,
        ),
        Joint(
            "lid",
            (-1, 0, 0),
            radians(106),
            (0.126, 0, 0.042),
            (0, 0.128, 0.040),
            damping=0.21,
            resistance=2.1,
        ),
    ]
    return Asset(
        "milpa_tortilla_press",
        d.parts,
        joints,
        sites=(
            Site("squeeze", "handle", ("pull", "press")),
            Site("load", "lift", ("open", "close")),
        ),
        markings=(
            Marking("brand", "badge_1", "MILPA", "top", style="key"),
            Marking("diameter", "badge_0", "208 mm", "top", style="key"),
        ),
    )


design = Original(
    "milpa_tortilla_press",
    build,
    family="cooking_tools",
    environment="kitchen",
    interactions=("press", "open", "close", "pull"),
    materials=("wood", "steel", "rubber"),
    mechanisms=("hinge",),
    mapped=True,
    coated_parts=("pan", "plate", "bar"),
    notes="Milpa tortilla press. Raise the long lever, open the plate by its side tab and load the round bed. Close the lid before lowering the lever. Studio guards the order. Native hinges move independently. The closed dies leave 2 mm. No dough deformation or force transfer.",
)
