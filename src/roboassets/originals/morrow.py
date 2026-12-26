"""Morrow. Wall calendar with three manually aligned brass window slides."""

from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    timber = Finish((108, 65, 39), 0.37, 0, "oak_cross")
    green = Finish((30, 76, 66), 0.36, 0.24)
    linen = Finish((247, 246, 237), 0.59)
    red = Finish((176, 48, 32), 0.28)
    b("panel", timber, (0, 8, 139), (708, 26, 278), 11, solid=True)
    b("recess", green, (0, -6, 138), (674, 7, 239), 3, solid=True)
    for i, x in enumerate((-325, 325)):
        for j, z in enumerate((11, 267)):
            b(f"screw_{i}_{j}", BRASS, (x, -6, z), (11, 3, 11), 1.35, axis="y")
            b(f"slot_{i}_{j}", BLACK, (x, -7.6, z), (6, 0.6, 1.5), 0.29)
    b("stamp", green, (0, -5, 267), (83, 3, 15), 1.45)
    labels = [Marking("brand", "stamp", "M O R R O W", style="key")]
    sites = []
    joints = []
    for key, z, pitch, words in (
        ("month", 213, 53, "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()),
        ("date", 138, 21, [str(i) for i in range(1, 32)]),
        ("weekday", 63, 90, "MON TUE WED THU FRI SAT SUN".split()),
    ):
        span = (len(words) - 1) * pitch
        left = -span / 2
        b(key + "_strip", linen, (0, -10, z), (656, 4, 36), 1.8, solid=True)
        for k, word in enumerate(words):
            x = left + k * pitch
            part = f"{key}_tile_{k}"
            b(part, linen, (x, -12, z), (pitch - 2, 2, 32), 0.9)
            labels.append(
                Marking(part + "_ink", part, word, size=(min(0.94, 58 / (pitch - 2)), 0.9))
            )
        for i, sign in enumerate((-1, 1)):
            b(f"{key}_track_{i}", BLACK, (0, -12, z + sign * 22), (656, 6, 5), 2.4, solid=True)
            b(f"{key}_inlay_{i}", BRASS, (0, -15, z + sign * 22), (657, 1.6, 2), 0.74)
        # Four separate pieces leave the currently selected label unobstructed.
        w = pitch + 2
        for i, sign in enumerate((-1, 1)):
            b(
                f"{key}_edge_{i}",
                red,
                (left + sign * (w - 3) / 2, -18, z),
                (3, 4, 39),
                1.4,
                link=key,
                grams=4,
            )
            b(f"{key}_bar_{i}", red, (left, -18, z + 18 * sign), (w, 4, 5), 1.9, link=key, grams=6)
            b(
                f"{key}_runner_{i}",
                BRASS,
                (left, -18, z + 22 * sign),
                (w, 4, 5),
                1.9,
                link=key,
                grams=8,
            )
        b(key + "_tab", red, (left, -22, z - 26), (min(36, w), 12, 9), 4, link=key, grams=12)
        b(key + "_bead", BRASS, (left, -28, z - 26), (13, 3, 5), 1.42, link=key)
        joints.append(
            Joint(
                key,
                (1, 0, 0),
                span / 1000,
                metres((left, -28, z - 26)),
                damping=0.55,
                resistance=0.35,
            )
        )
        sites.append(Site(key + "_select", key + "_tab", ("slide",), (0, -1, 0)))
    return Asset("morrow_wall_calendar", d.parts, joints, sites=sites, markings=labels)


design = Original(
    "morrow_wall_calendar",
    build,
    family="desk_supplies",
    environment="office",
    interactions=("slide", "select"),
    materials=("wood", "brass", "paper"),
    mechanisms=("slide",),
    mapped=True,
    coated_parts=("recess",),
    notes="Morrow wall calendar. Align each of the three open frames by its tab. Studio indexes the printed month, date and weekday. Native guides slide continuously. Fixed backboard. No clock or automatic date validation.",
)
