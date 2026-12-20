"""Assemble independent, editable catalog objects from a declarative room plan."""

import json
from dataclasses import dataclass
from math import degrees
from pathlib import Path

from ..ggg import save_layout
from .layout import Instance, resolve_layout
from .plan import match, read
from .validation import Issue, validate

__all__ = ["Scene", "Instance", "Issue", "build", "match"]


@dataclass(frozen=True)
class Scene:
    plan: dict
    objects: dict[str, Instance]

    def validate(self, *, tolerance=0.001):
        """Return all rest-pose issues above the given tolerance in metres."""
        return tuple(validate(self.plan, self.objects, tolerance))

    @property
    def places(self):
        return tuple(obj.placement() for obj in self.objects.values())

    def physics(self):
        from .exchange import physics

        return physics(self)

    def glb_scene(self):
        from .exchange import glb_scene

        return glb_scene(self)

    def resolved(self):
        """Resolve all relationships to absolute metric centers, orientations and IDs."""
        objects = []
        for item in self.objects.values():
            row = {
                k: v
                for k, v in item.row.items()
                if k
                not in {
                    "on",
                    "offset",
                    "overhang_m",
                    "against",
                    "beside",
                    "around",
                    "gap",
                    "side",
                    "surface",
                    "_seat",
                    "xy",
                    "yaw",
                    "rotation",
                    "facing",
                }
            }
            row["center"] = item.center.tolist()
            if "rotation" in item.row:
                row["rotation"] = item.row["rotation"]
            else:
                row["yaw"] = degrees(item.yaw)
            objects.append(row)
        return {**{k: v for k, v in self.plan.items() if k != "room"}, "objects": objects}

    def export(self, path):
        """Write a GLB, a resolved JSON plan, or a native RoboScenario layout."""
        path = Path(path)
        if path.suffix.lower() == ".glb":
            self.glb_scene().export(path)
        elif path.suffix.lower() == ".json":
            path.write_text(json.dumps(self.resolved(), indent=2, allow_nan=False) + "\n")
        elif path.suffix.lower() == ".zip":
            save_layout(path, "room", self.places)
        else:
            raise ValueError("Choose .glb, .json or .zip")
        return path


def build(source, *, strict=False):
    """Read a mapping, JSON file or optional YAML file and resolve references in any order."""
    plan = read(source)
    scene = Scene(plan, resolve_layout(plan))
    if strict and (issues := scene.validate()):
        raise ValueError("Invalid layout: " + "; ".join(map(str, issues)))
    return scene
