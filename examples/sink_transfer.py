"""Meter a mixed stream, shut both valves, lift the cup and pour into a free bowl."""

import numpy as np

import roboassets as ra


def transfer(record=None):
    sink = ra.Place("sink", ra.load("sink", fidelity="L2"))
    sites = sink.interaction_points()
    x, y, _ = sites["outlet"]
    floor = sites["basin"][2]
    sim = ra.SinkScene(
        [
            ra.Place("cup", ra.load("cup", fidelity="L3"), (x, y, floor)),
            ra.Place("bowl", ra.load("bowl", fidelity="L3"), (x + 0.15, y, floor)),
        ],
        sink=sink,
    )

    def advance(n, **controls):
        for i in range(0, n, 20):
            sim.step(steps=min(n - i, 20), **controls)
            if record:
                record(sim)

    advance(100, hot=0.15, cold=0.15)
    advance(170)
    advance(100, hot=-0.15, cold=-0.15)
    advance(110)
    filled = sim.volumes()
    print("After shutoff", filled)
    start = sim.time
    center = sim.liquid.bodies[0].position.copy()

    def smooth(t, duration):
        f = np.clip(t / duration, 0, 1)
        return f * f * (3 - 2 * f), 6 * f * (1 - f) / duration

    def grip(bodies, time):
        # Prescribe only the cup. Gravity, contacts and the jet drive the rest.
        cup = bodies[0]
        lift, v = smooth(time - start, 0.4)
        turn, w = smooth(time - start - 0.4, 0.52)
        theta = 2.15 * turn
        c, s = np.cos(theta), np.sin(theta)
        cup.position[:] = center + [0.072 * turn, 0, 0.125 * lift + 0.014 * turn]
        cup.rotation[:] = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c))) @ cup.solid.axes
        cup.velocity[:] = (0.072 * w, 0, 0.125 * v + 0.014 * w)
        cup.angular_momentum[:] = cup.rotation @ (
            cup.mass * cup.solid.inertia * (cup.rotation.T @ [0, 2.15 * w, 0])
        )

    advance(640, grip=grip)
    print("After pouring", sim.volumes())
    return sim, filled


def render(path):
    import robographics as rg
    from PIL import Image, ImageDraw, ImageFont

    view = None
    renderer = rg.Renderer(800, 630, shadow_size=1024)
    camera = rg.Camera((0.23, -0.58, 1.68), (0.038, -0.02, 0.855), near=0.02, ortho_height=0.52)
    frames = []
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 14)

    def record(sim):
        nonlocal view
        if view is None:
            view = sim.visuals(light=rg.Light((-0.3, -0.3, 1.4), (0, 0, 0.85), 0.7, 3.3))
        view.update()
        result = sim.volumes()
        frame = renderer.render(view.scene, camera)
        tile = Image.new("RGB", (560, 480), "#142437")
        tile.paste(Image.fromarray(frame.rgb).resize((560, 441), Image.Resampling.LANCZOS))
        d = ImageDraw.Draw(tile)
        for left, txt in [
            (14, f"{sim.time:.2f} s"),
            (110, f"Cup    {result['vessels']['cup'] * 1e6:.1f} mL"),
            (280, f"Bowl    {result['vessels']['bowl'] * 1e6:.1f} mL"),
            (448, "Mix  35 °C"),
        ]:
            d.text((left, 451), txt, font=font, fill="white")
        frames.append(tile)

    transfer(record)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        quality=87,
        duration=[90] * (len(frames) - 1) + [1500],
        loop=0,
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", help="Write an animated WebP using RoboGraphics and Pillow")
    args = parser.parse_args()
    if args.preview:
        render(args.preview)
    else:
        transfer()
