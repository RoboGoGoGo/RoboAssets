"""Portable RoboPhysics rigs made from catalog robots. All lengths in metres."""

import hashlib
import json
from math import cos, pi, sin
from xml.etree import ElementTree as ET

import numpy as np

from .robots import load_robot

ROBOTS = {
    "team_push": ("robot_dog", None, None),
    "panda_reach": ("panda_arm", "lift", "carry"),
    "scara_transfer": ("scara_pick_robot", "pick", "transfer"),
}


def push_equipment():
    """One rigid cargo box, two padded robot mounts and a marked test lane."""
    size = [1.16, 0.34, 0.48]
    crate = [["INK", [0, 0, 0], size, 0.009, 0]]
    for x in (-0.47, 0.47):
        crate.append(["BRASS", [x, 0, 0], [0.042, 0.343, 0.483], 0.002, 0])
    for x in (-0.30, 0.0, 0.30):
        for side in (-1, 1):
            crate.append(
                ["IVORY", [x + side * 0.036, 0, 0.241], [0.018, 0.119, 0.002], 0, -side * 0.7]
            )
    lane = [
        ["ground", "BLACK", [0, 0, -0.035], [40, 40, 0.05], 0],
        ["platform", "MAT", [0, -0.38, -0.012], [2.5, 2.8, 0.024], 0.003],
    ]
    for i in range(-2, 13):
        for x in (-0.94, 0.94):
            lane.append(
                [
                    "distance marks",
                    "ORANGE" if i == 8 else "IVORY",
                    [x, -0.03 - i * 0.10, 0.0002],
                    [0.18 if i == 8 else 0.08, 0.011, 0.0004],
                    0,
                ]
            )
    for x in (-0.78, 0.78):
        lane.append(["sidelines", "IVORY", [x, -0.38, 0.0002], [0.009, 2.68, 0.0004], 0])
    return {
        "mass": 3.0,
        "size": size,
        "friction": 0.07,
        "center": [0, -0.53, 0.24],
        "mounts": {"left": [-0.28, 0, 0], "right": [0.28, 0, 0]},
        "bumper_radius": 0.04,
        "bumpers": [[x, -0.286, 0.432] for x in (-0.055, 0, 0.055)],
        "crate": crate,
        "lane": lane,
    }


def _rotation(rpy):
    x, y, z = rpy
    return (
        np.array([[cos(z), -sin(z), 0], [sin(z), cos(z), 0], [0, 0, 1]])
        @ np.array([[cos(y), 0, sin(y)], [0, 1, 0], [-sin(y), 0, cos(y)]])
        @ np.array([[1, 0, 0], [0, cos(x), -sin(x)], [0, sin(x), cos(x)]])
    )


def _surface(shape):
    if shape.tag == "box":
        xyz = np.asarray(
            [[x, y, z] for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        )
        xyz = xyz * np.fromstring(shape.get("size"), sep=" ") / 2
        faces = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
        n = 4
    else:
        r = float(shape.get("radius"))
        n = 16
        if shape.tag == "cylinder":
            h = float(shape.get("length")) / 2
            rings = [(r, -h), (r, h)]
        elif shape.tag == "sphere":
            rings = [(r * cos(i * pi / 8), r * sin(i * pi / 8)) for i in range(-4, 5)]
        else:
            raise ValueError(shape.tag)
        xyz = np.array(
            [
                [a * cos(2 * pi * j / n), a * sin(2 * pi * j / n), z]
                for a, z in rings
                for j in range(n)
            ]
        )
        faces = []
        if shape.tag == "cylinder":
            for j in range(1, n - 1):
                faces.extend([(0, j + 1, j), (n, n + j, n + j + 1)])
    for i in range(len(xyz) - n):
        j = i + 1 if (i + 1) % n else i + 1 - n
        if shape.tag != "sphere" or i >= n:
            faces.append((i, j, j + n))
        if shape.tag != "sphere" or i < len(xyz) - 2 * n:
            faces.append((i, j + n, i + n))
    return xyz, faces


def _contact(link, center, radius, name):
    collision = ET.SubElement(link, "collision", name=name)
    ET.SubElement(collision, "origin", xyz=" ".join(map(str, center)))
    ET.SubElement(ET.SubElement(collision, "geometry"), "sphere", radius=str(radius))


def _dog_contacts(link):
    # The walking benchmark uses rounded guards at the existing member centers.
    guards = {"_foot": 0.019, "_knee_0": 0.03, "_knee_3": 0.016, "_hip_4": 0.021}
    for c in link.findall("collision"):
        radius = next((r for key, r in guards.items() if c.get("name").endswith(key)), None)
        if radius is None:
            link.remove(c)
        else:
            c.find("geometry").clear()
            ET.SubElement(c.find("geometry"), "sphere", radius=str(radius))
    if link.get("name") == "base":
        for i, y in enumerate((-0.18, 0, 0.20)):
            _contact(link, [0, y, 0.444], 0.085, f"belly_{i}")


def build(name, meshes):
    """Group the robot's URDF visuals by rigid link and finish for Studio."""
    robot, start, end = ROBOTS[name]
    rig = load_robot(robot)
    xml = ET.fromstring(rig.urdf())
    groups = {}

    def add(link, color, shape, position, angles):
        xyz, faces = _surface(shape)
        row = groups.setdefault((link, color), {"xyz": [], "faces": []})
        offset = len(row["xyz"])
        row["faces"].extend((np.array(faces) + offset).tolist())
        row["xyz"].extend((xyz @ _rotation(angles).T + position).round(8).tolist())

    for link in xml.findall("link"):
        for v in link.findall("visual"):
            rgb = np.fromstring(v.find("material/color").get("rgba"), sep=" ")[:3]
            origin = v.find("origin")
            add(
                link.get("name"),
                "#%02x%02x%02x" % tuple(np.rint(255 * rgb).astype(int)),
                v.find("geometry")[0],
                np.fromstring(origin.get("xyz"), sep=" "),
                np.fromstring(origin.get("rpy"), sep=" "),
            )
            link.remove(v)
        if name == "team_push":
            _dog_contacts(link)
        else:
            for c in link.findall("collision"):
                link.remove(c)
    result = {"robot": robot, "parts": []}
    if name == "team_push":
        equipment = result["equipment"] = push_equipment()
        base = xml.find("link[@name='base']")
        for i, center in enumerate(equipment["bumpers"]):
            radius = equipment["bumper_radius"]
            _contact(base, center, radius, f"bumper_{i}")
            add("base", "#222528", ET.Element("sphere", radius=str(radius)), center, (0, 0, 0))
        colors = {"INK": "#13464d", "BRASS": "#d5994f", "IVORY": "#e1dbcf"}
        for material, center, size, _, angle in equipment["crate"]:
            add(
                "crate",
                colors[material],
                ET.Element("box", size=" ".join(map(str, size))),
                center,
                (0, 0, angle),
            )
    else:
        result.update(start=rig.poses[start], target=rig.poses[end])
    result["urdf"] = ET.tostring(xml, encoding="unicode")
    for (link, color), data in groups.items():
        key = hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()[:16]
        meshes[key] = data
        for owner in ["left.", "right."] if name == "team_push" and link != "crate" else [""]:
            result["parts"].append(
                {"name": owner + link + color, "link": owner + link, "mesh": key, "color": color}
            )
    return result
