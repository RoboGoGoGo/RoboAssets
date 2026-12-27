"""Illustrative, reversible display poses of the catalog's assembled rooms.

Each pose is a set of displacements from rest. Named instances move in the
room frame. Named members of an instance move in that instance's own frame.
These are visual snapshots. A physics world still starts at the layout pose.
"""

import numpy as np

from .environments import place_environment
from .kitchens import KITCHENS
from .model import frame
from .robot_rooms import APPROACHES
from .robots import ROBOT_IDS, dock_robot, drive, load_robot, wheel_angles
from .robots.bodywork import casings

# Signed axle travel in metres. Loads are separate physical instances.
_CARTON = "large_parcel parcel_robot_lid"
_TRAVEL = {
    "guest_suite": ("Serve breakfast", 0.62, "cup cup_2 butter_waffle berry_tart"),
    "breakfast_buffet": (
        "Approach table",
        0.49,
        "iced_cupcake iced_cupcake_2 chocolate_eclair toast_rack_2",
    ),
    "restaurant_kitchen": ("Leave pass", 0.67, "serving_cloche berry_tart raspberry_mousse"),
    "apartment_entry": ("Deliver parcel", 0.52, _CARTON),
    "reading_room": ("Move forward", 0.48, ""),
    "supermarket_aisle": ("Scan shelves", -1.54, ""),
    "loading_dock": ("Withdraw forks", -0.9, ""),
    "bus_interchange": ("Sweep lane", 2.1, ""),
    "delivery_yard": ("Approach van", -0.42, _CARTON),
    "neighborhood_market": ("Scan aisle", 0.95, ""),
    "freight_terminal": ("Move pallet", 1.45, "stringer_export_pallet_5 banded_freight_crate_5"),
    "clinic_ward": ("Return to counter", -1.39, "instrument_tray_2 pulse_monitor wire_tote_2"),
    "tug_dispatch": ("Tow cart", 1.25, "tow_wagon order_tote order_tote_2"),
}

# Presets use the same joint coordinates as the downloadable rigs.
_PRESETS = {
    "music_studio": (
        ("Hands ready", "ready"),
        ("A5", "melody"),
        ("B2", "reply"),
        ("D3 and C6", "interval"),
        ("Four notes", "chord"),
    ),
    "terrain_lab": (
        ("Tripod A", "tripod_a"),
        ("Tripod B", "tripod_b"),
        ("Clear step", "clear_step"),
        ("Step up", "step_up"),
    ),
    "rov_launch_bay": (("Look up", "look_up"), ("Extend", "extend"), ("Grip weight", "sample")),
    "studio_lounge": (("Inspect", "inspect"), ("Crouch", "crouch")),
    "chilled_aisle": (("Inspect", "inspect"), ("Reach", "reach")),
    "studio_apartment": (("Reach", "reach"), ("Lower torso", "low")),
    "market_checkout": (("Wave", "wave"), ("Look left", "look_left")),
    "pump_room": (("Read gauge", "read_gauge"), ("Pipe scan", "pipe_scan")),
    "electronics_lab": (("Probe board", "probe"), ("Both tools", "paired")),
    "rooftop_inspection": (("Survey", "survey"), ("Inspect", "inspect")),
    "drive_assembly": (("Approach", "reach"), ("Grasp spindle", "grasp")),
    "fixture_station": (("Grasp insert", "center"),),
    "positioning_bench": (("Pinch dowel", "pinch"),),
}

# The held piece follows a tool frame measured at first contact. In
# particular, the suction frames also turn during transfer.
_HANDLING = {
    "turning_cell": (
        "flanged_bronze_bushing",
        "grasp",
        "mount",
        (
            ("Insert", "insert"),
            ("Expand", "grasp"),
            ("Lift", "lift"),
            ("Tilt", "swing"),
            ("Align", "line_up"),
            ("Seat", "seat"),
            ("Clamp", "release"),
        ),
    ),
    "gripper_lab": (
        "grip_coupon",
        "grasp",
        "mount",
        (
            ("Grip block", "grasp"),
            ("Raise", "raise"),
            ("Rotate", "rotate"),
            ("Over nest", "carry"),
            ("Seat block", "seat"),
            ("Release", "release"),
        ),
    ),
    "tomato_greenhouse": (
        "vine_tomato",
        "pick",
        "tool",
        (
            ("Grip tomato", "pick"),
            ("Lift", "lift"),
            ("Over crate", "fold"),
            ("Set down", "place"),
            ("Release", "release"),
        ),
    ),
    "espresso_bar": (
        "cortado_mug",
        "grasp",
        "wrist",
        (
            ("Grasp", "grasp"),
            ("Lift", "lift"),
            ("Carry", "carry"),
            ("Over coaster", "lower"),
            ("Serve", "serve"),
            ("Release", "release"),
        ),
    ),
    "slide_assembly": (
        "limit_switch_module",
        "pick",
        "flange",
        (("Pick", "pick"), ("Lift", "lift")),
    ),
    "inspection_line": (
        "inspection_coupon",
        "pickup",
        "suction",
        (("Pick", "pickup"), ("Lift", "lift")),
    ),
    "machine_shop": (
        "sealed_drive_case",
        "pickup",
        "suction",
        (("Pick", "pickup"), ("Lift", "lift")),
    ),
    "palletizing_cell": (
        "large_parcel",
        "pickup",
        "inner_front_cup",
        (("Pick", "pickup"), ("Turn", "swing"), ("Stack", "stack")),
    ),
    "parts_stockroom": (
        "stock_cartridge",
        "pick",
        "left_contact",
        (("Pick", "pick"), ("Lift", "clear"), ("Retract", "carry")),
    ),
}


def _quadruped_stance(robot, q):
    """Pitch the chassis to plant both pairs of feet when it leans forward."""
    feet = robot.part_poses(q)
    pads = [
        (feet[k], panel)
        for k, panel in sorted(casings(robot.asset.name).items())
        if k.endswith("_foot")
    ]

    def supports(pitch):
        c, s = np.cos(pitch), np.sin(pitch)
        root = frame()
        root[1:3, 1:3] = ((c, -s), (s, c))
        heights = []
        for part, panel in pads:
            # When a foot tilts the contact shifts away from the pad center.
            z = (root @ part)[2]
            extent = abs(z[:3]) @ (np.array(panel.dimensions) / 2 - panel.edge)
            heights.append(z[3] - (extent + panel.edge) / 1000)
        root[2, 3] = -min(heights)
        return root, heights

    lo, hi = -np.pi / 4, np.pi / 4
    for _ in range(36):
        pitch = (lo + hi) / 2
        root, heights = supports(pitch)
        if max(heights) - min(heights) < 1e-9:
            return root
        if heights[0] > heights[-1]:
            lo = pitch
        else:
            hi = pitch
    raise ValueError("This stance cannot be supported by all four paws")


def _members(robot, machine, q):
    links = robot.transforms(q)
    result = {}
    for j in robot.joints:
        if not np.allclose(links[j.name], np.eye(4), atol=1e-10):
            for part in j.members:
                result[f"{machine.name}.{part}"] = links[j.name]
    return result


def _rigged(name, machine):
    robot = load_robot(machine.asset.name)
    carried = _HANDLING.get(name)
    if carried:
        load, start, site, poses = carried
        member = next(s.part for s in robot.asset.sites if s.name == site)
        grip = robot.part_poses(robot.poses[start])[member]
    else:
        poses = _PRESETS[name]
    holding = False
    for title, key in poses:
        q = robot.poses[key]
        result = _members(robot, machine, q)
        if name == "studio_lounge":
            result[machine.name] = _quadruped_stance(robot, q)
        if name == "rooftop_inspection":
            result[machine.name] = frame((0, 0, 1.32 if key == "survey" else 0.69))
        if holding:
            tool = machine.root @ robot.part_poses(q)[member]
            result[load] = tool @ np.linalg.inv(machine.root @ grip)
        if carried and key == start:
            holding = True
        yield title, result


def _drive_snapshot(unit, distance, payload):
    end = drive(unit, *wheel_angles(unit.asset, distance))
    delta = frame(np.subtract(end.center, unit.center))
    return dict.fromkeys((unit.name, *payload), delta)


def _stroke(changes, instance, joint):
    for part in instance.asset.parts:
        if part.link == joint.name:
            changes[f"{instance.name}.{part.name}"] = joint.transform(joint.travel)


def _mug_approach(unit):
    """Inspection poses, ending at the two catalog sites on the mug.

    Each step gives the placement and the displacements of all robot axes.
    This is an asset clearance check. No object is moved with the fingers.
    """
    robot = load_robot(unit.asset.name)
    left, right = wheel_angles(unit.asset, 0.42)
    at_counter = drive(unit, left, right)
    wheels = {"left_wheel": left, "right_wheel": right}
    raised = {**wheels, "torso": 0.188}
    grasp = robot.poses["grasp"]

    def opened(pose):
        return {**wheels, **pose, "finger_joint1": 0.0, "finger_joint2": 0.0}

    return {
        "Parked": (unit, {}),
        "At counter": (at_counter, wheels),
        "Raised": (at_counter, raised),
        "Above mug": (at_counter, opened(robot.poses["lift"])),
        "Aligned": (at_counter, opened(grasp)),
        "Grasp pose": (at_counter, {**wheels, **grasp}),
    }


def _snapshots(name, places):
    if name in APPROACHES:
        changes = {}
        for unit, charger, load in APPROACHES[name]:
            start = places[unit]
            goal = dock_robot(start, places[charger])
            changes.update(
                _drive_snapshot(
                    start, -np.linalg.norm(np.subtract(goal.center, start.center)), load
                )
            )
        yield "Dock both" if len(APPROACHES[name]) > 1 else "Dock", changes
        return

    (machine,) = (p for p in places.values() if p.asset.name in ROBOT_IDS)
    if name in KITCHENS:
        robot = load_robot(machine.asset.name)
        for title, (base, q) in _mug_approach(machine).items():
            if base is machine:
                continue
            changes = _members(robot, machine, q)
            changes[machine.name] = frame(np.subtract(base.center, machine.center))
            yield title, changes
        # Show the installed hardware in the parked layout. Keep each
        # appliance operation independent of the mug approach.
        fridge = places["refrigerator"]
        for title, freezer in (("Open refrigerator", False), ("Open freezer", True)):
            changes = {}
            for joint in fridge.asset.joints:
                if joint.name.startswith("door") != freezer:
                    _stroke(changes, fridge, joint)
            yield title, changes
        changes = {}
        for instance in places.values():
            if instance.asset.name == "cabinet":
                _stroke(changes, instance, instance.asset.joints[0])
        yield "Open cabinets", changes
    elif name in _TRAVEL:
        title, distance, payload = _TRAVEL[name]
        yield title, _drive_snapshot(machine, distance, payload.split())
    elif name == "turning_cell":
        chuck = places["independent_lathe_chuck"]
        for title, changes in _rigged(name, machine):
            if title == "Clamp":
                for joint in chuck.asset.joints:
                    _stroke(changes, chuck, joint)
            yield title, changes
    elif name == "music_studio":
        piano = places["stage_piano"]
        # A note moves both the front and the narrower back of the key.
        struck = {
            "A5": ("a5",),
            "B2": ("b2",),
            "D3 and C6": ("d3", "c6"),
            "Four notes": ("b2", "e3", "a5", "d6"),
        }
        for title, changes in _rigged(name, machine):
            for key in struck.get(title, ()):
                joint = next(j for j in piano.asset.joints if j.name == "key_" + key)
                _stroke(changes, piano, joint)
            yield title, changes
    elif name == "tote_transfer":
        conveyor = places["belt_conveyor"]
        delta = machine.center[1] - conveyor.center[1]
        park = _drive_snapshot(machine, delta, ["line_tote"])
        yield "Align", park
        onto_belt = frame((conveyor.center[0] - machine.center[0], -delta, 0))
        yield "Transfer", {**park, "line_tote": onto_belt}
    else:
        yield from _rigged(name, machine)


def room_poses(name):
    """Return named snapshots of an environment as local 4x4 displacement matrices.

    For every moved instance left-multiply its neutral root by the matrix
    under its name. For each moved member left-multiply its neutral local
    pose by the matrix under `instance.member`. Missing matrices are identity.
    """
    places = {p.name: p for p in place_environment(name)}
    return dict(_snapshots(name, places))
