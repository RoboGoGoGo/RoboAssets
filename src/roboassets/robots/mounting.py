"""Attach a tool's complete joint tree and surfaces to a parent wrist."""

from dataclasses import dataclass, replace
from math import atan2, degrees, hypot

import numpy as np

from .bodywork import Panel, rotation

DOWN = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))
FORWARD = ((1, 0, 0), (0, 0, -1), (0, 1, 0))


@dataclass(frozen=True)
class Attachment:
    base_mass: float
    base: tuple
    links: tuple
    sites: tuple


def _angles(matrix):
    cp = hypot(matrix[0, 0], matrix[1, 0])
    pitch = atan2(-matrix[2, 0], cp)
    if cp < 1e-12:
        return 0, pitch, atan2(-matrix[0, 1], matrix[1, 1])
    return (atan2(matrix[2, 1], matrix[2, 2]), pitch, atan2(matrix[1, 0], matrix[0, 0]))


def _member(block, basis, origin, prefix):
    width, depth, height = (abs(basis) @ np.array(block.size) * 1000).tolist()
    x, y, z = (origin + basis @ block.center * 1000).tolist()
    axis = block.round_axis
    if axis:
        axis = "xyz"[np.argmax(abs(basis[:, "xyz".index(axis)]))]
    changes = {}
    if isinstance(block, Panel):
        changes["angles"] = _angles(basis @ rotation(block.angles))
    return replace(
        block,
        name=prefix + block.name,
        x=x,
        y=y,
        z=z - height / 2,
        width=width,
        depth=depth,
        height=height,
        round_axis=axis,
        **changes,
    )


def attach(hand, parent, face, axes, prefix=""):
    """Mount a tool blueprint on a face in mm. Axes are columns of a rotation.

    Axis-aligned quarter turns preserve the catalog's exact box contacts.
    The mount is at the origin of the tool blocks. Its independent asset
    has been recentered around the footprint, as have its joint pivots.
    """
    basis = np.asarray(axes, dtype=float)
    if (
        basis.shape != (3, 3)
        or not np.isin(basis, (-1, 0, 1)).all()
        or not np.array_equal(basis.T @ basis, np.eye(3))
        or np.linalg.det(basis) != 1
    ):
        raise ValueError("Expected three distinct right-handed cardinal axes")
    origin = np.asarray(face, dtype=float)
    members = prefix + "tool_"
    owners = {name: j.name for j in hand.axes for name in j.members}
    sections = {j.name: [] for j in hand.axes}
    sections["base"] = []
    for part in hand.design.members:
        sections[owners.get(part.name, "base")].append(_member(part, basis, origin, members))
    shift = hand.build("tool").interaction_points()["mount"]
    links = []
    for j in hand.axes:
        if j.reference or j.inertial:
            raise ValueError("Expected a relative hand joint with geometry-based inertia")
        limits = tuple(
            x * 1000 if j.kind == "prismatic" else degrees(x) for x in (j.lower, j.upper)
        )
        pivot = origin + basis @ (j.origin - shift) * 1000
        links.append(
            (
                prefix + j.name,
                parent if j.parent == "base" else prefix + j.parent,
                (j.kind, tuple((basis @ j.axis).tolist())),
                tuple(pivot.tolist()),
                limits,
                j.mass,
                j.effort,
                j.speed,
                tuple(sections[j.name]),
            )
        )
    sites = tuple(
        replace(
            site,
            name=prefix + site.name,
            part=members + site.part,
            offset=tuple(basis @ site.offset),
        )
        for site in hand.design.sites
    )
    return Attachment(hand.base_mass, tuple(sections["base"]), tuple(links), sites)
