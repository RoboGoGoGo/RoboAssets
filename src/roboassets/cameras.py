"""Reusable synthetic RGB-D sensors. Distances are metres in the named site frame."""

from dataclasses import dataclass

import numpy as np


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
    on_link: bool = False

    def __post_init__(self):
        if not all(isinstance(v, str) and v.isidentifier() for v in (self.name, self.site)):
            raise ValueError("Expected camera and site identifiers")
        if (
            any(type(n) is not int or not 16 <= n <= 4096 for n in (self.width, self.height))
            or type(self.fovy_deg) not in (float, int)
            or not 0 < self.fovy_deg < 179
            or not isinstance(self.outputs, (list, tuple))
            or tuple(self.outputs) not in (("rgb",), ("depth_m",), ("rgb", "depth_m"))
            or type(self.on_part) is not bool
            or type(self.on_link) is not bool
            or (self.on_part and self.on_link)
        ):
            raise ValueError("Invalid RGB-D sensor specification")
        object.__setattr__(self, "outputs", tuple(self.outputs))
        for key in ("eye_m", "target_m", "up"):
            v = np.asarray(getattr(self, key))
            if v.shape != (3,) or v.dtype.kind not in "iuf" or not np.isfinite(v).all():
                raise ValueError("Expected finite camera coordinates")
            object.__setattr__(self, key, tuple(map(float, v)))
        if np.linalg.norm(np.cross(np.subtract(self.target_m, self.eye_m), self.up)) < 1e-10:
            raise ValueError("Degenerate camera axes")

    def site_frame(self, asset, *, robot=None, positions=None):
        """Return the mount frame relative to the asset root, including articulated motion."""
        from .sensors import attachment

        return attachment(self, asset, robot=robot, positions=positions)


def camera_mounts(asset):
    """Read the installed camera declarations, including custom or renamed designs."""
    return tuple(m for m in asset.sensors if isinstance(m, CameraMount))
