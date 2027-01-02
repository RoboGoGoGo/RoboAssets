"""Rigid-body interchange. All internal poses and offsets are in asset coordinates."""

from math import pi
from xml.etree import ElementTree as ET

import numpy as np

from .exchange import links, mass_properties, parent_link, portable_shapes, primitive
from .solids import body_frame
from .surfaces import revolved

node = ET.SubElement
_ROT = {"x": (0, pi / 2, 0), "y": (-pi / 2, 0, 0), "z": (0, 0, 0)}
_INERTIA = ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")


def vec(values):
    return " ".join(f"{x:.12g}" for x in values)


def tensor(matrix):
    return [matrix[i, j] for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))]


def _rgba(p):
    return vec([*(np.array(p.finish.rgb) / 255), 1])


def _convex_contacts(asset, meshes, body, *, origin=None, **attrs):
    """Write the native collision pieces relative to the chosen body origin."""
    _, solid = body_frame(asset)
    friction = next(p.friction for p in asset.parts if p.collision)
    center = solid.center if origin is None else solid.center - origin
    for i, (vertices, *_) in enumerate(solid.parts):
        name = f"convex_{i}"
        node(meshes, "mesh", name=name, vertex=vec((vertices @ solid.axes.T + center).ravel()))
        node(
            body,
            "geom",
            type="mesh",
            mesh=name,
            group="3",
            rgba="0 0 0 0",
            friction=vec((friction, 0.005, 0.0001)),
            **attrs,
        )


def _tool_contacts(asset, root, contacts):
    """Apply the same convex patches as the free L1 model to the moving links."""
    from itertools import combinations

    from .collection import infuser, koncis_press, oxo_press
    from .collection.tongs import TONGS

    tongs = asset.behavior == "locking_tongs"
    garlic = asset.behavior == "garlic_press"
    if tongs:
        tool = TONGS[asset.name]
    elif garlic:
        tool = koncis_press
    elif asset.name == oxo_press.OXO:
        tool = oxo_press
    else:
        tool = infuser
    world = root.find("worldbody")
    meshes = root.find("asset")
    bodies = {b.get("name"): b for b in world.findall("body")}
    if tool is infuser:
        for name, other in combinations((k for k in bodies if k != "fixed"), 2):
            node(contacts, "exclude", body1=name, body2=other)
    for i, (patch, member) in enumerate(tool.blocks()):
        body = bodies[asset.parts[member].link]
        friction = ".55 .005 .0001"
        if tool is oxo_press:
            friction = ".88 .001 .0001" if member < 2 else ".4 .001 .0001"
        if tongs:
            friction = {"comfort_black": ".88 .001 .0001", "black": ".55 .001 .0001"}.get(
                tool.COATS[member], ".34 .001 .0001"
            )
        key = f"convex_{i}"
        node(meshes, "mesh", name=key, vertex=vec((patch * 0.001).ravel()))
        node(
            body,
            "geom",
            type="mesh",
            mesh=key,
            group="3",
            rgba="0 0 0 0",
            friction=friction,
            **({"solref": ".0007 1", "solimp": ".998 .9999 .0001"} if tongs else {}),
        )
    for body in bodies.values():
        j = body.find("joint")
        if j is not None:
            j.set("solreflimit", ".0007 1")
            j.set("solimplimit", ".998 .9999 .0001")
    if garlic:
        # The piston turns on the *moving* pin. Use the real relative
        # angle in MJCF. The guided native drive is not a fixed gear ratio.
        world.remove(bodies["piston"])
        bodies["lever"].append(bodies["piston"])
        return
    if tool is not infuser:
        return
    pins = node(root, "equality")
    for sign, side in ((-1, "left"), (1, "right")):
        arm = side + "_arm"
        world.remove(bodies[arm])
        bodies["coil"].append(bodies[arm])
        node(
            pins,
            "connect",
            body1=side,
            body2=arm,
            anchor=vec(infuser.place([sign * infuser.PIN_X, infuser.PIN_Y, 0]) * 0.001),
            solref=".0007 1",
            solimp=".998 .9999 .0001",
        )


def _mjcf(a):
    from . import flatware
    from .collection import tool_contact

    tool_hulls = a.behavior in ("infuser", "locking_tongs", "garlic_press") or (
        a.name == tool_contact.OXO_PRESS and bool(a.joints) and tool_contact.scale(a) is not None
    )
    stamped = flatware.shells(a) if a.name in flatware.PRESSED else {}
    if a.name in tool_contact.TOOLS:
        stamped = tool_contact.shells(a)
    root = ET.Element("mujoco", model=a.name)
    node(root, "compiler", angle="radian", inertiafromgeom="false")
    meshes = node(root, "asset")
    world = node(root, "worldbody")
    for link, j, parts in links(a):
        body = node(world, "body", name=link)
        if link != "fixed":
            mass, center, inertia = mass_properties(a, parts)
            node(
                body, "inertial", mass=str(mass), pos=vec(center), fullinertia=vec(tensor(inertia))
            )
        if j:
            node(
                body,
                "joint",
                name=j.name,
                type="hinge" if j.pivot else "slide",
                axis=vec(j.axis),
                pos=vec(j.pivot or (0, 0, 0)),
                limited="true",
                range=vec((0, j.travel)),
                damping=str(j.damping + (j.spring.damping if j.spring else 0.0)),
                frictionloss=str(j.resistance),
                **(
                    {"solreflimit": ".004 1", "solimplimit": ".99 .999 .0001"}
                    if a.behavior in ("ejector", "swivel", "rolling_wheel")
                    else {}
                ),
                **(
                    {"stiffness": str(j.spring.stiffness), "springref": str(j.spring.rest)}
                    if j.spring
                    else {}
                ),
            )
        elif a.movable:
            node(body, "freejoint", name="free")
        precise = a.movable and (a.compound or a.radial)
        for p in parts:
            for collision in (False, True):
                if (collision and (precise or not p.collision or tool_hulls)) or (
                    not collision and not p.visible
                ):
                    continue
                kind, size, axis = primitive(p, collision, behavior=a.behavior)
                attrs = (
                    {"rgba": "0 0 0 0", "friction": vec((p.friction, 0.005, 0.0001)), "group": "3"}
                    if collision
                    else {"rgba": _rgba(p), "contype": "0", "conaffinity": "0", "group": "2"}
                )
                if (p.profile or a.specimen or p.name in stamped) and not collision:
                    if p.name in stamped:
                        vertices, faces, normals, _ = stamped[p.name]
                    elif a.specimen:
                        from .fruit_surface import surface

                        vertices, faces, normals, *_ = surface(a.specimen, p, coarse=True)
                    else:
                        vertices, faces, normals = revolved(p.profile)
                    name = "surface_" + p.name
                    node(
                        meshes,
                        "mesh",
                        name=name,
                        vertex=vec(vertices.ravel()),
                        face=vec(faces.ravel()),
                        **({"normal": vec(normals.ravel())} if normals is not None else {}),
                    )
                    node(body, "geom", type="mesh", mesh=name, pos=vec(p.center), **attrs)
                    continue
                dims = (
                    p.half
                    if kind == "box"
                    else (size[0], size[1] / 2)
                    if kind == "cylinder"
                    else size
                )
                node(
                    body,
                    "geom",
                    type=kind,
                    pos=vec(p.center),
                    size=vec(dims),
                    euler=vec(_ROT[axis]),
                    **attrs,
                )
        if precise:
            _convex_contacts(a, meshes, body)
        for site in a.sites:
            p = next((p for p in parts if p.name == site.part), None)
            if p:
                node(
                    body,
                    "site",
                    name=site.name,
                    pos=vec(p.center + p.half * site.offset),
                    size=".002",
                    rgba="0 0 0 0",
                )
    if a.joints:
        # Native drives already constrain their own guide surfaces. Prevent
        # artificial friction against the welded backing while retaining loads.
        contacts = node(root, "contact")
        for j in a.joints:
            node(contacts, "exclude", body1="fixed", body2=j.name)
        if tool_hulls:
            _tool_contacts(a, root, contacts)
    if a.behavior == "paired":
        driver, follower = a.joints
        node(
            node(root, "equality"),
            "joint",
            joint1=follower.name,
            joint2=driver.name,
            polycoef=vec((0, follower.travel / driver.travel, 0, 0, 0)),
        )
    if a.joints:
        actuators = node(root, "actuator")
        for j in a.joints:
            node(actuators, "motor", name="drive_" + j.name, joint=j.name)
    return root


def _text(parent, tag, value):
    node(parent, tag).text = str(value)


def _pose(parent, pos, sdf, axis="z", angles=None):
    rotation = angles or _ROT[axis]
    if sdf:
        _text(parent, "pose", vec((*pos, *rotation)))
    else:
        node(parent, "origin", xyz=vec(pos), rpy=vec(rotation))


def _shape(parent, part, collision, offset, sdf, geometry, angles):
    kind, size, axis = geometry
    _pose(parent, part.center - offset, sdf, axis, angles)
    container = node(parent, "geometry")
    if kind == "box":
        args = {"size": vec(size)}
    else:
        args = {"radius": str(size[0])}
        if kind == "cylinder":
            args["length"] = str(size[1])
    if sdf:
        shape = node(container, kind)
        for k, v in args.items():
            _text(shape, k, v)
        if collision:
            ode = node(node(node(parent, "surface"), "friction"), "ode")
            for field in ("mu", "mu2"):
                _text(ode, field, part.friction)
        else:
            _text(node(parent, "material"), "diffuse", _rgba(part))
    else:
        node(container, kind, **args)
        if not collision:
            node(node(parent, "material", name="finish_" + part.name), "color", rgba=_rgba(part))


def _robot(a, sdf):
    if sdf:
        root = ET.Element("sdf", version="1.9")
        model = node(root, "model", name=a.name)
        if not a.movable:
            if a.joints:
                mount = node(model, "joint", name="mount_to_world", type="fixed")
                _text(mount, "parent", "world")
                _text(mount, "child", "fixed")
            else:
                _text(model, "static", "true")
    else:
        model = root = ET.Element("robot", name=a.name)
    for key, j, parts in links(a):
        offset = np.array(j.pivot if j and j.pivot else (0.0, 0.0, 0.0))
        link = node(model, "link", name=key)
        if sdf:
            _pose(link, offset, True)
        if key != "fixed":
            mass, center, inertia = mass_properties(a, parts)
            inertial = node(link, "inertial")
            _pose(inertial, center - offset, sdf)
            fields = {k: str(v) for k, v in zip(_INERTIA, tensor(inertia), strict=True)}
            if sdf:
                _text(inertial, "mass", mass)
                data = node(inertial, "inertia")
                for k, v in fields.items():
                    _text(data, k, v)
            else:
                node(inertial, "mass", value=str(mass))
                node(inertial, "inertia", **fields)
        for part, collision, geometry, angles in portable_shapes(a, parts):
            tag = "collision" if collision else "visual"
            name = ("collision_" if collision else "") + part.name
            _shape(node(link, tag, name=name), part, collision, offset, sdf, geometry, angles)
        if j:
            joint = node(
                model,
                "joint",
                name="joint_" + key if sdf else key,
                type="revolute" if j.pivot else "prismatic",
            )
            if sdf:
                _text(joint, "parent", parent_link(a, key))
                _text(joint, "child", key)
                axis = node(joint, "axis")
                _text(axis, "xyz", vec(j.axis))
                limit = node(axis, "limit")
                _text(limit, "lower", 0)
                _text(limit, "upper", j.travel)
                dynamics = node(axis, "dynamics")
                _text(dynamics, "damping", j.damping)
                _text(dynamics, "friction", j.resistance)
            else:
                node(joint, "parent", link=parent_link(a, key))
                node(joint, "child", link=key)
                _pose(joint, offset, False)
                node(joint, "axis", xyz=vec(j.axis))
                node(joint, "limit", lower="0", upper=str(j.travel), effort="100", velocity="5")
                node(joint, "dynamics", damping=str(j.damping), friction=str(j.resistance))
    return root


def serialize(model, kind):
    tree = _mjcf(model) if kind == "mjcf" else _robot(model, kind == "sdf")
    ET.indent(tree)
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True)
