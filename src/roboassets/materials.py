"""Physical overrides with per-value sources. Rendering finishes are independent."""

import math
from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class Reading:
    value: float
    source: str = "estimated"
    reference: str = ""
    uncertainty: float | None = None

    def __post_init__(self):
        if self.source not in ("estimated", "manufacturer", "measured", "calibrated") or not (
            isinstance(self.reference, str)
            and (self.source == "estimated" or self.reference.strip())
        ):
            raise ValueError("Supply a source and reference for non-estimates")
        if not 0 <= self.value < math.inf or (
            self.uncertainty is not None and not 0 <= self.uncertainty < math.inf
        ):
            raise ValueError("Invalid value or uncertainty")


@dataclass(frozen=True)
class Material:
    name: str
    friction: Reading
    density: Reading | None = None

    def __post_init__(self):
        if (
            not self.name.isidentifier()
            or not isinstance(self.friction, Reading)
            or (
                self.density is not None
                and (not isinstance(self.density, Reading) or self.density.value <= 0)
            )
        ):
            raise ValueError("Invalid physical material")


def apply_material(asset, material, *, mass=None, part=None):
    """Select a single collider by name, or the sole collider of a free object."""
    if not isinstance(material, Material):
        raise ValueError("Expected a Material")
    selected = [
        p
        for p in asset.parts
        if p.collision and (p.name == part or (part is None and asset.movable))
    ]
    if len(selected) != 1:
        raise ValueError("Choose one collision part")
    old = selected[0]
    if mass is not None and (
        not isinstance(mass, Reading) or old.link == "fixed" or mass.value <= 0
    ):
        raise ValueError("Expected a positive moving mass")
    mass = mass if mass is not None else old.mass_source
    new = replace(
        old,
        material=material,
        friction=material.friction.value,
        mass_source=mass,
        mass=old.mass if mass is None else mass.value,
    )
    return replace(asset, parts=tuple(new if p is old else p for p in asset.parts))


def fit_slip(angles, *, support_friction, reference):
    """Infer the body's friction from repeated onset angles in radians.

    RoboPhysics combines the two coefficients by geometric mean. Assumes
    sliding before tipping, no rolling, and a known support coefficient.
    """
    angles = np.asarray(angles, dtype=float)
    if (
        angles.ndim != 1
        or len(angles) < 2
        or not np.all((angles >= 0) & (angles < np.pi / 2))
        or not 0 < support_friction < math.inf
    ):
        raise ValueError("Expected repeated slip angles and positive support friction")
    values = np.tan(angles) ** 2 / support_friction
    return Reading(
        float(values.mean()),
        "calibrated",
        reference,
        float(values.std(ddof=1) / np.sqrt(len(values))),
    )
