from .bench import Bench, DrawingReview, brass, ink, steel, walnut

review = DrawingReview(
    "Minnow hinged grill basket",
    "Raise the upper wire grid, then close it against the lower rack with the long insulated grip. The bottom rack is fixed for testing. No latch, food or heat transfer.",
    "steamer_basket",
    "A long handled clamshell has two open grids coupled by a rear hinge. The steamer is an upright vessel.",
    ("steel", "wood", "brass"),
)


def build():
    d = Bench()
    b = d.part
    for i, s in enumerate((-1, 1)):
        b(f"stand_{i}", ink, (112 * s, 0, 4), (8, 172, 8), 2, solid=True)
        b(f"heel_{i}", ink, (s * 122, 82, 7), (25, 13, 7), 2, solid=True)
        b(f"ear_{i}", ink, (131 * s, 82, 21), (8, 15, 32), 3, solid=True)
        b(f"rivet_{i}", brass, (136 * s, 82, 33), (4, 12, 12), 1, "x")
    b("pin", steel, (0, 82, 33), (272, 5, 5), 1.5, "x")
    for level, z in enumerate((12, 33)):
        upper = bool(level)

        def rod(name, pt, size, axis, mass, level=level, upper=upper):
            b(
                f"{name}_{level}",
                steel,
                pt,
                size,
                1,
                axis,
                "open" if upper else "fixed",
                mass if upper else 0,
                solid=not upper,
            )

        for i, s in enumerate((-1, 1)):
            rod(f"side_{i}", (s * 122, 0, z), (7, 167, 7), "y", 19)
            rod(f"rim_{i}", (0, s * 82, z), (250, 8, 8), "x", 22)
            rod(f"shaft_{i}", (s * 9, -129, z), (6, 101, 6), "y", 8)
        for i in range(15):
            rod(f"bar_{i}", (16 * (i - 7), 0, z), (3, 164, 3), "y", 4)
        link = "open" if upper else "fixed"
        b(
            f"grip_{level}",
            walnut,
            (0, -223, z),
            (35, 116, 16),
            6,
            link=link,
            mass=38 if upper else 0,
            solid=not upper,
        )
        for k in range(2):
            b(f"stud_{level}_{k}", brass, (0, -185 - k * 70, z + 8), (7, 7, 2), 0.9, "z", link)
    d.motion("open", "grip_1", (-1, 0, 0), 78, ("open", "close"), pivot=(0, 82, 33), friction=0.37)
    return d.model("minnow_hinged_grill_basket")
