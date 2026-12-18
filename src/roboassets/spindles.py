"""Spools and wheels. The same axle fits a product line across outside diameters."""

from math import cos, sin, tau
from typing import NamedTuple

from .finishes import BRASS, INK, IVORY, OAK, STEEL
from .model import Finish, Part, Radial


class Reel(NamedTuple):
    bore_mm: int
    flange: float  # each flange as a fraction of the reel height
    barrel: float  # fraction of the outside radius
    fill: float
    material: Finish


# Thread bobbins, deep end plates for wire and shallow reels for ribbon and cable.
_BOBBIN = Reel(6, 0.085, 0.44, 0.91, OAK)
_CORD = Reel(12, 0.062, 0.48, 0.945, IVORY)
_WIRE = Reel(16, 0.09, 0.57, 0.83, INK)
_REELS = {
    "cotton_thread": _BOBBIN,
    "sewing_thread": _BOBBIN,
    "embroidery_thread": Reel(8, 0.048, 0.48, 0.94, IVORY),
    "silk_thread": Reel(6, 0.085, 0.41, 0.89, OAK),
    "twine_reel": _CORD,
    "garden_twine": _CORD,
    "ribbon_reel": Reel(25, 0.066, 0.5, 0.968, IVORY),
    "copper_wire": _WIRE,
    "solder_wire": _WIRE,
    "cable_reel": Reel(32, 0.074, 0.54, 0.9, OAK),
    "filament_reel": Reel(52, 0.06, 0.5, 0.969, INK),
    "cord_reel": Reel(25, 0.07, 0.42, 0.88, INK),
    "yarn_spool": Reel(16, 0.04, 0.47, 0.97, OAK),
    "elastic_reel": Reel(18, 0.08, 0.51, 0.86, STEEL),
    "braided_cord": _CORD,
    "nylon_line": Reel(10, 0.09, 0.54, 0.82, INK),
    "silicone_tube": _CORD,
    "elastic_cord": _CORD,
    "paracord": _CORD,
}


class Wheel(NamedTuple):
    bore_mm: int
    rim: float  # metal wheel to outer tyre radius
    shoulder: float  # distance in from the end face to the rolling surface
    bolts: int = 0


_WHEELS = {
    "cart_wheel": Wheel(12, 0.72, 0.17, 4),
    "skate_wheel": Wheel(8, 0.49, 0.32),
    "drive_wheel": Wheel(14, 0.75, 0.127, 6),
    "idler_wheel": Wheel(10, 0.65, 0.17),
    "guide_wheel": Wheel(8, 0.59, 0.155),
    "trolley_wheel": Wheel(12, 0.764, 0.189, 5),
    "luggage_wheel": Wheel(6, 0.54, 0.28),
    "roller_wheel": Wheel(10, 0.621, 0.09),
    "dolly_wheel": Wheel(12, 0.73, 0.125, 4),
    "conveyor_wheel": Wheel(12, 0.598, 0.095),
}


def _ring(turn, name, finish, inside, outside, start, end, rounding=0.12):
    """Closed annulus. Only the two outer edges are relieved."""
    dr = min((outside - inside) * 0.36, 0.31 * rounding)
    dz = (end - start) * rounding
    turn(
        name,
        finish,
        (inside, start),
        (outside - dr, start),
        (outside, start + dz),
        (outside, end - dz),
        (outside - dr, end),
        (inside, end),
        (inside, start),
    )


def _spool(spec, reel, bore, color, turn):
    cap = reel.flange
    core = reel.barrel
    # The core projects past both end plates, with a metal or moulded spindle bush.
    bush = bore + 0.32 * (core - bore)
    _ring(turn, "hub", BRASS if reel.material == OAK else STEEL, bore, bush, 0, 1, 0.006)
    _ring(turn, "core", reel.material, bush, core, cap * 0.21, 1 - cap * 0.21, 0.008)
    _ring(turn, "base", reel.material, core, 1, cap * 0.32, cap)
    _ring(turn, "flange", reel.material, core, 1, 1 - cap, 1 - cap * 0.32)
    for key, z in (("bottom", 0), ("top", 1 - cap * 0.36)):
        _ring(turn, key + "_lip", reel.material, 0.926, 0.989, z, z + cap * 0.36)
    # Wound turns seat against the core, with a small crown on soft spools.
    thread = spec.size[0] <= 40 or reel.bore_mm <= 8
    turns = spec.feature * (3 if thread else 1)
    pitch = (1 - 2 * cap) / turns
    for i in range(turns):
        z = cap + i * pitch
        taper = (2 * (i + 0.5) / turns - 1) ** 2
        soft = thread or reel == _CORD or reel.fill >= 0.97
        radius = reel.fill - (0.058 * taper if soft else 0)
        if thread:
            _ring(turn, f"coil_{i}", color, core, radius, z, z + pitch, 0.042)
        elif soft:
            # Rounded cross-section for cord and flexible tubing.
            fillet = min(0.12, 0.43 * pitch * spec.size[1] / spec.size[0] * 2)
            turn(
                f"coil_{i}",
                color,
                (core, z),
                (radius - fillet, z),
                (radius - fillet * 0.27, z + pitch * 0.12),
                (radius, z + pitch * 0.39),
                (radius, z + pitch * 0.61),
                (radius - fillet * 0.27, z + pitch * 0.88),
                (radius - fillet, z + pitch),
                (core, z + pitch),
                (core, z),
            )
        else:
            _ring(turn, f"coil_{i}", color, core, radius, z, z + pitch, 0.114)


def _wheel(spec, wheel, bore, color, turn, parts):
    r, h = spec.size[0] / 2000, spec.size[1] / 1000
    hub = min(wheel.rim * 0.75, max(0.28, bore + 0.142))
    seal = bore + (hub - bore) * 0.46
    _ring(turn, "bearing", STEEL, bore, seal, 0, 1, 0.019)
    _ring(turn, "seal", INK, seal, hub, 0.041, 0.959, 0.034)
    _ring(turn, "collar", STEEL, hub, hub + 0.048, 0.021, 0.979, 0.03)
    rim = wheel.rim
    _ring(turn, "web", STEEL if wheel.bolts else INK, hub + 0.048, rim - 0.038, 0.241, 0.759)
    _ring(turn, "rim", STEEL, rim - 0.038, rim, 0.112, 0.888, 0.043)
    for i in range(wheel.bolts):
        angle = tau * i / wheel.bolts
        radius = r * (rim + hub) * 0.5
        # The rivet joins the two faces of the stamped web.
        parts.append(
            Part(
                f"rivet_{i}",
                (radius * cos(angle), radius * sin(angle), h * 0.5),
                (r * 0.046, h * 0.671),
                INK,
                "body",
                collision=False,
                bevel=r * 0.008,
            )
        )
    s = wheel.shoulder
    # A crowned tyre for luggage and skates, square shoulders for load rollers.
    tread = 0.95 if s < 0.25 else 1
    side = rim + (tread - rim) * 0.55
    turn(
        "tyre",
        color,
        (rim, s * 0.31),
        (side, s * 0.49),
        (tread - 0.033, s * 0.78),
        (tread, s),
        (tread, 1 - s),
        (tread - 0.033, 1 - s * 0.78),
        (side, 1 - s * 0.49),
        (rim, 1 - s * 0.31),
        (rim, s * 0.31),
    )
    if s < 0.25:
        pitch = (1 - 2 * s) / spec.feature
        for i in range(spec.feature):
            z = s + i * pitch
            _ring(turn, f"tread_{i}", color, 0.947, 1, z, z + 0.78 * pitch, 0.183)


def spindle(spec, *, parts=None, color=None, turn=None):
    """Return the L1 axial section and optionally build the matching visual parts."""
    diameter, height = spec.size
    if spec.family == "spools":
        reel = _REELS[spec.product]
        bore = reel.bore_mm
        if turn:
            _spool(spec, reel, bore / diameter, color, turn)
        cap = reel.flange
        edges = ((0, 0.989), (cap, 1), (cap * 1.12, reel.fill))
    else:
        wheel = _WHEELS[spec.product]
        bore = wheel.bore_mm
        if turn:
            _wheel(spec, wheel, bore / diameter, color, turn, parts)
        edges = ((0, wheel.rim * 0.68), (0.072, wheel.rim), (wheel.shoulder, 1))
    profile = (*edges, *((1 - z, r) for z, r in reversed(edges)))
    rows = tuple((z * (height / 1000), r * (diameter / 2000), bore / 2000) for z, r in profile)
    return Radial(0, rows, 32)
