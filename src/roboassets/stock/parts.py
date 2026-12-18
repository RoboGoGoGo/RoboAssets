"""Assembly helpers. All dimensions and bottom elevations are in millimetres."""

from dataclasses import replace
from math import pi

from ..construction import Stock
from ..model import Finish, Marking, Site
from ..robots.bodywork import Panel, casing, turned

paper = Stock("paper", Finish((246, 241, 221), 0.7), 0.53)
screen = Stock("glass", Finish((25, 44, 53), 0.13, 0.25), 0.31)
light = Stock("polymer", Finish((112, 211, 204), 0.25), 0.46)
amber = Stock("polymer", Finish((249, 165, 48), 0.28), 0.46)
slate = Stock("polymer", Finish((63, 78, 93), 0.51), 0.5)


def _contact(block, axis, sign, widest):
    """Intersect a transverse grip with the actual profile at the chosen section."""
    offset = [sign if a == axis else 0 for a in "xyz"]
    if not isinstance(block, Panel):
        return tuple(offset)
    long_axis = next((k for k, angles in _AXES.items() if angles == block.angles), None)
    if not long_axis or long_axis == axis:
        return tuple(offset)
    if block.contour:
        crossings = [
            r - z * (s - r) / (h - z)
            for (r, z), (s, h) in zip(block.contour, block.contour[1:], strict=False)
            if min(z, h) <= 0 <= max(z, h) and h != z
        ]
        if crossings:
            offset["xyz".index(axis)] *= 2 * max(crossings) / block.dimensions[0]
    elif block.sections:
        cross = {"x": "yz", "y": "xz", "z": "xy"}[long_axis]
        if widest:
            span_index = 1 + cross.index(axis)
            level, w, d, _, x, y = max(block.sections, key=lambda s: s[span_index])
            offset["xyz".index(long_axis)] = 2 * level / block.dimensions[2]
        else:
            a, b = next(
                (a, b)
                for a, b in zip(block.sections, block.sections[1:], strict=False)
                if a[0] <= 0 <= b[0]
            )
            t = -a[0] / (b[0] - a[0])
            _, w, d, _, x, y = (p + (q - p) * t for p, q in zip(a, b, strict=True))
        for letter, center, span, total in zip(
            cross, (x, -y if long_axis == "y" else y), (w, d), block.dimensions[:2], strict=True
        ):
            i = "xyz".index(letter)
            offset[i] = (2 * center + span * offset[i]) / total
    return tuple(min(1, max(-1, v)) for v in offset)


def grip(block, axis="y", *, opposite=None, widest=False, name="grip"):
    """Mark outside faces on a single handle or on opposite sides of a frame."""
    yield replace(block, name=name)
    other = replace(opposite, name="opposite") if opposite is not None else None
    if other:
        yield other
    yield Site("grasp_left", name, ("grasp",), _contact(block, axis, -1, widest))
    yield Site(
        "grasp_right",
        other.name if other else name,
        ("grasp",),
        _contact(other or block, axis, 1, widest),
    )


def banded_grip(body, bands, axis="y"):
    """Use an exposed band, so fingers meet the raised ribs before the core."""
    yield body
    for i, part in enumerate(bands):
        if i == len(bands) // 2:
            yield from grip(part, axis)
        else:
            yield part


def target(block, action, offset=(0, 0, 1)):
    yield replace(block, name="target")
    yield Site(action, "target", (action,), offset)


# Local Z follows the long axis. On a Y sweep local Y points down.
_AXES = {"x": (pi / 2, 0, pi / 2), "y": (-pi / 2, 0, 0), "z": (0, 0, 0)}


def shaped(stock, w, d, h, stations, x=0, y=0, z=0, name="", *, axis="z"):
    """Loft a block through rounded rectangles along the chosen axis.

    Stations give fractional position, two span fractions, corner radius as
    a fraction of the smaller span, and optionally two transverse offsets.
    Y sections use width and height, X sections use depth and height.
    """
    a, b, length = {"z": (w, d, h), "y": (w, h, d), "x": (d, h, w)}[axis]
    sections = []
    for t, fa, fb, rounding, *offset in stations:
        da, db = offset or (0, 0)
        if not (
            0 < rounding < 0.5
            and 0 < fa <= 1
            and 0 < fb <= 1
            and fa + 2 * abs(da) <= 1 + 1e-9
            and fb + 2 * abs(db) <= 1 + 1e-9
        ):
            raise ValueError("Section outside the contact envelope")
        sections.append(
            (
                (t - 0.5) * length,
                fa * a,
                fb * b,
                rounding * min(fa * a, fb * b),
                da * a,
                db * b * (-1 if axis == "y" else 1),
            )
        )
    return Panel(
        stock,
        w,
        d,
        h,
        x,
        y,
        z,
        name,
        dimensions=(a, b, length),
        angles=_AXES[axis],
        kind="loft",
        sections=tuple(sections),
    )


def rounded(stock, w, d, h, x=0, y=0, z=0, name="", *, corner=0.115, lip=0.04):
    """Injection-molded shell with independently rounded perimeter and edge."""
    a = 1 - min(0.14, 2 * h * lip / w)
    b = 1 - min(0.14, 2 * h * lip / d)
    return shaped(
        stock,
        w,
        d,
        h,
        ((0, a, b, corner), (lip, 1, 1, corner), (1 - lip, 1, 1, corner), (1, a, b, corner)),
        x,
        y,
        z,
        name,
    )


def oval(stock, w, d, h, x=0, y=0, z=0, name=""):
    return casing(stock, "ellipsoid", (w, d, h), (x, y, z + h / 2), (0, 0, 0), 0, name)


def lathe(stock, diameter, length, stations, x=0, y=0, z=0, name="", *, axis="z"):
    """Surface of revolution. Stations are fractional axial position and radius."""
    profile = [(diameter * r / 2, length * t) for t, r in stations]
    part = turned(stock, x, y, z, profile, name)
    if axis == "z":
        return part
    return replace(
        part,
        width=length if axis == "x" else diameter,
        depth=length if axis == "y" else diameter,
        height=diameter,
        angles=_AXES[axis],
    )


def label(name, text, *, face="top", style="key", size=(0.81, 0.67), offset=(0, 0)):
    return Marking(name + "_print", name, text, face, size, offset, style, "en")


def tube(stock, start, end, diameter, name=""):
    """Straight round tubing with dimensioned centerline endpoints."""
    from math import atan2, hypot

    x, y, z = (b - a for a, b in zip(start, end, strict=True))
    length = hypot(x, y, z)
    angles = (0, atan2(hypot(x, y), z), atan2(y, x))
    center = tuple((a + b) / 2 for a, b in zip(start, end, strict=True))
    return casing(
        stock,
        "cylinder",
        (diameter, diameter, length),
        center,
        angles,
        min(diameter, length) * 0.08,
        name,
    )
