"""Sensor inventory for a native robot assembly. No renderer or simulator required."""

from dataclasses import dataclass

import numpy as np

from .cameras import CameraMount, camera_mounts
from .model import frame


@dataclass(frozen=True)
class LidarMount:
    """Synthetic planar scanner at the optical center of its housing."""

    part: str
    name: str = "lidar"
    beams: int = 360
    min_range_m: float = 0.05
    max_range_m: float = 20.0

    def __post_init__(self):
        if (
            not all(isinstance(v, str) and v.isidentifier() for v in (self.part, self.name))
            or type(self.beams) is not int
            or not 1 <= self.beams <= 65536
            or any(type(r) not in (int, float) for r in (self.min_range_m, self.max_range_m))
            or not 0 <= self.min_range_m < self.max_range_m < np.inf
        ):
            raise ValueError("Invalid LiDAR mount or range limits")

    def site_frame(self, asset, *, robot=None, positions=None):
        """Scanner +X points along robot forward (-Y at rest), +Y left, +Z up."""
        part = next((p for p in asset.parts if p.name == self.part and p.visible), None)
        if part is None:
            raise ValueError(f"Missing LiDAR housing {self.part!r}")
        if robot is not None:
            if robot.asset != asset:
                raise ValueError("LiDAR and robot assemblies differ")
            parent = robot.part_poses(positions)[self.part]
        else:
            if positions is not None:
                raise ValueError("Supply an articulated robot for joint positions")
            parent = frame(part.center)
        return parent @ frame((0, 0, 0), -np.pi / 2)


def sensor_mounts(asset) -> tuple[CameraMount | LidarMount, ...]:
    """Discover cameras independently from laser scanners. A barcode reader is not a lidar."""
    cameras = camera_mounts(asset)
    parts = {s.part for s in asset.sites if "scan" in s.actions and s.part in {"scanner", "lidar"}}
    # This assembly has a physical scanner but only exposes a separate code-reader site.
    if asset.name == "clinic_courier_robot":
        parts.add("scanner")
    if len(parts) > 1:
        raise ValueError("Ambiguous LiDAR housing")
    if not parts:
        return cameras
    laser = LidarMount(parts.pop())
    laser.site_frame(asset)
    return (*cameras, laser)
