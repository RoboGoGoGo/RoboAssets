"""Single-start threads for hand-held, upright bottles and jars."""

from dataclasses import replace
from math import copysign, hypot, isfinite, pi

from .grip import ParallelGrip
from .library import load, search
from .model import Asset, Marking, Part, Radial, Site
from .molded import MOLDED
from .presets import LAB_BOTTLES
from .scene import Place, make_world

CLOSURES = tuple(e.name for e in search() if e.family in ("bottles", "jars", "lab_bottles"))


def _mouth(p, bore_radius=None):
    """Recess the visible neck and add two molded ridges on straight necks."""
    if p.name != "body" or not p.profile:
        return p
    r, h = p.profile[-2]
    r0, h0 = p.profile[-3]
    points = list(p.profile[:-2])
    if r == r0 and h - h0 > 0.005:
        for z in (h - 0.004, h - 0.002):
            points.extend(((r, z), (r * 1.05, z + 0.0003), (r * 1.05, z + 0.0006), (r, z + 0.0009)))
    inside = r * 0.85 if bore_radius is None else bore_radius
    floor = h - min(p.size[1] * 0.23, 0.032)
    points.extend(((r, h), (inside, h), (inside, floor), (0, floor)))
    return replace(p, profile=tuple(points))


def _hollow(p, seat):
    p = replace(p, center=(*p.center[:2], p.center[2] - seat))
    if p.name not in ("cap", "lid", "skirt"):
        return p
    r, h = p.size[0], p.size[1] / 2
    inside = r * 0.94
    if p.name == "skirt":
        profile = ((inside, h), (inside, -h), (r, -h), (r, h), (inside, h))
    else:
        # Preserve the sloping roof of a turned lid and bore only the straight wall.
        outer = p.profile[1:] if p.profile else ((r, -h), (r, h), (0, h))
        ceiling = min(h * 0.78, outer[1][1])
        profile = ((0, ceiling), (inside, ceiling), (inside, -h), *outer)
    return replace(p, profile=profile, bevel=0)


class ScrewCap:
    """Torque-driven cap on an upright container held at rest.

    Positive torque opens counterclockwise viewed from above. The thread constrains
    rise until the operator stops at release. Transfer the two parts to a new
    world at rest via world(). No thread geometry is generated in the rigid solver.
    """

    def __init__(
        self,
        model,
        *,
        pitch=0.003,
        breakaway=0.28,
        resistance=0.045,
        damping=0.018,
        cap_mass=None,
        dt=0.002,
    ):
        if isinstance(model, str):
            if model not in CLOSURES:
                raise ValueError("Expected a threaded bottle or jar preset")
            model = load(model)
        if not isinstance(model, Asset) or not model.movable or model.behavior:
            raise ValueError("Expected a rigid bottle or jar")
        if (
            not all(isfinite(x) and x > 0 for x in (dt, pitch, breakaway, damping))
            or not 0 <= resistance <= breakaway
        ):
            raise ValueError("Invalid thread parameters")
        parts = {p.name: p for p in model.parts}
        molded = model.name in MOLDED
        if molded:
            # The molded generator emits a neck and collar, then either a
            # tip, flip top or trigger assembly. Keep their published part IDs.
            closure = "body_3"
            if not {"proxy", "grip", "label", "body_2", closure} <= parts.keys():
                raise ValueError("Missing molded neck or closure")
            moving = parts.keys() - {"grip", "label", "proxy", "body_2"}
        else:
            closure = "cap" if "cap" in parts else "lid"
            moving = {closure, "disk", "skirt", "knob", "hinge", "nozzle"} & parts.keys()
            if not {"body", "proxy", closure} <= parts.keys() or any(
                len(p.size) != 2 or p.center[:2] != (0, 0) for p in model.parts if p.name != "hinge"
            ):
                raise ValueError("Expected coaxial packaging with a separate cap")
        proxy = parts["proxy"]
        # Grip the threaded rim, even when the sprayer head overhangs it.
        self.rim = parts[closure]
        self.axis = self.rim.center[:2]
        cap = [
            replace(p, center=(p.center[0] - self.axis[0], p.center[1] - self.axis[1], p.center[2]))
            for p in model.parts
            if p.name in moving
        ]
        lab = LAB_BOTTLES.get(model.name)
        bore = proxy.size[0] * lab.bore_mm / lab.diameter_mm if lab else None
        body = [_mouth(p, bore) for p in model.parts if p.name not in moving and p.visible]
        if molded:
            # Give the closed shell a short neck inside the screw-on collar.
            extension = min(0.003, parts[closure].size[2] * 0.5)
            body = [
                replace(
                    p,
                    size=(*p.size[:2], p.size[2] + extension),
                    center=(*p.center[:2], p.center[2] + extension / 2),
                )
                if p.name == "body_2"
                else p
                for p in body
            ]
        self.seat = float(min(p.center[2] - p.half[2] for p in cap))
        neck = float(max(p.center[2] + p.half[2] for p in body))
        radius = max(
            hypot(abs(p.center[0]) + p.half[0], abs(p.center[1]) + p.half[1])
            if len(p.size) == 3 and p.round_axis is None
            else hypot(*p.center[:2]) + p.half[0]
            for p in cap
        )
        radius = float(radius)
        height = float(max(p.center[2] + p.half[2] for p in cap) - self.seat)
        if not 0 < self.seat < neck or proxy.visible or not proxy.collision:
            raise ValueError("Expected an overlapping neck and cap")
        if cap_mass is None:
            cap_mass = min(0.1 * proxy.mass, 150 * pi * radius**2 * height)
        if not 0 < cap_mass < proxy.mass:
            raise ValueError("Expected a cap lighter than the package")
        self.dt = dt
        self.pitch = pitch
        self.damping = damping
        self.breakaway = breakaway
        self.resistance = resistance
        self.cap_mass = cap_mass
        self.lead = pitch / (2 * pi)
        self.limit = (neck - self.seat + 0.001) / self.lead
        # Solid cylinder with the reflected translational mass of a lead screw.
        self.inertia = cap_mass * (radius**2 / 2 + self.lead**2)
        case = replace(
            proxy,
            center=(0, 0, neck / 2),
            size=(*proxy.size[:-1], neck),
            mass=proxy.mass - cap_mass,
            mass_source=None,
        )
        lid = Part(
            "envelope",
            (0, 0, height / 2),
            (radius, height),
            cap[0].finish,
            "body",
            cap_mass,
            friction=0.48,
            visible=False,
        )

        def annotations(records, on_cap):
            return tuple(m for m in records if (m.part in moving) == on_cap)

        self.container = Asset(
            model.name,
            (case, *body),
            radial=None if molded else Radial(case.size[0], ((neck, case.size[0], 0),)),
            markings=annotations(model.markings, False),
            sites=annotations(model.sites, False) or (Site("grip", "body", ("grasp", "hold")),),
        )
        top = max(cap, key=lambda p: p.center[2] + p.half[2] if p.name != "hinge" else 0).name
        marks = annotations(model.markings, True)
        if not any(m.face == "top" for m in marks):
            marks += (Marking("open_arrow", top, "↶ OPEN", "top", (0.71, 0.30), style="key"),)
        self.cap = Asset(
            model.name + "_cap",
            (lid, *(_hollow(p, self.seat) for p in cap)),
            radial=Radial(radius, ((height, radius, 0),)),
            markings=marks,
            sites=annotations(model.sites, True)
            or (Site("rim", cap[0].name, ("grasp", "turn", "lift"), (1, 0, 0)),),
        )
        self.reset()

    def reset(self):
        self.angle = 0.0
        self.speed = 0.0

    @property
    def released(self):
        return self.angle >= self.limit

    @property
    def rise(self):
        return self.angle * self.lead

    def step(self, torque, *, axial_force=0.0, steps=1, grip: ParallelGrip | None = None):
        """Advance with N m and upward N. Positive torque opens the seal.

        With a grip, the tangential and axial loads share the rim friction
        budget. Without one, the specified loads act directly on the cap.
        """
        if type(steps) is not int or steps < 1 or not all(map(isfinite, (torque, axial_force))):
            raise ValueError("Expected finite loads and positive steps")
        if self.released:
            raise ValueError("Cap released. Use world() or reset()")
        if grip is not None:
            if not isinstance(grip, ParallelGrip):
                raise ValueError("Expected a ParallelGrip")
            radius = float(self.rim.half[0])
            available = grip.traction(2 * radius, self.rim.friction)
            required = hypot(torque / radius, axial_force)
            if required > available:
                fraction = available / required
                torque *= fraction
                axial_force *= fraction
        drive = torque + (axial_force - self.cap_mass * 9.81) * self.lead
        for _ in range(steps):
            preload = max(0.0, 1 - self.angle / min(self.limit, 0.25))
            friction = self.resistance + preload * (self.breakaway - self.resistance)
            momentum = self.speed * self.inertia + drive * self.dt
            self.speed = copysign(max(0.0, abs(momentum) - friction * self.dt), momentum) / (
                self.inertia + self.dt * self.damping
            )
            self.angle += self.speed * self.dt
            if self.angle <= 0:
                self.angle = self.speed = 0.0
            if self.angle >= self.limit:
                self.angle = self.limit
                self.speed = 0.0
                break
        return self.rise

    def placements(self, *, lift=0.0):
        """Snapshot current poses. Additional lift in metres requires release."""
        if not isfinite(lift) or lift < 0 or (lift and not self.released):
            raise ValueError("Lift the cap only after release")
        return (
            Place("container", self.container),
            Place("cap", self.cap, (*self.axis, self.seat + self.rise + lift), yaw=self.angle),
        )

    def world(self, *, lift=0.0, **options):
        """Start a fresh free-body simulation with the two released parts at rest."""
        if not self.released:
            raise ValueError("Release the cap before starting free motion")
        return make_world(self.placements(lift=lift), **options)
