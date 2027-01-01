"""Dip and pour a held ladle into a second free bowl. Requires RoboPhysics with its fast extra."""

import argparse
import math

import numpy as np

import roboassets as ra
from roboassets.collection.ladles import HJALTE, LADLES


def _ramp(t, start, end):
    u = min(1.0, max(0.0, (t - start) / (end - start)))
    return u * u * (3 - 2 * u), 6 * u * (1 - u) / (end - start)


def _path(d, t):
    """Return rim position, rotation, linear velocity and angular velocity in SI units."""
    dip, v = _ramp(t, 0.16, 0.77)
    lift, u = _ramp(t, 0.96, 1.49)
    # Wait for drops to fall back into the source before transferring.
    move, w = _ramp(t, 1.67, 2.43)
    tip, q = _ramp(t, 0.20, 0.5)
    level, k = _ramp(t, 0.60, 0.94)
    lower, m = _ramp(t, 2.25, 2.62)
    pour, h = _ramp(t, 2.57, 3.35)
    low = 0.022 + d.height * 0.001
    shift = np.array([0.193, 0.022, 0.0])
    z = (low - 0.147) * dip + (0.173 - low) * lift - 0.034 * lower
    speed = (low - 0.147) * v + (0.173 - low) * u - 0.034 * m
    center = np.array([-0.103, -0.022, 0.147 + z]) + shift * move
    velocity = np.array([0.0, 0.0, speed]) + shift * w
    angle = 0.38 * (tip - level) + 1.92 * pour
    rate = 0.38 * (q - k) + 1.92 * h
    c, s = math.cos(angle), math.sin(angle)
    rotation = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ d.upright
    return center, rotation, velocity, np.array([0.0, rate, 0.0])


def _guide(name):
    spec = LADLES[name]

    def hold(bodies, t):
        # Prescribe the handle. Include the centre-of-mass velocity induced
        # by rotation about the lip, which is far from the mass centre.
        tool = bodies[2]
        center, rotation, velocity, omega = _path(spec, t)
        offset = rotation @ (tool.solid.center - spec.rim)
        tool.position[:] = center + offset
        tool.velocity[:] = velocity + np.cross(omega, offset)
        tool.rotation[:] = rotation @ tool.solid.axes
        tool.angular_momentum[:] = tool.rotation @ (
            tool.mass * tool.solid.inertia * (tool.rotation.T @ omega)
        )

    return hold


def setup(name):
    """The source and receiver are free, and the grip starts with an empty ladle."""
    if name not in LADLES:
        raise ValueError("Expected a soup ladle")
    scene = ra.LiquidScene(
        [
            ra.Place("source", ra.load("batter_bowl_190mm", fidelity="L3"), (-0.103, 0, 0)),
            ra.Place("receiver", ra.load("bowl", fidelity="L3"), (0.103, 0, 0)),
            ra.Place("ladle", ra.load(name, fidelity="L1"), (-0.103, 0.055, 0.12)),
        ],
        fill_height=0.093,
        origin=(-0.24, -0.12, 0),
        cells=(48, 36, 26),
        dx=0.01,
        spacing=ra.ParticleSpacing(),
    )
    # Limit the contact band to keep the thin steel lip accessible.
    scene.water.mesh_margin = 0.48 * scene.dx
    # About one 75 mm water column of tensile pressure limits separation
    # near the base of the deep source as the ladle leaves the surface.
    scene.water.tensile_limit = 735.0
    hold = _guide(name)
    hold(scene.bodies, 0)
    return scene, hold


def serve(name, record=None):
    """Guide only the tool. Report the actual water accounting every 10 ms."""
    scene, hold = setup(name)
    dt = 0.0002
    initial = scene.volumes()[0]["source"]
    if record:
        record(scene, 0.0)
    for i in range(1, 18001):
        scene.step(dt, grip=hold)
        if i % 50:
            continue
        volumes, outside = scene.volumes()
        if not math.isclose(sum(volumes.values()) + outside, initial, rel_tol=1e-9):
            raise RuntimeError("Particle count changed")
        if record:
            record(scene, i * dt)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ladle", nargs="?", choices=[*LADLES, "all"], default=HJALTE)
    args = parser.parse_args()
    for name in LADLES if args.ladle == "all" else [args.ladle]:

        def report(scene, t, name=name):
            if round(t * 100) % 10:
                return
            held, outside = scene.volumes()
            print(
                f"{name} at {t:.1f} s  "
                + "  ".join(
                    f"{k} {v * 1e6:.3f} mL" for k, v in [*held.items(), ("outside", outside)]
                )
            )

        serve(name, report)


if __name__ == "__main__":
    main()
