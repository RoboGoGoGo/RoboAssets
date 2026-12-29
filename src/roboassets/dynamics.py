"""Immutable mechanical parameters. Solver instances are created per placement."""

from dataclasses import dataclass, replace
from math import isfinite


@dataclass(frozen=True)
class Spring:
    """Linear or torsional spring, in the joint's metres or radians."""

    stiffness: float
    rest: float = 0.0
    damping: float = 0.0

    def __post_init__(self):
        if not (
            all(type(x) in (int, float) for x in (self.stiffness, self.rest, self.damping))
            and 0 < self.stiffness < float("inf")
            and isfinite(self.rest)
            and 0 <= self.damping < float("inf")
        ):
            raise ValueError("Invalid spring")


@dataclass(frozen=True)
class Drive:
    """Electrical ratings and type-specific coefficients of a powered asset."""

    kind: str
    voltage: float
    watts: float
    parameters: tuple = ()
    guard: bool = False
    fan: tuple = ()

    def __post_init__(self):
        count = {
            "heat": 2,
            "motor": 1,
            "pump": 1,
            "screw": 2,
            "linear": 1,
            "burner": 3,
            "light": 0,
            "meter": 0,
            "sound": 0,
            "pulse": 0,
        }
        for field in ("parameters", "fan"):
            if not isinstance(getattr(self, field), (tuple, list)):
                raise ValueError("Expected drive coefficients")
            object.__setattr__(self, field, tuple(getattr(self, field)))
        if (
            not isinstance(self.kind, str)
            or len(self.parameters) != count.get(self.kind)
            or type(self.guard) is not bool
            or (self.fan and (self.kind != "motor" or len(self.fan) != 3))
            or not all(
                type(x) in (int, float) and 0 < x < float("inf")
                for x in (self.voltage, self.watts, *self.parameters, *self.fan)
            )
            or (self.kind == "heat" and self.parameters[1] <= 293.15)
            or (self.kind == "burner" and self.parameters[1] > 1)
        ):
            raise ValueError("Invalid drive ratings")

    @classmethod
    def from_catalog(cls, name):
        from .powered import POWERED

        spec = POWERED[name]
        voltage, watts, *parameters = spec["power"]
        return cls(spec["kind"], voltage, watts, parameters, spec["guard"], spec.get("fan", ()))


def spring_label(asset, joint):
    """Keep the original RoboPhysics aliases for built-in return springs."""
    kind, name = asset.behavior, joint.name
    if kind in ("refrigerator", "oven", "microwave") and name == "door":
        return "closer"
    primary = {
        "signal": "control",
        "latched": "release",
        "spring_water": "valve",
        "spring_press": "stamp",
    }.get(kind)
    if asset.drive:
        primary = {"screw": "shaft", "linear": "carriage", "pulse": "control"}.get(asset.drive.kind)
    return "return_spring" if name == primary else "return_" + name


def _spring(asset, joint, drive):
    kind = asset.behavior
    name, travel = joint.name, joint.travel
    if kind == "spring_press" and name == "stamp":
        mass = sum(p.mass for p in asset.parts if p.link == name and p.collision)
        stiffness = 10 / travel
        return Spring(stiffness, -(mass * 9.81 + joint.resistance + 0.6) / stiffness, 4)
    if name == {"signal": "control", "latched": "release", "spring_water": "valve"}.get(kind):
        if joint.pivot is not None:
            return Spring(1.5 / travel, -travel * 0.14, 0.12)
        mass = sum(p.mass for p in asset.parts if p.link == name and p.collision)
        return Spring(12 / travel, -travel * (0.04 + mass * 9.81 / 12), 2)
    if kind in ("keyboard", "microwave") and name.startswith("press_"):
        return Spring(520, -0.00015, 1.6)
    if kind in ("refrigerator", "oven", "microwave") and name == "door":
        return Spring(0.65, damping=0.28)
    if drive:
        if drive.kind == "screw" and name == "shaft":
            return Spring(0.002, -4)
        if drive.kind == "linear" and name == "carriage":
            return Spring(15, damping=3)
        if drive.kind == "pulse" and name == "control":
            return Spring(650, -0.0004, 1)


def bind_dynamics(asset):
    """Resolve legacy L2 defaults once. Authored values always take precedence."""
    if not asset.behavior:
        return asset
    drive = asset.drive
    if asset.behavior == "powered" and drive is None:
        drive = Drive.from_catalog(asset.name)
    joints = []
    for joint in asset.joints:
        spring = joint.spring or _spring(asset, joint, drive)
        joints.append(joint if spring is joint.spring else replace(joint, spring=spring))
    if asset.drive is drive and asset.joints == tuple(joints):
        return asset
    return replace(asset, drive=drive, joints=tuple(joints))


def simulation_asset(name):
    """Choose a catalog asset's rigid, detailed or functional simulation model."""
    from .library import _INDEX, load

    model = load(name)
    entry = _INDEX.get(name)
    if (entry and entry.behavior) or name in (
        "refrigerator",
        "microwave",
        "dishwasher",
        "oven",
        "sink",
        "lamp",
    ):
        return bind_dynamics(load(name, fidelity="L2"))
    return load(name, fidelity="L1") if model.supports_detail else model
