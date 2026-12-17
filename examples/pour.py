"""Drive the source on a prescribed arc over a free receiving bowl.

Install RoboPhysics with its fast extra to compile the particle kernels.
"""

import numpy as np

import roboassets as ra


def pour(record=None):
    source = ra.Place("source", ra.load("cup", fidelity="L3"), (-0.10, 0, 0.09))
    target = ra.Place("target", ra.load("bowl", fidelity="L3"), (0.05, 0, 0))
    scene = ra.LiquidScene(
        [source, target], fill_height=0.070, origin=(-0.26, -0.14, 0), cells=(50, 28, 32)
    )
    cup = scene.bodies[0]
    dt = 0.0002
    # An ideal external grip prescribes poses and velocities at each sample.
    # Rotate around the initial center of mass and lower the lip over the bowl.
    center = cup.position.copy()
    if record is not None:
        record(scene, 0.0)
    for i in range(3500):
        t = i * dt
        u = min(1.0, t / 0.42)
        theta = 2.05 * (3 * u * u - 2 * u**3)
        speed = 2.05 * 6 * u * (1 - u) / 0.42
        c, s = np.cos(theta), np.sin(theta)
        cup.position[:] = center + [0.065 * theta / 2.05, 0, 0.023 * theta / 2.05]
        cup.rotation[:] = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))) @ cup.solid.axes
        cup.velocity[:] = np.array((0.065, 0, 0.023)) * speed / 2.05
        angular = np.array([0, speed, 0])
        cup.angular_momentum[:] = cup.rotation @ (
            cup.mass * cup.solid.inertia * (cup.rotation.T @ angular)
        )
        scene.step(dt)
        if record is not None and (i + 1) % 50 == 0:
            record(scene, (i + 1) * dt)
        if (i + 1) % 500 == 0:
            held, outside = scene.volumes()
            print(
                f"{(i + 1) * dt:.2f} s  cup {held['source'] * 1e6:.2f} mL  "
                f"bowl {held['target'] * 1e6:.2f} mL  outside {outside * 1e6:.2f} mL"
            )
    return scene


if __name__ == "__main__":
    pour()
