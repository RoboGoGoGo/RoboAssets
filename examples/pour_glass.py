"""Check a guided lift and pour into a free bowl. Requires RoboPhysics with its fast extra."""

import argparse
import math

import numpy as np

import roboassets as ra
from roboassets.glassware import PICARDIE


def _ramp(time, duration):
    u = min(1.0, max(0.0, time / duration))
    return u * u * (3 - 2 * u), 6 * u * (1 - u) / duration


def pour(name, record=None):
    """Prescribe only the held glass. The solver moves the water and receiver."""
    if name not in PICARDIE:
        raise ValueError("Expected a Picardie glass")
    glass = ra.load(name, fidelity="L3")
    height = glass.bounds[1, 2]
    # In the tall glass the extra head of water concentrates markers at
    # the foot. Separate them on every substep and leave a 1.5 mm setback.
    tall = name == "picardie_highball"
    spacing = ra.ParticleSpacing(1.08, 0.82, 1, 0.0015) if tall else ra.ParticleSpacing()
    scene = ra.LiquidScene(
        [
            ra.Place("glass", glass, (-0.139, 0, 0)),
            ra.Place("receiver", ra.load("bowl", fidelity="L3"), (0.025, 0, 0)),
        ],
        fill_height=0.86 * height,
        origin=(-0.25, -0.145, 0),
        cells=(50, 29, 34),
        dx=0.01,
        spacing=spacing,
    )
    # Keep the contact band smaller than half a grid cell in the thin glass.
    scene.water.mesh_margin = 0.45 * scene.dx
    if tall:
        scene.water.tensile_limit = 800.0
    rest = scene.bodies[0].position.copy()
    dt = 0.0002
    initial = scene.volumes()[0]["glass"]
    if record:
        record(scene, 0.0)

    def hold(bodies, seconds):
        cup = bodies[0]
        # Wait one second to verify containment. Lift clear of the counter,
        # move over the bowl, then ease into the pour and let the water settle.
        t = seconds - 1.0
        lift, v = _ramp(t, 0.49)
        move, m = _ramp(t - 0.27, 0.55)
        turn, w = _ramp(t - 0.64, 0.61)
        angle = 2.45 * turn
        c, s = np.cos(angle), np.sin(angle)
        cup.position[:] = rest + [0.121 * move, 0, 0.142 * lift]
        cup.velocity[:] = (0.121 * m, 0, 0.142 * v)
        cup.rotation[:] = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))) @ cup.solid.axes
        cup.angular_momentum[:] = cup.rotation @ (
            cup.mass * cup.solid.inertia * (cup.rotation.T @ [0, 2.45 * w, 0])
        )

    hold(scene.bodies, 0.0)
    for i in range(round(3.30 / dt)):
        scene.step(dt, grip=hold)
        t = scene.time - 1.0
        if (i + 1) % 50:
            continue
        volumes, outside = scene.volumes()
        if not math.isclose(sum(volumes.values()) + outside, initial, rel_tol=1e-9):
            raise RuntimeError(f"{name} lost particles")
        if t < 0.64 and (outside or volumes["receiver"]):
            raise RuntimeError(f"{name} leaked during the hold or lift")
        if record:
            record(scene, (i + 1) * dt)
    return scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glass", nargs="?", choices=[*PICARDIE, "all"], default="picardie_675")
    args = parser.parse_args()
    for name in PICARDIE if args.glass == "all" else (args.glass,):
        scene = pour(name)
        held, outside = scene.volumes()
        total = sum(held.values()) + outside
        print(
            f"{name} · {total * 1e6:.3f} ml initially · "
            f"{held['receiver'] * 1e6:.3f} ml received · {held['glass'] * 1e6:.3f} ml left · "
            f"{outside * 1e6:.3f} ml outside",
            flush=True,
        )
        if held["receiver"] < 0.9 * total:
            raise RuntimeError(f"{name} transferred less than 90% of the initial particles")


if __name__ == "__main__":
    main()
