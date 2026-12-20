"""Typed instruments, neutral attachment frames and portable asset records."""

from dataclasses import asdict, dataclass

import numpy as np

from .cameras import CameraMount
from .model import frame


def _names(part, name):
    if not all(isinstance(v, str) and v.isidentifier() for v in (part, name)):
        raise ValueError("Expected sensor and attachment identifiers")


class _Member:
    def site_frame(self, asset, *, robot=None, positions=None):
        return attachment(self, asset, robot=robot, positions=positions)


@dataclass(frozen=True)
class LidarMount(_Member):
    """Horizontal fan or stack of fans. +X points forward (-Y at rest)."""

    part: str
    name: str = "lidar"
    beams: int = 360
    min_range_m: float = 0.05
    max_range_m: float = 20.0
    elevations_deg: tuple = (0.0,)
    on_link: bool = False

    def __post_init__(self):
        _names(self.part, self.name)
        angles = tuple(self.elevations_deg)
        if (
            type(self.beams) is not int
            or not 1 <= self.beams <= 65536
            or type(self.on_link) is not bool
            or not 1 <= len(angles) <= 256
            or any(type(a) not in (float, int) or not -90 <= a <= 90 for a in angles)
            or any(a >= b for a, b in zip(angles, angles[1:], strict=False))
            or any(type(r) not in (int, float) for r in (self.min_range_m, self.max_range_m))
            or not 0 <= self.min_range_m < self.max_range_m < np.inf
        ):
            raise ValueError("Invalid LiDAR mount or range limits")
        object.__setattr__(self, "elevations_deg", angles)


@dataclass(frozen=True)
class ImuMount(_Member):
    part: str
    name: str = "imu"
    on_link: bool = False

    def __post_init__(self):
        _names(self.part, self.name)
        if type(self.on_link) is not bool:
            raise ValueError("Invalid IMU link flag")


@dataclass(frozen=True)
class ForceMount(_Member):
    """Net three-axis contact force on a member, in the member frame."""

    part: str
    name: str = "force"

    def __post_init__(self):
        _names(self.part, self.name)


@dataclass(frozen=True)
class TactileMount(_Member):
    """Normal forces in solver probe order on a contact pad."""

    part: str
    name: str = "touch"

    def __post_init__(self):
        _names(self.part, self.name)


_KINDS = {
    "rgbd": CameraMount,
    "lidar": LidarMount,
    "imu": ImuMount,
    "force": ForceMount,
    "tactile": TactileMount,
}


def mount_record(mount):
    for kind, cls in _KINDS.items():
        if type(mount) is cls:
            return {"kind": kind, **asdict(mount)}
    raise ValueError("Unknown sensor type")


def parse_mount(record):
    try:
        options = dict(record)
        return _KINDS[options.pop("kind")](**options)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid sensor declaration: {exc}") from exc


def member_name(mount, asset):
    if isinstance(mount, CameraMount):
        if mount.on_part or mount.on_link:
            return mount.site
        site = next((s for s in asset.sites if s.name == mount.site), None)
        if site is None:
            raise ValueError(f"Missing camera site {mount.site!r} on {asset.name}")
        return site.part
    return mount.part


def attachment(mount, asset, *, robot=None, positions=None):
    """Resolve a rigid member, named site or joint pivot in asset coordinates."""
    if robot is not None and robot.asset != asset:
        raise ValueError("Sensor and robot assemblies differ")
    name = member_name(mount, asset)
    if getattr(mount, "on_link", False):
        if robot is None:
            raise ValueError("Supply an articulated robot for a link sensor")
        joint = next((j for j in robot.joints if j.name == name), None)
        if joint is None and name != "base":
            raise ValueError(f"Missing sensor link {name!r}")
        pose = robot.transforms(positions)[name] @ frame(joint.origin if joint else (0, 0, 0))
    else:
        part = next((p for p in asset.parts if p.visible and p.name == name), None)
        if part is None:
            raise ValueError(f"Missing sensor part {name!r}")
        pose = frame(part.center)
        if robot is not None:
            pose = robot.part_poses(positions)[name]
        elif positions is not None:
            raise ValueError("Supply an articulated robot for joint positions")
        if isinstance(mount, CameraMount) and not mount.on_part:
            site = next(s for s in asset.sites if s.name == mount.site)
            pose = pose @ frame(part.half * site.offset)
    if isinstance(mount, LidarMount):
        pose = pose @ frame(yaw=-np.pi / 2)
    return pose


def validate_mounts(asset):
    names = set()
    for m in asset.sensors:
        mount_record(m)
        if m.name in names:
            raise ValueError(f"Duplicate sensor {m.name!r}")
        names.add(m.name)
        # Standalone assets contain neutral geometry. Link names bind with the joint tree.
        if not getattr(m, "on_link", False):
            m.site_frame(asset)


def sensor_mounts(asset):
    return asset.sensors
