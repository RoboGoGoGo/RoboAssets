"""Guide a balloon whisk through water or a dough whisk through model batter."""

import argparse
import math

import numpy as np

import roboassets as ra
from roboassets.collection import dough_whisk
from roboassets.collection.tool_contact import WHISK_TOOLS
from roboassets.collection.whisks import OXO, WHISKS, _crown, _rest

BOWL = "whisking_bowl_220mm"
# A single apparent viscosity at a reference shear rate. See docs/dough-whisk.md.
BATTER_VISCOSITY = 3.47 / 1000  # m²/s at the solver density of 1,000 kg/m³


def _ease(t, start, end):
    u = min(1.0, max(0.0, (t - start) / (end - start)))
    return u * u * (3 - 2 * u), 6 * u * (1 - u) / (end - start)


def _path(t):
    down, d_down = _ease(t, 0.10, 0.54)
    up, d_up = _ease(t, 2.06, 2.5)
    progress, rate = _ease(t, 0.42, 2.18)
    a, speed = 4 * math.pi * progress, 4 * math.pi * rate
    x, y = math.cos(a), math.sin(a)
    radius = 0.026
    point = np.array(
        [radius * x, radius * y, 0.125 - 0.101 * (down - up) + 0.003 * math.sin(2 * a)]
    )
    velocity = np.array(
        [
            -radius * y * speed,
            radius * x * speed,
            -0.101 * (d_down - d_up) + 0.006 * speed * math.cos(2 * a),
        ]
    )
    twist = 0.68 * math.sin(2 * a)
    turn_rate = 1.36 * speed * math.cos(2 * a)
    angle = math.radians(9)
    c, s = math.cos(angle), math.sin(angle)
    tool = np.array([[1, 0, 0], [0, -s, c], [0, -c, -s]])
    c, s = math.cos(twist), math.sin(twist)
    rotation = tool @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return point, rotation, velocity, tool[:, 1] * turn_rate


def _guide(name):
    if name == dough_whisk.VARDAGEN:
        tip = dough_whisk.crown() * 0.001
        resting = dough_whisk._rest()[0]
    else:
        d = WHISKS[name]
        tip = _crown(d) * 0.001
        resting = _rest(d)[0]

    def hold(bodies, t):
        whisk = bodies[1]
        point, rotation, velocity, omega = _path(t)
        frame = rotation @ resting.T
        offset = frame @ (whisk.solid.center - tip)
        whisk.position[:] = point + offset
        whisk.velocity[:] = velocity + np.cross(omega, offset)
        whisk.rotation[:] = frame @ whisk.solid.axes
        whisk.angular_momentum[:] = whisk.rotation @ (
            whisk.mass * whisk.solid.inertia * (whisk.rotation.T @ omega)
        )

    return hold


def setup(name, *, batter_control=False):
    if name is not None and name not in WHISK_TOOLS:
        raise ValueError("Expected a whisk with wire contacts")
    if batter_control and name is not None:
        raise ValueError("Use the control only for an undisturbed bowl")
    places = [ra.Place("bowl", ra.load(BOWL, fidelity="L3"))]
    if name is not None:
        places.append(ra.Place("whisk", ra.simulation_asset(name), (0, 0, 0.14)))
    scene = ra.LiquidScene(
        places,
        fill_height=0.077,
        origin=(-0.17, -0.17, 0),
        cells=(34, 34, 45),
        dx=0.010,
        spacing=ra.ParticleSpacing(),
    )
    scene.water.mesh_margin = 0.0012
    scene.water.tensile_limit = 735.0
    if name == dough_whisk.VARDAGEN or batter_control:
        scene.water.viscosity = BATTER_VISCOSITY
    # A matched run without the tool measures motion from settling alone.
    if name is None:
        return scene, None
    hold = _guide(name)
    hold(scene.bodies, 0)
    return scene, hold


def whisk(name, record=None, *, batter_control=False):
    """Trace a 2.6 s guided whisking motion. Pass None for an undisturbed bowl."""
    scene, hold = setup(name, batter_control=batter_control)
    initial = scene.volumes()[0]["bowl"]
    dt = 0.0002
    if record:
        record(scene, 0.0)
    for i in range(1, 13001):
        scene.step(dt, grip=hold)
        if i % 50:
            continue
        volume, outside = scene.volumes()
        if not math.isclose(volume["bowl"] + outside, initial, rel_tol=1e-9):
            raise RuntimeError("Particle count changed")
        if record:
            record(scene, i * dt)
    return scene


def changed_sides(points, poses):
    """Percent of markers in the opposite half of the bowl, in bowl coordinates.

    The equatorial plane runs through a column of the starting lattice.
    Ignore its neutral markers in the numerator and denominator.
    """
    p = np.asarray(points, dtype=float)
    frame = np.asarray(poses, dtype=float)[:, 0]
    relative = p - frame[:, None, :, 3]
    x = np.einsum("npi,ni->np", relative, frame[:, :, 0])
    tracked = np.abs(x[0]) > 1e-6
    if not np.any(tracked):
        raise ValueError("Expected markers off the center plane")
    return np.mean(x[:, tracked] * x[0, tracked] < 0, axis=1) * 100


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "name", nargs="?", choices=[*sorted(WHISK_TOOLS), "control", "batter_control"], default=OXO
    )
    args = parser.parse_args()
    snapshots, poses = [], []

    def observe(scene, t):
        if t not in (0, 2.6):
            return
        snapshots.append(scene.water.x + scene.origin)
        b = scene.bodies[0]
        r = b.rotation @ b.solid.axes.T
        poses.append([np.c_[r, b.position - r @ b.solid.center]])

    result = whisk(
        args.name if args.name in WHISK_TOOLS else None,
        observe,
        batter_control=args.name == "batter_control",
    )
    print(f"Changed sides {changed_sides(snapshots, poses)[-1]:.1f}%")
    print(f"Outside {result.volumes()[1] * 1e6:.3f} mL")
