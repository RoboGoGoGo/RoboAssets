"""Reusable synthetic RGB-D sensors. Distances are metres in the named site frame."""

from dataclasses import dataclass

import numpy as np

from .model import frame


@dataclass(frozen=True)
class CameraMount:
    """A virtual pinhole on a site. The parent axes follow the part at its rest orientation."""

    name: str
    site: str
    eye_m: tuple
    target_m: tuple
    up: tuple
    fovy_deg: float
    width: int = 320
    height: int = 200
    outputs: tuple = ("rgb", "depth_m")
    on_part: bool = False

    def __post_init__(self):
        if not all(isinstance(v, str) and v.isidentifier() for v in (self.name, self.site)):
            raise ValueError("Expected camera and site identifiers")
        if (
            any(type(n) is not int or not 16 <= n <= 4096 for n in (self.width, self.height))
            or type(self.fovy_deg) not in (float, int)
            or not 0 < self.fovy_deg < 179
            or self.outputs != ("rgb", "depth_m")
        ):
            raise ValueError("Invalid RGB-D sensor specification")
        for key in ("eye_m", "target_m", "up"):
            v = np.asarray(getattr(self, key))
            if v.shape != (3,) or v.dtype.kind not in "iuf" or not np.isfinite(v).all():
                raise ValueError("Expected finite camera coordinates")
            object.__setattr__(self, key, tuple(map(float, v)))
        if np.linalg.norm(np.cross(np.subtract(self.target_m, self.eye_m), self.up)) < 1e-10:
            raise ValueError("Degenerate camera axes")

    def site_frame(self, asset, *, robot=None, positions=None):
        """Return the mount frame relative to the asset root, including articulated motion."""
        if self.on_part:
            part = next((p for p in asset.parts if p.visible and p.name == self.site), None)
            if part is None:
                raise ValueError(f"Missing camera part {self.site!r}")
            if robot is not None:
                if robot.asset != asset:
                    raise ValueError("Camera and robot assemblies differ")
                return robot.part_poses(positions)[self.site]
            if positions is not None:
                raise ValueError("Supply an articulated robot for joint positions")
            return frame(part.center)
        site = next((s for s in asset.sites if s.name == self.site), None)
        if site is None:
            raise ValueError(f"Missing camera site {self.site!r} on {asset.name}")
        if robot is not None:
            if robot.asset != asset:
                raise ValueError("Camera and robot assemblies differ")
            return robot.site_frames(positions)[self.site]
        if positions is not None:
            raise ValueError("Supply an articulated robot for joint positions")
        part = next(p for p in asset.parts if p.name == site.part)
        return frame(part.center + part.half * site.offset)


# These are design choices for simulation. They do not modify asset geometry,
# mass, collision shapes or the identity of existing saved room definitions.
def _stereo(pitch_mm):
    return tuple(
        CameraMount(name, "camera", (x, -0.02, 0), (x, -1, 0), (0, 0, 1), 70, on_part=True)
        for name, x in (("left", pitch_mm / 2000), ("right", -pitch_mm / 2000))
    )


_MOUNTS = {
    "parcel_delivery_robot": _stereo(243),
    "floor_scrubber_robot": _stereo(148),
    "street_sweeper_robot": _stereo(256),
    "tow_robot": _stereo(172),
    **{
        model: (CameraMount("front", site, (0, -0.015, 0), (0, -1, 0), (0, 0, 1), 70),)
        for model, site in (
            ("robot_dog", "camera"),
            ("survey_hexapod", "depth_camera"),
            ("telepresence_robot", "camera"),
        )
    },
    "scara_pick_robot": (
        CameraMount("wrist", "flange", (0, -0.065, 0.01), (0, 0, -0.12), (0, 1, 0), 82),
    ),
    "tray_service_robot": (
        CameraMount("tray", "upper_tray", (0.345, -0.388, 0.395), (0, 0, 0), (0, 0, 1), 40),
    ),
    "shelf_picker_robot": (
        CameraMount("front", "camera", (0, -0.02, 0), (0, -1, 0), (0, 0, 1), 65),
        CameraMount("wrist", "tool_camera", (0, -0.02, 0), (0, -1, 0), (0, 0, 1), 75),
    ),
}


def camera_mounts(asset):
    """Discover only explicitly configured sensors. Validate sites on the supplied assembly."""
    mounts = _MOUNTS.get(asset.name, ())
    for mount in mounts:
        mount.site_frame(asset)
    return mounts
