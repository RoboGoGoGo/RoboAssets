"""Flatten local subassemblies once, keeping the ordinary Asset runtime format."""

from dataclasses import replace
from math import pi, remainder

import numpy as np

from .model import Asset
from .scene import Place


def assemble(name, components):
    """Combine stationary bases and articulated components in one local frame.

    An Asset is already in the local frame and keeps its names. A Place prefixes
    part names and gives its name to a single joint. Multiple joints get prefixes.
    Only quarter turns preserve the axis-aligned box representation.
    """
    parts, joints = [], []
    for component in components:
        model = component.asset if isinstance(component, Place) else component
        if isinstance(model, Asset) and (model.sites or model.markings):
            raise ValueError("Apply annotations to the assembled model")
        if isinstance(model, Asset) and model.behavior is not None:
            raise ValueError("Keep functional assets as standalone placements")
        if isinstance(component, Asset):
            if component.movable:
                raise ValueError("Keep free objects separate from assemblies")
            parts.extend(component.parts)
            joints.extend(component.joints)
            continue
        if not isinstance(component, Place) or component.asset.movable:
            raise ValueError("Expected fixed or articulated components")
        if abs(remainder(component.yaw, pi / 2)) > 1e-10:
            raise ValueError("Local components require quarter turns")
        rotation = np.rint(component.root[:3, :3])
        prefix = component.name
        model = component.asset
        links = {
            j.name: prefix if len(model.joints) == 1 else f"{prefix}_{j.name}" for j in model.joints
        }
        for j in model.joints:
            joints.append(
                replace(
                    j,
                    name=links[j.name],
                    axis=rotation @ j.axis,
                    handle=rotation @ j.handle + component.center,
                    pivot=None if j.pivot is None else rotation @ j.pivot + component.center,
                )
            )
        for p in model.parts:
            size = abs(rotation) @ p.size if len(p.size) == 3 else p.size
            parts.append(
                replace(
                    p,
                    name=f"{prefix}_{p.name}",
                    size=size,
                    round_axis=(
                        "xyz"[abs(rotation[:, "xyz".index(p.round_axis)]).argmax()]
                        if p.round_axis
                        else None
                    ),
                    center=rotation @ p.center + component.center,
                    link=links.get(p.link, "fixed"),
                )
            )
    return Asset(name, parts, joints)
