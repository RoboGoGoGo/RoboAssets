"""Opt-in cooking equipment for existing kitchen placements."""

from dataclasses import replace
from math import cos, pi, sin
from typing import NamedTuple

import numpy as np

from .appliances import _GLASS, _trim, oven
from .catalog import INK, IVORY, STEEL
from .collection.pans import PANS
from .model import Asset, Joint, Part, Radial, Site
from .scene import Place

# Control order on the fascia, existing hob position, nominal input in watts.
BURNERS = {
    "front_left": (0, 3200),
    "rear_left": (2, 1700),
    "rear_right": (3, 3200),
    "front_right": (1, 1700),
}
EFFICIENCY = 0.45


def is_gas_range(asset):
    return (
        asset.behavior == "oven"
        and any(p.name == "cap_front_left" for p in asset.parts)
        and BURNERS.keys() <= {j.name for j in asset.joints}
    )


def gas_range(asset=None):
    """Fit a four-valve hob without moving the door, fascia or pan support plane."""
    asset = oven() if asset is None else asset
    if asset.name != "oven":
        raise ValueError("Expected the kitchen oven")
    if is_gas_range(asset):
        return asset
    old = {p.name: p for p in asset.parts}
    parts = [
        p
        for p in asset.parts
        if not p.name.startswith(("ring_", "zone_", "dial_", "mark_"))
        and p.name != "surface"
        and p.link not in BURNERS
        and p.name not in {name + "_seat" for name in BURNERS}
    ]
    joints = [j for j in asset.joints if j.name not in BURNERS]
    sites = [s for s in asset.sites if s.name not in BURNERS and not s.name.startswith("pan_")]
    slab = old["cooktop"]
    top = slab.center[2] + slab.half[2]
    parts.append(
        _trim("surface", (0, 0, top - 0.030), (*slab.size[:2], 0.009), _GLASS, bevel=0.002)
    )
    for i, (name, (zone, _)) in enumerate(BURNERS.items()):
        x, y, _ = old[f"zone_{zone}"].center
        radius = 0.048 if zone in (0, 3) else 0.035
        parts.extend(
            [
                _trim("base_" + name, (x, y, top - 0.022), (radius + 0.009, 0.007), STEEL),
                _trim("head_" + name, (x, y, top - 0.016), (radius - 0.003, 0.005), STEEL),
                _trim("cap_" + name, (x, y, top - 0.0115), (radius, 0.004), INK),
            ]
        )
        for k, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            parts.append(
                _trim(
                    f"rail_{name}_{k}",
                    (x + dx * 0.118, y + dy * 0.118, top - 0.014),
                    (0.012, 0.248, 0.014) if dx else (0.224, 0.012, 0.014),
                    INK,
                    bevel=0.002,
                )
            )
            for style, offset, length, h in (
                ("foot", 0.118, 0.012, 0.0045),
                ("bar", 0.090, 0.068, 0.007),
            ):
                parts.append(
                    _trim(
                        f"{style}_{name}_{k}",
                        (
                            x + dx * offset,
                            y + dy * offset,
                            top - h / 2 - (0.021 if style == "foot" else 0),
                        ),
                        (length, 0.012, h) if dx else (0.012, length, h),
                        INK,
                        bevel=0.0015,
                    )
                )
        # The handle is off-axis so a tangential grasp can turn the dial.
        cx, _, cz = old[f"dial_{zone if 'temperature_knob' in old else i}"].center
        pivot = (cx, -0.319, cz)
        travel = 1.5 * pi
        joints.append(
            Joint(
                name,
                (0, 1, 0),
                travel,
                (cx, -0.33, cz + 0.017),
                pivot,
                damping=0.003,
                resistance=0.015,
            )
        )
        parts.extend(
            [
                Part(
                    "dial_" + name,
                    pivot,
                    (0.044, 0.028, 0.044),
                    INK,
                    name,
                    mass=0.055,
                    round_axis="y",
                    bevel=0.002,
                ),
                Part(
                    "bezel_" + name,
                    (cx, -0.302, cz),
                    (0.051, 0.004, 0.051),
                    STEEL,
                    collision=False,
                    round_axis="y",
                    bevel=0.001,
                ),
                _trim(
                    "mark_" + name,
                    (cx, -0.334, cz + 0.013),
                    (0.003, 0.002, 0.015),
                    IVORY,
                    name,
                    bevel=0.0005,
                ),
            ]
        )
        for k in range(10):
            a = travel * k / 9
            parts.append(
                _trim(
                    f"tick_{name}_{k}",
                    (cx + 0.03 * sin(a), -0.301, cz + 0.03 * cos(a)),
                    (0.003, 0.002, 0.005 if k == 0 else 0.003),
                    INK,
                    bevel=0.0005,
                )
            )
        for k in range(4):
            parts.append(
                _trim(
                    f"map_{name}_{k}",
                    (cx - 0.038 + 0.006 * (k % 2), -0.301, cz - 0.003 + 0.006 * (k // 2)),
                    (0.004, 0.002, 0.004),
                    IVORY if k == zone else INK,
                    bevel=0.0005,
                )
            )
        sites.extend(
            [
                Site(name, "dial_" + name, ("turn",), (0, -1, 0.75)),
                Site("pan_" + name, "cooktop", ("place",), (x / slab.half[0], y / slab.half[1], 1)),
            ]
        )
    return replace(asset, parts=parts, joints=joints, sites=sites, behavior="oven")


def burner_components(place, aliases, bind):
    from robophysics.functional import (
        Battery,
        Burner,
        Circuit,
        Conductor,
        Resistor,
        Switch,
        ThermalMass,
        Trigger,
    )

    components = []
    supply = bind("ignition", Battery(12, 36000, 0.02))
    loads = []
    for name, (_, watts) in BURNERS.items():
        joint = aliases[f"{place.name}.{name}"]
        node = bind("zone_" + name, ThermalMass(910, 293.15))
        opened = bind("open_" + name, Trigger(joint, 0.01, 0.005))
        switch = bind("igniter_" + name, Switch("+", name, 0.01, trigger=opened))
        load = bind("enable_" + name, Resistor(name, "-", 120))
        loads.extend((switch, load))
        components.extend(
            [
                bind("burner_" + name, Burner(load, joint, node, 36e6, watts, EFFICIENCY)),
                bind("loss_" + name, Conductor(node, 293.15, 3.7)),
            ]
        )
    return [Circuit(supply, *loads), *components]


def flame_geometry(radius):
    """A ring of tapered blue jets, rising out of the burner ports."""
    from .surfaces import revolved

    vertices, faces, normals = revolved(((0, 0), (0.0035, 0), (0.003, 0.006), (0, 0.014)), 8)
    count = 32 if radius > 0.04 else 24
    angles = (np.arange(count) + 0.5) * (2 * pi / count)
    direction = np.column_stack((np.cos(angles), np.sin(angles), np.zeros(count)))
    jets = vertices + direction[:, None, :] * (radius + 0.001 + 0.4 * vertices[:, 2:3])
    indices = faces + len(vertices) * np.arange(count)[:, None, None]
    return jets.reshape(-1, 3), indices.reshape(-1, 3), np.tile(normals, (count, 1))


class Lid(NamedTuple):
    nodes: tuple[str, ...]
    seat: float
    radius: float
    mass: float

    @property
    def knob(self):
        return self.nodes[-1]


# Original visual nodes ending with the grip, dimensions in metres and estimated mass in kg.
LIDS = {
    "pbr_hemlagad_saucepan": Lid(
        ("sculpt_8", "tube_9", "cylinder_10", "cylinder_11", "sculpt_12"),
        0.094,
        0.097,
        0.21,
    ),
    "pbr_enameled_dutch_oven": Lid(
        (
            "turn_7",
            "turn_8",
            "oval_9",
            "tube_10",
            "cylinder_11",
            "tube_13",
            "tube_14",
            "tube_15",
            "cylinder_12",
        ),
        0.118,
        0.136,
        1.45,
    ),
}


def split_lid(place):
    """Expose the lid as a free body, preserving the authored pose and total mass."""
    a = place.asset
    if a.name not in LIDS:
        raise ValueError("Expected lidded cookware")
    spec = LIDS[a.name]
    names, seat, radius, mass = spec
    parts = {p.name: p for p in a.parts}
    if not set(names) <= parts.keys():
        raise ValueError("Missing lid parts")
    proxy = parts["proxy"]
    origin = np.array((*parts[spec.knob].center[:2], seat))
    height = proxy.size[2] - seat
    body = replace(
        proxy, center=(0, 0, seat / 2), size=(*proxy.size[:2], seat), mass=proxy.mass - mass
    )
    pan = replace(
        a, parts=[body, *(p for p in a.parts if p.visible and p.name not in names)], compound=False
    )
    # A broad base and narrower knob let the fingers close above the rim.
    shell = replace(proxy, center=(0, 0, height / 2), size=(radius, height), mass=mass)
    cap = Asset(
        a.name + "_lid",
        [shell, *(replace(parts[n], center=parts[n].center - origin) for n in names)],
        radial=Radial(
            radius,
            (
                (0.005, radius, 0.001),
                (0.016, 0.018, 0.001),
                (0.026, 0.016, 0.001),
                (0.029, 0.026, 0.001),
                (height, 0.026, 0.001),
            ),
            sides=20,
        ),
        sites=[
            Site(side + "_side", spec.knob, ("grasp", "lift"), (sign, 0, 0))
            for side, sign in (("left", -1), ("right", 1))
        ],
    )
    center = (place.root @ np.r_[origin, 1])[:3]
    return replace(place, asset=pan), Place(place.name + "_lid", cap, center, place.yaw)


def cooking_setup(places):
    """Upgrade ranges and separate only lids seated over a burner."""
    places = tuple(
        replace(p, asset=gas_range(p.asset)) if p.asset.name == "oven" else p for p in places
    )
    seats = [
        v
        for p in places
        if p.asset.name == "oven"
        for k, v in p.interaction_points().items()
        if k.startswith("pan_")
    ]
    result = []
    for p in places:
        spec = LIDS.get(p.asset.name)
        if spec and any(b.name == spec.knob for b in p.asset.parts):
            pan, lid = split_lid(p)
            base = (*lid.center[:2], p.center[2])
            if any(np.linalg.norm(pos - base) < 0.02 for pos in seats):
                result.extend((pan, lid))
                continue
        result.append(p)
    if len({p.name for p in result}) != len(result):
        raise ValueError("Duplicate cooking placement name")
    return tuple(result)


def radiant_components(place, aliases, bind):
    """Separate electrical loads for the four radiant controls."""
    from robophysics.functional import (
        Battery,
        Circuit,
        Conductor,
        Resistor,
        Rheostat,
        Switch,
        ThermalMass,
        Trigger,
    )

    supply = bind("hob_supply", Battery(240, 360000, 0.02))
    loads = []
    losses = []
    for name, (_, rating) in BURNERS.items():
        joint = aliases[f"{place.name}.{name}"]
        node = bind("zone_" + name, ThermalMass(1300, 293.15))
        on = bind("open_" + name, Trigger(joint, 0.01, 0.005))
        resistance = 240**2 / rating
        loads.extend(
            [
                bind("enable_" + name, Switch("+", name, 0.01, trigger=on)),
                bind("level_" + name, Rheostat(name, "out_" + name, 0.01, joint, resistance * 2)),
                bind("element_" + name, Resistor("out_" + name, "-", resistance, thermal=node)),
            ]
        )
        losses.append(bind("loss_" + name, Conductor(node, 293.15, 6)))
    return [Circuit(supply, *loads), *losses]


# Signed offsets to vessel center, excluding the long handle.
PAN_OFFSETS = {
    **{key: -pan.offset / 1000 for key, pan in PANS.items()},
    "pbr_hemlagad_saucepan": -0.10575,
    "pbr_enameled_dutch_oven": 0,
}


def pans_on_hob(places, world=None):
    """Return seated vessel names per zone for one range. Use live body poses if supplied."""
    from .solids import body_frame

    places = tuple(places)
    ranges = [p for p in places if p.asset.name == "oven"]
    if len(ranges) != 1:
        raise ValueError("Expected one range")
    seats = ranges[0].interaction_points()
    result = {}
    for p in places:
        if p.asset.name not in PAN_OFFSETS:
            continue
        root = p.root
        if world is not None:
            s = p.state(world)
            body = np.eye(4)
            body[:3, 3] = s["body.position"]
            body[:3, :3] = s["body.rotation"]
            root = body @ np.linalg.inv(body_frame(p.asset)[0])
        if root[2, 2] < 0.98:
            continue
        base = (root @ [PAN_OFFSETS[p.asset.name], 0, 0, 1])[:3]
        for name in BURNERS:
            delta = base - seats["pan_" + name]
            if abs(delta[2]) <= 0.006 and np.linalg.norm(delta[:2]) <= 0.055:
                result[name] = p.name
    return result
