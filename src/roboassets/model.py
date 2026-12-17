"""Immutable metric geometry and deterministic, versioned JSON interchange."""

import json
import math
from dataclasses import asdict, dataclass

import numpy as np


def _vec(value, n=3):
    array = np.asarray(value, dtype=float)
    if array.shape != (n,) or not np.isfinite(array).all():
        raise ValueError(f"Expected {n} finite numbers")
    return tuple(array.tolist())


def _name(value):
    if not isinstance(value, str) or not value.isidentifier():
        raise ValueError("Names must be identifiers")


def frame(center=(0, 0, 0), yaw=0):
    c, s = math.cos(yaw), math.sin(yaw)
    m = np.eye(4)
    m[:3, :3] = ((c, -s, 0), (s, c, 0), (0, 0, 1))
    m[:3, 3] = _vec(center)
    return m


@dataclass(frozen=True)
class Finish:
    rgb: tuple
    roughness: float = 0.52
    metal: float = 0
    pattern: str = "plain"

    def __post_init__(self):
        object.__setattr__(self, "rgb", _vec(self.rgb))
        if not (
            min(self.rgb) >= 0
            and max(self.rgb) <= 255
            and 0.05 <= self.roughness <= 1
            and 0 <= self.metal <= 1
            and self.pattern in ("plain", "oak", "oak_cross", "stone", "brushed")
        ):
            raise ValueError("Invalid material")


@dataclass(frozen=True)
class Part:
    """Full box dimensions, (radius, height) for a cylinder or (radius,) for a sphere."""

    name: str
    center: tuple
    size: tuple
    finish: Finish
    link: str = "fixed"
    mass: float = 0.0
    friction: float = 0.55
    bevel: float = 0.0
    collision: bool = True
    visible: bool = True
    profile: tuple = ()

    @classmethod
    def revolved(cls, name, profile, finish, link="fixed", *, xy=(0, 0)):
        """Visual surface around Z from (radius, height) points in metres, outside first."""
        points = tuple(_vec(row, 2) for row in profile)
        if len(points) < 3:
            raise ValueError("A profile needs at least three points")
        radii, z = zip(*points, strict=True)
        mid = (min(z) + max(z)) / 2
        return cls(
            name,
            (*_vec(xy, 2), mid),
            (max(radii), max(z) - min(z)),
            finish,
            link,
            collision=False,
            profile=tuple((r, h - mid) for r, h in points),
        )

    def __post_init__(self):
        _name(self.name)
        _name(self.link)
        n = len(self.size)
        object.__setattr__(self, "center", _vec(self.center))
        object.__setattr__(self, "size", _vec(self.size, n))
        if n not in (1, 2, 3) or min(self.size) <= 0 or not isinstance(self.finish, Finish):
            raise ValueError("Expected positive dimensions and a finish")
        if (
            type(self.visible) is not bool
            or type(self.collision) is not bool
            or not (self.visible or self.collision)
        ):
            raise ValueError("Part needs a visual or physical role")
        if (
            not 0 <= self.friction < math.inf
            or not 0 <= self.mass < math.inf
            or not 0 <= self.bevel < min(self.size) / 2
        ):
            raise ValueError("Invalid mass, friction or bevel")
        profile = tuple(_vec(row, 2) for row in self.profile)
        object.__setattr__(self, "profile", profile)
        if profile:
            if self.collision or n != 2 or self.bevel or not 3 <= len(profile) <= 256:
                raise ValueError("Profiles require a visual-only cylinder envelope")
            radius, height = self.size
            pairs = tuple(zip(profile, profile[1:], strict=False))
            area = sum(r * h - s * z for (r, z), (s, h) in pairs)
            if (
                area <= 0
                or profile[0][0] != 0
                or profile[-1][0] != 0
                or any(r <= 0 for r, _ in profile[1:-1])
                or any(r > radius or abs(z) > height / 2 + 1e-10 for r, z in profile)
                or any(a == b for a, b in pairs)
            ):
                raise ValueError("Invalid revolved profile or envelope")
        if (self.mass > 0) != (self.link != "fixed" and self.collision):
            raise ValueError("Only moving collision parts require positive mass")

    @property
    def half(self):
        if len(self.size) == 3:
            return np.array(self.size) / 2
        r = self.size[0]
        return np.array([r, r, r if len(self.size) == 1 else self.size[1] / 2])


@dataclass(frozen=True)
class Joint:
    name: str
    axis: tuple
    travel: float
    handle: tuple
    pivot: tuple | None = None
    damping: float = 2.0
    resistance: float = 0.05

    def __post_init__(self):
        _name(self.name)
        if self.name in ("fixed", "body") or not (
            0 < self.travel < math.inf
            and 0 <= self.damping < math.inf
            and 0 <= self.resistance < math.inf
        ):
            raise ValueError("Invalid joint")
        axis = np.array(_vec(self.axis))
        length = np.linalg.norm(axis)
        if not 0 < length < math.inf:
            raise ValueError("Invalid axis")
        object.__setattr__(self, "axis", tuple((axis / length).tolist()))
        object.__setattr__(self, "handle", _vec(self.handle))
        if self.pivot is not None:
            object.__setattr__(self, "pivot", _vec(self.pivot))

    def transform(self, q):
        if not -1e-9 <= q <= self.travel + 1e-9:
            raise ValueError("Joint outside range")
        if self.pivot is None:
            return frame(np.array(self.axis) * q)
        x, y, z = self.axis
        k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        m = np.eye(4)
        m[:3, :3] += np.sin(q) * k + (1 - np.cos(q)) * (k @ k)
        m[:3, 3] = self.pivot - m[:3, :3] @ self.pivot
        return m


@dataclass(frozen=True)
class Asset:
    name: str
    parts: tuple
    joints: tuple = ()

    def __post_init__(self):
        _name(self.name)
        object.__setattr__(self, "parts", tuple(self.parts))
        object.__setattr__(self, "joints", tuple(self.joints))
        links = {j.name for j in self.joints}
        if (
            len(links) != len(self.joints)
            or not self.parts
            or len({p.name for p in self.parts}) != len(self.parts)
        ):
            raise ValueError("Missing parts or duplicate names")
        used = {p.link for p in self.parts}
        if "body" in used:
            if used != {"body"} or links or sum(p.collision for p in self.parts) != 1:
                raise ValueError("A free asset needs one collision proxy and no fixtures")
        elif used - {"fixed"} != links:
            raise ValueError("Joint and link names do not match")
        for link in used:
            group = [p for p in self.parts if p.link == link]
            if not any(p.visible for p in group) or not any(p.collision for p in group):
                raise ValueError("Each link needs geometry and collision")
        for j in self.joints:
            if not any(
                p.link == j.name
                and p.collision
                and np.all(np.abs(np.subtract(j.handle, p.center)) <= p.half + 1e-9)
                for p in self.parts
            ):
                raise ValueError("Interaction point misses the moving collider")

    @property
    def bounds(self):
        lo = np.min([p.center - p.half for p in self.parts], axis=0)
        hi = np.max([p.center + p.half for p in self.parts], axis=0)
        return np.stack([lo, hi])

    @property
    def movable(self):
        return self.parts[0].link == "body"

    def dumps(self):
        spec = asdict(self)
        version = "roboassets/1"
        for row in spec["parts"]:
            if row["profile"]:
                version = "roboassets/2"
            else:
                del row["profile"]
        return json.dumps({"schema": version, "asset": spec}, sort_keys=True, allow_nan=False)

    @classmethod
    def loads(cls, text):
        doc = json.loads(text)
        if doc.get("schema") not in ("roboassets/1", "roboassets/2"):
            raise ValueError("Unknown asset version")
        spec = doc["asset"]
        parts = []
        for row in spec.pop("parts"):
            if "profile" in row and doc["schema"] == "roboassets/1":
                raise ValueError("Profiles require roboassets/2")
            parts.append(Part(finish=Finish(**row.pop("finish")), **row))
        joints = [Joint(**j) for j in spec.pop("joints")]
        return cls(parts=parts, joints=joints, **spec)
