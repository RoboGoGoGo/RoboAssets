"""Guided straight and transverse peelers with a pre-cut strip. No fracture model."""

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection import green_peeler as compact
from roboassets.collection import peeler as straight
from roboassets.collection import swivel_peeler as backed
from roboassets.collection import vardefull as offset_frame
from roboassets.collection import y_peeler as cross
from roboassets.exchange import _glb
from roboassets.ggg import dumps

STUDIO = Path(__file__).resolve().parents[1] / "studio"

DT = 0.0001
WIDTH = 0.011
PITCH = 0.00125
LINKS = 32
STROKE = 0.033
TIP = 0.00020
OFFSET = 0.00299
SWIVEL = 0.2
BEND = 0.0005
ADD = ET.SubElement


@dataclass(frozen=True)
class Guide:
    name: str
    kind: str
    specimen: str
    radius: float
    x: float
    crown: float
    pivot: tuple
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    offset: float = OFFSET

    @property
    def center(self):
        return [self.x, 0, self.crown - self.radius]

    @property
    def start(self):
        return -0.020 / self.radius

    def arc(self, height):
        return 2 * math.atan2(0.5 * PITCH, self.radius + height / 2 + 0.00001)

    def lips(self):
        """Exact central contact surfaces on both sides of the slot."""
        if self.name in (cross.OXO, compact.UPPFYLLD):
            tool = cross if self.name == cross.OXO else compact
            for quad in tool._blade(False):
                if quad[..., 0].min() < 0 < quad[..., 0].max():
                    yield (quad.reshape(-1, 3) - tool.ROOT) * 0.001
        elif self.name in (backed.OXO, offset_frame.VARDEFULL):
            tool = backed if self.name == backed.OXO else offset_frame
            mid = tool.PIVOT[1]
            for quad in tool._blade(False):
                if quad[..., 1].min() < mid < quad[..., 1].max():
                    yield (quad.reshape(-1, 3) - tool.ROOT) * 0.001
        else:
            for quad in straight._blade(False):
                if quad[..., 1].min() < straight.BLADE_CENTER < quad[..., 1].max():
                    yield (quad.reshape(-1, 3) - straight.ROOT) * 0.001


POTATO = Guide(
    straight.VARDAGEN,
    "potato",
    "russet_burbank",
    0.115,
    -0.007,
    0.0583,
    tuple((np.array([0, straight.BLADE_CENTER, 0]) - straight.ROOT) * 0.001),
)
CUCUMBER = Guide(
    cross.OXO,
    "cucumber",
    "telegraph",
    0.205,
    -0.002,
    0.042,
    tuple((cross.PIVOT - cross.ROOT) * 0.001),
    -math.pi / 2,
    float(cross.PITCH),
)

CARROT = Guide(
    backed.OXO,
    "carrot",
    "bolero",
    0.234,
    0.036,
    0.029,
    tuple((backed.PIVOT - backed.ROOT) * 0.001),
    pitch=float(backed.PITCH),
    roll=math.pi,
)

SWEET_POTATO = Guide(
    offset_frame.VARDEFULL,
    "sweet_potato",
    "covington",
    0.159,
    -0.004,
    0.069,
    tuple((offset_frame.PIVOT - offset_frame.ROOT) * 0.001),
    pitch=float(offset_frame.PITCH),
    roll=-math.pi / 2,
)

CHANTENAY = Guide(
    compact.UPPFYLLD,
    "carrot",
    "royal_chantenay",
    0.179,
    0.016,
    0.037,
    tuple((compact.PIVOT - compact.ROOT) * 0.001),
    -math.pi / 2,
    float(compact.PITCH),
    offset=0.003085,
)


def vec(values):
    return " ".join(f"{x:.12g}" for x in values)


def circle(a, r):
    return np.array([r * math.sin(a), 0, r * math.cos(a)])


def fixture(
    thickness_mm=0.70,
    friction=0.17,
    limit=2.0,
    stiffness=0.004,
    tilt=SWIVEL,
    offset=None,
    *,
    guide=POTATO,
):
    """Complete MJCF of one guided draw. Only the separated strip deforms."""
    if offset is None:
        offset = guide.offset
    if not 0.45 <= thickness_mm <= 0.75 or not 0 < friction <= 1:
        raise ValueError("Expected a 0.45–0.75 mm strip and friction in (0, 1]")
    if not 0 < limit <= 2 or not 0.001 <= stiffness <= 0.018:
        raise ValueError("Check drive limit in N and fixture stiffness in Nm/rad")
    height = thickness_mm * 0.001
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "swivel.xml"
        ra.export(ra.load(guide.name, fidelity="L2"), path)
        root = ET.parse(path).getroot()
    root.find("compiler").set("inertiafromgeom", "auto")
    ADD(root, "option", integrator="implicitfast", timestep=str(DT), impratio="10", cone="elliptic")
    world = root.find("worldbody")
    handle, blade = world.findall("body")
    world.remove(blade)
    # An external guide follows the produce. The spring loading the blade
    # belongs to the test fixture, not the free model of the peeler.
    bend = guide.arc(height)
    entry = guide.start + LINKS * bend - 0.001 / guide.radius
    radius = guide.radius + offset
    center = np.array(guide.center)
    pivot = np.array(guide.pivot)
    # Yaw maps the tool's pull direction to world -X. Keep the blade pivot
    # on the same arc for the side grip and the trailing handle of the Y peeler.
    axis = np.array([-1, 0, 0]) if guide.yaw else np.array([0, 1, 0])
    px, py, pz = pivot
    # The grip turns around its length to put a top or side edge on
    # the produce. Transform the guide radius back into handle axes too.
    if guide.yaw:
        px, py = py, -px
    roll = guide.roll
    c, s = round(math.cos(roll), 14), round(math.sin(roll), 14)
    px, pz = c * px + s * pz, c * pz - s * px
    base = circle(entry, pz) + np.array([px * math.cos(entry), py, -px * math.sin(entry)])
    handle.set("pos", vec(center + circle(entry, radius) - base))
    handle.set("euler", vec([0, entry + roll, guide.yaw]))
    handle.set("gravcomp", "1")
    blade.set("gravcomp", "1")
    ADD(
        handle,
        "joint",
        name="draw",
        type="hinge",
        axis=vec(-axis),
        pos=vec(pivot - [-s * radius, 0, c * radius]),
        damping=".003",
        limited="true",
        range=vec([0, STROKE / guide.radius]),
        solreflimit=".001 1",
    )
    ADD(handle, "joint", name="level", type="hinge", axis=vec(axis), pos=vec(pivot))
    eq = ADD(root, "equality")
    ADD(
        eq,
        "joint",
        joint1="level",
        joint2="draw",
        polycoef=vec([guide.pitch - entry, 1, 0, 0, 0]),
        solref=".0006 1",
        solimp=".999 .9999 .00001",
    )
    if guide.name == cross.OXO:
        ADD(
            handle,
            "inertial",
            mass=".06096",
            pos="-.0035 -.008 .0117",
            diaginertia=".000060 .000010 .000068",
        )
    elif guide.name == compact.UPPFYLLD:
        ADD(
            handle,
            "inertial",
            mass=".02786",
            pos="0 -.00085 .00710",
            diaginertia=".00002614 .00000395 .00002922",
        )
    elif guide.name == backed.OXO:
        ADD(
            handle,
            "inertial",
            mass=".07904",
            pos="0 -.028 .01235",
            diaginertia=".000135 .000008 .000139",
        )
    elif guide.name == offset_frame.VARDEFULL:
        ADD(
            handle,
            "inertial",
            mass=".045526",
            pos=".0025 -.015 .010",
            diaginertia=".000068 .000003 .000070",
        )
    else:
        ADD(
            handle,
            "inertial",
            mass=".014",
            pos="0 -.035 .00845",
            diaginertia=".000012 .000002 .000013",
        )
    handle.append(blade)
    ADD(root, "tendon")
    # A torsion fixture on the arbor encourages the lip to follow the surface.
    elastic = ADD(
        root.find("tendon"),
        "fixed",
        name="pressure",
        stiffness=str(stiffness),
        springlength=str(tilt + guide.pitch),
        damping=".00007",
    )
    ADD(elastic, "joint", joint="level", coef="1")
    ADD(elastic, "joint", joint="swivel", coef="1")
    for part in (handle, blade):
        for g in part.findall("geom"):
            if g.get("group") == "3":
                part.remove(g)
    for i, pts in enumerate(guide.lips()):
        key = f"lip{i}"
        ADD(root.find("asset"), "mesh", name=key, vertex=vec(pts.ravel()))
        ADD(
            blade,
            "geom",
            type="mesh",
            mesh=key,
            name=key,
            group="3",
            rgba="0 0 0 0",
            contype="4",
            conaffinity="0",
        )
    act = root.find("actuator")
    act.clear()
    ADD(
        act,
        "position",
        name="guide",
        joint="draw",
        kp=str(18000 * guide.radius**2),
        kv=str(75 * guide.radius**2),
        forcelimited="true",
        forcerange=vec([-limit * guide.radius, limit * guide.radius]),
    )
    pts = np.array(
        [
            circle(guide.start + i * bend, r) + [0, y, 0]
            for y in (-0.007, 0.007)
            for i in range(-2, LINKS + 3)
            for r in (guide.radius, guide.radius - 0.006)
        ]
    )
    ADD(root.find("asset"), "mesh", name="track", vertex=vec(pts.ravel()))
    ADD(
        world,
        "geom",
        type="mesh",
        mesh="track",
        name="surface",
        pos=vec(center),
        contype="1",
        conaffinity="4",
        priority="1",
        solref=".0005 1",
        solimp=".98 .99 .00005",
        friction=".17 .0001 .00005",
    )
    parent = world
    for i in range(LINKS):
        a = guide.start + 0.5 * bend
        origin = (
            center
            + circle(a, guide.radius + height * 0.5 + 0.00001)
            + np.array([-0.5 * PITCH * math.cos(a), 0, 0.5 * PITCH * math.sin(a)])
        )
        body = ADD(
            parent,
            "body",
            name=f"skin{i}",
            pos=vec(origin if i == 0 else [PITCH, 0, 0]),
            euler=vec([0, a if i == 0 else bend, 0]),
        )
        if i > 0:
            ADD(
                body,
                "joint",
                name=f"bend{i}",
                type="hinge",
                axis="0 1 0",
                stiffness=str(BEND),
                damping=".00000035",
                springref=str(-TIP / (3 * PITCH) if i == LINKS - 3 else 0),
            )
        ADD(
            body,
            "geom",
            name=f"piece{i}",
            type="box",
            pos=vec([0.5 * PITCH, 0, 0]),
            size=vec([0.498 * PITCH, WIDTH / 2, height / 2]),
            density="1050",
            priority="2",
            contype="2",
            conaffinity="5",
            friction=vec([friction, 0.0002, 0.0001]),
            solimp=".98 .99 .00005",
            solref=".0005 1",
        )
        parent = body
    return ET.tostring(root, encoding="unicode")


def simulate(
    thickness_mm=0.70,
    friction=0.17,
    limit=2.0,
    stiffness=0.004,
    tilt=SWIVEL,
    offset=None,
    *,
    guide=POTATO,
):
    """Measure draw, tool force, swivel, tip rise and link angles every 10 ms."""
    import mujoco as mj

    if offset is None:
        offset = guide.offset
    m = mj.MjModel.from_xml_string(
        fixture(thickness_mm, friction, limit, stiffness, tilt, offset, guide=guide)
    )
    d = mj.MjData(m)
    d.qpos[1] = m.eq_data[0, 0]
    d.qpos[2] = tilt + guide.pitch - d.qpos[1]
    d.qpos[LINKS - 1] = -TIP / (3 * PITCH)
    tip = m.geom(f"piece{LINKS - 1}").id
    samples = []
    low = peak = rise = 0.0
    for i in range(round(0.86 / DT) + 1):
        t = i * DT
        u = min(1.0, max(0.0, (t - 0.10) / 0.65))
        d.ctrl[0] = STROKE / guide.radius * 0.5 * (1 - math.cos(math.pi * u))
        mj.mj_step1(m, d)
        if i == 0 and min(d.contact.dist, default=0) < -1e-8:
            raise ValueError("Strip starts in contact")
        low = min(low, min(d.contact.dist, default=0.0))
        x, _, z = d.geom_xpos[tip]
        h = math.hypot(x - guide.x, z - guide.center[2]) - guide.radius - thickness_mm * 0.0005
        rise = max(rise, h)
        if i % round(0.01 / DT) == 0:
            q = d.qpos.copy()
        mj.mj_step2(m, d)
        force = float(d.actuator_force[0] / guide.radius)
        peak = max(peak, abs(force))
        if i % round(0.01 / DT) == 0:
            samples.append(
                [
                    round(float(q[0]) * guide.radius * 1000, 5),
                    round(force, 5),
                    round(float(q[2]), 6),
                    round(h * 1000, 4),
                    round(float(q[1]), 6),
                    *np.cumsum(q[3:]).round(6).tolist(),
                ]
            )
    if any(w.number for w in d.warning):
        raise RuntimeError("Unstable draw")
    bend = guide.arc(thickness_mm * 0.001)
    entry = guide.start + LINKS * bend - 0.001 / guide.radius
    return {
        "dt": 0.01,
        "pivot": list(guide.pivot),
        "yaw": guide.yaw,
        "roll": guide.roll,
        "center": guide.center,
        "radius": guide.radius,
        "offset": offset,
        "angle": entry,
        "step": bend,
        "start": guide.start,
        "width": WIDTH,
        "pitch": PITCH,
        "height": thickness_mm * 0.001,
        "stroke": STROKE,
        "peakN": round(peak, 5),
        "penetrationMm": round(float(-low) * 1000, 6),
        "tipMm": round(rise * 1000, 4),
        "samples": samples,
    }


def record(guide):
    from export_browser import joint

    key = guide.name
    free = ra.simulation_asset(key)
    rig = ra.load(key, fidelity="L2")
    if _glb(rig) != _glb(free):
        raise ValueError("Grip and swivel modes need identical visible parts")
    native = dumps(rig)
    result = simulate(guide=guide)
    swing = [row[2] for row in result["samples"]]
    if (
        abs(result["samples"][-1][0] - STROKE * 1000) > 0.01
        or not 0 < min(swing) < max(swing) < rig.joints[0].travel
        or max(swing) - min(swing) < 0.8 * STROKE / guide.radius
        or result["tipMm"] < 5
        or result["peakN"] >= 1.99
        or result["penetrationMm"] > 0.05
    ):
        raise RuntimeError("Strip did not pass cleanly")
    result.update(
        {
            "swivel": joint(rig, rig.joints[0]),
            "sha256": hashlib.sha256(native).hexdigest(),
            "produce": guide.kind,
            "specimen": guide.specimen,
            "surface": hashlib.sha256(
                _glb(ra.load_variant(guide.kind, guide.specimen))
            ).hexdigest(),
        }
    )
    dest = STUDIO / "public/tools"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / (key + ".ggg")).write_bytes(native)
    print(key, {k: v for k, v in result.items() if k != "samples"})
    return result


def build():
    trials = {g.name: record(g) for g in (POTATO, CUCUMBER, CARROT, SWEET_POTATO, CHANTENAY)}
    (STUDIO / "data/peel-tests.json").write_text(json.dumps(trials, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    build()
