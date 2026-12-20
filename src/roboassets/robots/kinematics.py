"""Joint trees for complete robots, separate from single-axis room fixtures.

The neutral model is an ordinary RoboAssets assembly. Each joint moves a set
of named members and its descendants. Axes and pivots are given in the common
neutral frame, with all distances in metres and angles in radians.
"""

from dataclasses import asdict, dataclass, replace
from math import isfinite, radians
from xml.etree import ElementTree as ET

import numpy as np

from ..construction import Design
from ..model import Asset, Joint, frame
from .gauges import grasp_samples


@dataclass(frozen=True)
class Inertial:
    """Center in the neutral asset frame and inertia about that center in kg m²."""

    center: tuple
    tensor: tuple

    def __post_init__(self):
        matrix = np.asarray(self.tensor)
        if (
            len(self.center) != 3
            or not np.isfinite(self.center).all()
            or matrix.shape != (3, 3)
            or not np.isfinite(matrix).all()
            or not np.allclose(matrix, matrix.T)
            or np.min(np.linalg.eigvalsh(matrix)) <= 0
        ):
            raise ValueError("Expected a positive definite link inertia")


@dataclass(frozen=True)
class Axis:
    name: str
    parent: str
    kind: str
    axis: tuple
    origin: tuple
    lower: float
    upper: float
    mass: float
    effort: float
    speed: float
    members: tuple
    reference: float = 0.0
    inertial: Inertial | None = None

    def __post_init__(self):
        if (
            not self.name.isidentifier()
            or self.kind not in ("revolute", "prismatic")
            or len(self.origin) != 3
            or len(self.axis) != 3
            or not np.isclose(np.linalg.norm(self.axis), 1.0, atol=1e-10, rtol=0)
            or not all(
                isfinite(v)
                for v in (
                    *self.origin,
                    self.lower,
                    self.upper,
                    self.mass,
                    self.effort,
                    self.speed,
                    self.reference,
                )
            )
            or not self.lower <= 0 <= self.upper
            or self.lower >= self.upper
            or min(self.mass, self.effort, self.speed) <= 0
            or (not self.members and self.inertial is None)
        ):
            raise ValueError(f"Invalid robot axis {self.name}")

    def transform(self, value):
        if not self.lower <= value <= self.upper:
            raise ValueError(f"Joint {self.name} outside its limits")
        if self.kind == "prismatic":
            return frame(np.array(self.axis) * value)
        # The room fixture primitive uses a nonnegative stroke. Reverse the
        # rotation axis for a signed angle while keeping the same pivot.
        axis = self.axis if value >= 0 else tuple(-v for v in self.axis)
        return Joint(
            self.name, axis, max(abs(self.lower), self.upper), self.origin, self.origin
        ).transform(abs(value))


@dataclass(frozen=True)
class Robot:
    """A robot's rest assembly, joint tree, example configurations and link masses."""

    asset: Asset
    base_mass: float
    joints: tuple[Axis, ...]
    poses: dict
    controller: dict | None = None

    def __post_init__(self):
        if not isfinite(self.base_mass) or self.base_mass < 0 or not self.joints:
            raise ValueError("Expected nonnegative base mass and at least one moving joint")
        links = {"base"}
        remaining = {p.name for p in self.asset.parts if p.visible}
        for j in self.joints:
            if j.name in links or j.parent not in links:
                raise ValueError(f"Expected unique joints in parent-first order at {j.name}")
            if not j.members and not any(child.parent == j.name for child in self.joints):
                raise ValueError("Only intermediate coordinate frames can have empty members")
            links.add(j.name)
            for name in j.members:
                if name not in remaining:
                    raise ValueError(f"Missing or multiply assigned member {name}")
                remaining.remove(name)
        if bool(remaining) != bool(self.base_mass):
            raise ValueError("Only a massless world root may omit base geometry")
        for m in self.asset.sensors:
            if getattr(m, "on_link", False):
                m.site_frame(self.asset, robot=self)
        for values in self.poses.values():
            self.transforms(values)

    def transforms(self, positions=None):
        """Return a 4x4 displacement for each link. Unspecified joints are at zero."""
        q = {} if positions is None else positions
        unknown = q.keys() - {j.name for j in self.joints}
        if unknown:
            raise ValueError(f"Unknown robot joints {sorted(unknown)}")
        result = {"base": np.eye(4)}
        for j in self.joints:
            result[j.name] = result[j.parent] @ j.transform(q.get(j.name, 0))
        return result

    def part_poses(self, positions=None):
        """Absolute poses of the named member frames in robot coordinates."""
        transforms = self.transforms(positions)
        owners = {p: j.name for j in self.joints for p in j.members}
        return {
            p.name: transforms[owners.get(p.name, "base")] @ frame(p.center)
            for p in self.asset.parts
            if p.visible
        }

    def source_positions(self, positions=None):
        """Convert displacements about the displayed rest pose to source joint coordinates."""
        self.transforms(positions)
        return {j.name: j.reference + (positions or {}).get(j.name, 0) for j in self.joints}

    def from_source(self, positions):
        """Convert named source coordinates into displacements, defaulting to rest."""
        by_name = {j.name: j for j in self.joints}
        unknown = positions.keys() - by_name.keys()
        if unknown:
            raise ValueError(f"Unknown robot joints {sorted(unknown)}")
        result = {}
        for j in self.joints:
            value = positions.get(j.name, j.reference) - j.reference
            # Adding then subtracting a reference at a hard stop can lose one ulp.
            if not j.lower - 1e-14 <= value <= j.upper + 1e-14:
                raise ValueError(f"Joint {j.name} outside its limits")
            result[j.name] = min(j.upper, max(j.lower, value))
        return result

    def site_frames(self, positions=None):
        """Frames at action points, with axes parallel to the asset at rest.

        Each frame follows its site's link. For example a hand placed with
        wrist @ inv(hand.site_frames()["mount"]) extends along wrist +Z.
        """
        poses = self.part_poses(positions)
        parts = {p.name: p for p in self.asset.parts}
        return {
            s.name: poses[s.part] @ frame(parts[s.part].half * s.offset) for s in self.asset.sites
        }

    def interaction_points(self, positions=None):
        """Transform the asset's action sites through all upstream joints."""
        return {name: pose[:3, 3] for name, pose in self.site_frames(positions).items()}

    @classmethod
    def from_description(cls, asset, description):
        """Bind a saved robot/1 joint tree to its neutral native assembly."""
        if (
            not isinstance(description, dict)
            or description.get("schema") != "roboassets/robot/1"
            or description.get("name") != asset.name
            or asset.joints
        ):
            raise ValueError("Expected a matching robot description and neutral asset")
        joints = []
        for record in description["joints"]:
            fields = dict(record)
            for key in ("axis", "origin", "members"):
                fields[key] = tuple(fields[key])
            inertia = fields.get("inertial")
            if inertia is not None:
                fields["inertial"] = Inertial(
                    tuple(inertia["center"]), tuple(tuple(row) for row in inertia["tensor"])
                )
            joints.append(Axis(**fields))
        robot = cls(
            asset,
            description["base_mass"],
            tuple(joints),
            description["poses"],
            description.get("controller"),
        )
        # Site ownership and coordinate units must agree with the supplied assembly.
        import json

        expected = json.loads(json.dumps(robot.description(), allow_nan=False))
        if json.loads(json.dumps(description, allow_nan=False)) != expected:
            raise ValueError("Robot description differs from the supplied joint tree or sites")
        return robot

    def description(self):
        """Serializable companion to the neutral GLB, keyed by visible node names."""
        owners = {p: j.name for j in self.joints for p in j.members}
        points = self.interaction_points()
        samples = {
            pose: {
                "name": p.name,
                "center": p.center,
                "size": p.size,
                "rgb": p.finish.rgb,
                **({"profile": p.profile} if p.profile else {}),
            }
            for pose, p in grasp_samples(self).items()
        }
        return {
            "schema": "roboassets/robot/1",
            "name": self.asset.name,
            "frame": "Z up, neutral asset coordinates",
            "units": "metres, radians, kilograms, seconds, newtons",
            "base_mass": self.base_mass,
            "joints": [asdict(j) for j in self.joints],
            "sites": {
                s.name: {
                    "member": s.part,
                    "link": owners.get(s.part, "base"),
                    "point": points[s.name].tolist(),
                    "actions": s.actions,
                }
                for s in self.asset.sites
            },
            "poses": {key: dict(q) for key, q in self.poses.items()},
            **({"samples": samples} if samples else {}),
            **({"controller": self.controller} if self.controller else {}),
        }

    def urdf(self):
        """Standalone articulated URDF with primitive geometry and estimated dynamics."""
        from ..exchange import mass_properties, primitive
        from ..robot_xml import _INERTIA, _pose, _shape, node, tensor, vec
        from . import robot_design
        from .bodywork import skin

        design = robot_design(self.asset.name)
        panels = {b.name: b for b in design.members} if design is not None else {}

        root = ET.Element("robot", name=self.asset.name)
        if self.controller and self.controller["kind"] == "delta":
            root.append(
                ET.Comment(
                    " Parallel linkage opened at five ball joints. Supply the coordinated joint "
                    "positions from the accompanying rig or roboassets.robots.delta_positions. "
                )
            )
        owners = {name: j.name for j in self.joints for name in j.members}
        origins = {"base": np.zeros(3)}
        for j in (None, *self.joints):
            key = j.name if j else "base"
            origin = np.array(j.origin) if j else origins["base"]
            origins[key] = origin
            link = node(root, "link", name=key)
            if not j and self.base_mass == 0:
                continue
            parts = [p for p in self.asset.parts if p.visible and owners.get(p.name, "base") == key]
            if j and j.inertial:
                mass = j.mass
                center = np.asarray(j.inertial.center)
                inertia = np.asarray(j.inertial.tensor)
            else:
                # Distribute the estimated link mass by member box volume.
                volume = sum(np.prod(p.size) for p in parts)
                kg = j.mass if j else self.base_mass
                weighted = [
                    replace(p, link=key, collision=True, mass=kg * np.prod(p.size) / volume)
                    for p in parts
                ]
                mass, center, inertia = mass_properties(self.asset, weighted)
            inertial = node(link, "inertial")
            _pose(inertial, center - origin, False)
            node(inertial, "mass", value=str(mass))
            node(
                inertial,
                "inertia",
                **{k: str(v) for k, v in zip(_INERTIA, tensor(inertia), strict=True)},
            )
            for p in parts:
                shape = primitive(p, False)
                profile = skin(p, panels.get(p.name))
                angles = None
                if profile:
                    angles = profile.angles
                    shape = profile.primitive()
                    if profile.kind == "ellipsoid" and len(set(profile.size)) == 1:
                        shape = ("sphere", (profile.size[0] / 2,), "z")
                for tag in ("visual", "collision"):
                    name = p.name if tag == "visual" else "contact_" + p.name
                    _shape(
                        node(link, tag, name=name),
                        p,
                        tag == "collision",
                        origin,
                        False,
                        shape,
                        angles,
                    )
            if j:
                joint = node(root, "joint", name=j.name, type=j.kind)
                node(joint, "parent", link=j.parent)
                node(joint, "child", link=key)
                _pose(joint, origin - origins[j.parent], False)
                node(joint, "axis", xyz=vec(j.axis))
                node(
                    joint,
                    "limit",
                    lower=str(j.lower),
                    upper=str(j.upper),
                    effort=str(j.effort),
                    velocity=str(j.speed),
                )
                node(
                    joint,
                    "dynamics",
                    damping="0.08" if j.kind == "revolute" else "2",
                    friction="0.01",
                )
        ET.indent(root)
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)


@dataclass(frozen=True)
class Blueprint:
    design: Design
    base_mass: float
    axes: tuple
    poses: tuple
    controller: dict | None = None

    def build(self, name):
        return Robot(
            self.design.build(name),
            self.base_mass,
            self.axes,
            {k: dict(v) for k, v in self.poses},
            self.controller,
        )


def robot(family, environment, base_mass, base, links, sites, poses, *, mobile=False):
    """Author a tree with neutral mm coordinates. Use degrees and mm in example poses.

    Axis shorthands such as "z" and "slide_-x" cover cardinal directions.
    For oblique drives pass (kind, unit_vector) in the same neutral frame.
    """

    def name_parts(key, parts):
        return tuple(replace(p, name=p.name or f"{key}_{i}") for i, p in enumerate(parts))

    members = list(name_parts("base", base))
    joints = []
    units = {}
    for name, parent, axis, origin, limits, mass, effort, speed, parts in links:
        blocks = name_parts(name, parts)
        members.extend(blocks)
        if isinstance(axis, str):
            kind = "prismatic" if axis.startswith("slide_") else "revolute"
            axis = axis.removeprefix("slide_")
            sign = -1 if axis.startswith("-") else 1
            direction = tuple(sign if v == axis.lstrip("-") else 0 for v in "xyz")
        else:
            kind, direction = axis
        linear = kind == "prismatic"
        units[name] = 0.001 if linear else radians(1)
        joints.append(
            Axis(
                name,
                parent,
                kind,
                direction,
                tuple(v / 1000 for v in origin),
                limits[0] * units[name],
                limits[1] * units[name],
                mass,
                effort,
                speed,
                tuple(b.name for b in blocks),
            )
        )
    # Free Design assemblies are recentered around their bounding footprint.
    if mobile:
        centers = np.array([b.center for b in members])
        half = np.array([b.size for b in members]) / 2
        lo, hi = (centers - half).min(0), (centers + half).max(0)
        shift = (lo + hi) / 2
        shift[2] = lo[2]
        joints = [replace(j, origin=tuple((j.origin - shift).tolist())) for j in joints]
    mass = base_mass + sum(j.mass for j in joints)
    design = Design(
        family,
        environment,
        tuple(dict.fromkeys(a for s in sites for a in s.actions)),
        mass * 1000 if mobile else 0,
        tuple(members),
        (),
        None,
        tuple(sites),
    )
    examples = tuple(
        (label, tuple((k, v * units[k]) for k, v in q.items())) for label, q in poses.items()
    )
    return Blueprint(design, base_mass, tuple(joints), examples)
