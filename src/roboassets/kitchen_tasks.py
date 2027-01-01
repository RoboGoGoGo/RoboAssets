"""Contact trials with a servo-driven Cartesian gripper in fixture coordinates."""

from dataclasses import dataclass
from xml.etree import ElementTree as ET

import numpy as np

from .kitchen_design import _case
from .library import load


@dataclass(frozen=True)
class Task:
    title: str
    item: str
    fixture: str
    surface: str
    reverse: bool = False
    close: bool = False


TASKS = {
    "milk": Task("Retrieve milk", "whole_milk", "refrigerator_top_freezer", "shelf_1"),
    "fork": Task("Take a fork from the drawer", "dinner_fork", "drawers", "drawer_2_bottom"),
    "load": Task(
        "Load and close the dishwasher",
        "ramekin",
        "dishwasher",
        "basket_1",
        reverse=True,
        close=True,
    ),
    "oven": Task("Load and close the oven", "ramekin", "oven", "tray_1", reverse=True, close=True),
    "microwave": Task(
        "Load and close the microwave", "ramekin", "microwave", "floor", reverse=True, close=True
    ),
    "unload": Task("Unload the dishwasher", "ramekin", "dishwasher", "basket_1"),
    "breakfast": Task("Serve a bagel", "pbr_bagel", "breakfast", "plate", True),
    "clear": Task("Clear a cup from the table", "tea_cup", "table", "tabletop"),
    "store": Task("Put away a tin", "beans_tin", "cabinet", "shelf_0", True),
}


def _vec(values):
    return " ".join(str(float(x)) for x in values)


def _fixture(fixture):
    return _case(0.61, fixture, "left") if fixture in ("cabinet", "drawers") else load(fixture)


@dataclass(frozen=True)
class _Pinch:
    span: float
    pad: tuple[float, float, float]
    offset: tuple[float, float, float] = (0, 0, 0)
    compression: float = 0.003


def _fork(root, payload, item):
    """Carry on the handle. The wider tines and the curved neck stay clear."""
    from .exchange import mass_properties
    from .grip import ParallelGrip
    from .robot_xml import _convex_contacts, tensor

    origin = item.bounds.mean(axis=0)
    mass, center, inertia = mass_properties(item, item.parts)
    ET.SubElement(
        payload,
        "inertial",
        mass=str(mass),
        pos=_vec(center - origin),
        fullinertia=_vec(tensor(inertia)),
    )
    _convex_contacts(
        item,
        ET.SubElement(root, "asset"),
        payload,
        origin=origin,
        solref=".003 1",
        solimp=".95 .99 .0002",
    )
    grip = ParallelGrip().bind(item)
    offset = np.mean((grip.left, grip.right), axis=0) - origin
    return _Pinch(grip.span, (0.004, 0.012, 0.012), tuple(offset), 0.0012)


def _scene(task):
    root = ET.Element("mujoco")
    ET.SubElement(root, "compiler", angle="radian")
    opt = ET.SubElement(
        root, "option", timestep=".001", integrator="implicitfast", cone="elliptic", impratio="10"
    )
    ET.SubElement(opt, "flag", multiccd="enable")
    world = ET.SubElement(root, "worldbody")
    actuators = ET.SubElement(root, "actuator")

    def box(body, name, center, size, **attrs):
        ET.SubElement(
            body,
            "geom",
            name=name,
            type="box",
            pos=_vec(center),
            size=_vec(np.array(size) / 2),
            **attrs,
        )

    fixture = task.fixture
    drawer = fixture == "drawers"
    joint = None
    if fixture in ("breakfast", "table"):
        top = 0.76
        box(world, "tabletop", (0, 0, top - 0.025), (0.78, 0.62, 0.05))
        if task.surface == "plate":
            ET.SubElement(
                world, "geom", type="cylinder", name="plate", pos="0 -.10 .77", size=".13 .01"
            )
            top += 0.02
    else:
        asset = _fixture(fixture)
        joint = asset.joints[-1 if drawer else 0]
        moving = ET.SubElement(world, "body", name="moving", gravcomp="1")
        ET.SubElement(
            moving,
            "joint",
            name="fixture",
            type="slide" if drawer else "hinge",
            axis=_vec(joint.axis),
            pos=_vec(joint.pivot or (0, 0, 0)),
            damping=str(joint.damping),
            range=_vec((0, joint.travel)),
            frictionloss=str(joint.resistance),
        )
        ET.SubElement(actuators, "position", joint="fixture", kp="500", kv="32")
        for part in asset.parts:
            if not part.collision or len(part.size) != 3:
                continue
            body = moving if part.link == joint.name else world
            box(body, part.name, part.center, part.size, mass=str(part.mass or 0.01))
        support = next(b for b in asset.parts if b.name == task.surface)
        top = support.center[2] + support.size[2] / 2

    # A separate landing surface leaves the door arc and approach clear.
    sink = fixture == "table"
    landing = 0.6944 if sink else 0.9144
    if fixture == "microwave":
        # Both the countertop and the microwave feet share the station origin.
        landing = 0.0
    box(world, "landing", (-0.56, -0.92, landing - 0.025), (0.40, 0.46, 0.05))
    if sink:
        for side in (-1, 1):
            box(
                world,
                "sink" + str(side),
                (-0.56 + 0.20 * side, -0.92, landing + 0.10),
                (0.015, 0.46, 0.20),
            )

    fork = task.item == "dinner_fork"
    item = load(task.item, fidelity="L1" if fork else "L0")
    w, d, h = item.bounds[1] - item.bounds[0]
    near = np.array([0, -0.1, top + h / 2])
    if fixture == "microwave":
        near[:2] = (-0.046, 0)
    far = np.array([-0.56, -0.92, landing + h / 2])
    start, end = (far, near) if task.reverse else (near, far)
    payload = ET.SubElement(world, "body", name="payload", pos=_vec(start))
    ET.SubElement(payload, "freejoint", name="free")
    if fork:
        pinch = _fork(root, payload, item)
    else:
        pinch = _Pinch(w, (0.016, 0.032, min(0.048, h * 0.68)))
        carton = task.item == "whole_milk"
        ET.SubElement(
            payload,
            "geom",
            name="article",
            type="box" if carton else "cylinder",
            size=_vec((w / 2, d / 2, h / 2) if carton else (w / 2, h / 2)),
            mass=str(sum(b.mass for b in item.parts)),
        )
    for side in ("pad_left", "pad_right"):
        pad = ET.SubElement(world, "body", name=side, gravcomp="1")
        for axis, vector in zip("xyz", np.eye(3), strict=True):
            name = side + axis
            ET.SubElement(pad, "joint", type="slide", name=name, axis=_vec(vector))
            ET.SubElement(
                actuators, "position", joint=name, kp="12000", kv="65", forcerange="-70 70"
            )
        box(
            pad,
            side,
            (0, 0, 0),
            pinch.pad,
            mass=".10",
            condim="4",
            friction=".8 .002 .0001" if fork else "1.6 .006 .001",
            solref=".003 1",
        )
    return ET.tostring(root, encoding="unicode"), joint, start, end, pinch, h


def trial(key, *, grip=True):
    import mujoco as mj

    task = TASKS[key]
    xml, joint, start, end, pinch, _ = _scene(task)
    model = mj.MjModel.from_xml_string(xml)
    data = mj.MjData(model)
    drawer = task.fixture == "drawers"
    if drawer:
        start[1] -= joint.travel
    open_width = pinch.span + 0.04
    hold = pinch.span - pinch.compression if grip else open_width

    def target(point, width):
        center = point + pinch.offset
        delta = np.array([(width + pinch.pad[0]) / 2, 0, 0])
        return np.r_[center - delta, center + delta]

    high = max(start[2], end[2]) + 0.16
    above = np.array([0, -0.92, high])
    waiting = np.array([-0.56, -0.92, high])
    data.ctrl[-6:] = target(waiting, open_width)
    data.qpos[-6:] = data.ctrl[-6:]
    frames = []
    payload = data.body("payload")
    peak = start[2]
    held = 0
    collision = set()
    articles = set(np.flatnonzero(model.geom_bodyid == model.body("payload").id))
    pads = {model.geom(n).id for n in ("pad_left", "pad_right")}

    def move(label, p, width, steps, *, closing=False):
        nonlocal peak, held
        goal = target(p, width)
        before = data.ctrl.copy()
        after = before.copy()
        if joint:
            after[0] = 0 if closing else joint.travel
        after[-6:] = goal
        for i in range(steps):
            t = (i + 1) / steps
            data.ctrl[:] = before + (after - before) * (t * t * (3 - 2 * t))
            mj.mj_step(model, data)
            if i % 10:
                continue
            contacts = set()
            for a, b in data.contact.geom:
                if a in articles:
                    contacts.add(b)
                elif b in articles:
                    contacts.add(a)
                elif a in pads or b in pads:
                    collision.add((model.geom(a).name, model.geom(b).name))
            if closing:
                for other in contacts:
                    if model.geom_bodyid[other] == model.body("moving").id:
                        collision.add(("article", model.geom(other).name))
            both = pads <= contacts
            peak = max(peak, payload.xpos[2])
            if both and payload.xpos[2] > start[2] + 0.02:
                held += 1
            if i % 40 == 0:
                frames.append(
                    [
                        label,
                        *np.round(
                            np.r_[
                                data.time,
                                data.qpos[0] if joint else 0,
                                payload.xpos,
                                payload.xquat,
                                data.qpos[-6:],
                            ],
                            5,
                        ).tolist(),
                        both,
                    ]
                )

    move("Open" if joint else "Settle", waiting, open_width, 1400 if joint else 320)

    def waypoints(point, on_landing):
        if on_landing or drawer or task.fixture in ("table", "breakfast"):
            return [np.array([*point[:2], high])]
        raised = point + [0, 0, 0.038 if task.fixture != "dishwasher" else 0.112]
        return [above, np.array([0, -0.92, raised[2]]), raised]

    approach = waypoints(start, task.reverse)
    transfer = waypoints(end, not task.reverse)
    for pt in approach:
        move("Approach", pt, open_width, 880)
    move("Align", start, open_width, 680)
    move("Grip", start, hold, 320)
    for pt in reversed(approach):
        move("Lift", pt, hold, 840)
    for pt in transfer:
        move("Transfer", pt, hold, 960)
    move("Lower", end, hold, 880)
    move("Release", end, open_width, 320)
    travel = float(data.qpos[0] / joint.travel) if joint else None
    if task.close:
        for pt in reversed(transfer):
            move("Withdraw", pt, open_width, 720)
        move("Clear door", waiting, open_width, 800)
        move("Close", waiting, open_width, 1400, closing=True)
        move("Rest", waiting, open_width, 480, closing=True)
    else:
        move("Withdraw", transfer[-1], open_width, 720)
        move("Rest", transfer[-1], open_width, 480)
    final_gap = abs(float(data.qpos[0])) if task.close else None
    error = float(np.linalg.norm(payload.xpos - end))
    support = model.geom(task.surface if task.reverse else "landing").id
    settled = (
        any(support in pair and articles.intersection(pair) for pair in data.contact.geom)
        and np.linalg.norm(data.joint("free").qvel) < 0.02
    )
    success = bool(
        settled
        and error < 0.01
        and held >= 10
        and not collision
        and (travel is None or travel > 0.97)
        and (final_gap is None or final_gap < 0.01)
    )
    return {
        "title": task.title,
        "success": success,
        "lift": round(float(peak - start[2]), 4),
        "error": round(error, 5),
        "held": held * 0.01,
        "travel": travel,
        "door_angle_at_rest": final_gap,
        "settled": bool(settled),
        "collision": sorted(collision),
        "frames": frames,
    }
