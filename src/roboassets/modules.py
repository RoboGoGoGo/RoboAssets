"""Freestanding supports and single-joint assemblies in configurable widths."""

from dataclasses import replace

from .finishes import BRASS, INK, OAK, STEEL
from .model import Asset, Joint, Marking, Part
from .series import MODULES
from .series import Module as Module


def build_module(name, *, spec=None, fidelity="L0"):
    if spec is None:
        spec = MODULES[name]
    if fidelity != "L0":
        behavior = MODULES.facets.get(spec.family, {}).get("behavior")
        if fidelity == "L2" and behavior:
            return replace(build_module(name, spec=spec), behavior=behavior)
        raise ValueError(f"Unsupported fidelity {fidelity!r} for {spec.family}")
    if spec.family in MODULES.facets:
        from .stock import build

        return build(name, spec)
    w, d, h = (mm / 1000 for mm in spec.size)
    color, n = spec.finish, spec.count
    parts = []
    joints = []
    markings = []

    def add(key, center, size, mat=color, link="fixed", mass=0, *, trim=False, axis=None):
        parts.append(
            Part(
                key,
                center,
                size,
                mat,
                link,
                mass,
                collision=not trim,
                round_axis=axis,
                bevel=min(0.003, min(size) * 0.12),
            )
        )

    t = 0.018
    if spec.family == "pedestals":
        add("top", (0, 0, h - t), (w, d, 2 * t))
        add("foot", (0, 0, t), (w, d, 2 * t), INK)
        add("column", (0, 0, h / 2), (0.69 * w, 0.69 * d, h - 4 * t))
        for i in range(n):
            z = h * (0.22 + 0.56 * (i + 0.5) / n)
            add(f"band_{i}", (0, 0, z), (0.706 * w, 0.706 * d, 0.012), BRASS, trim=True)
    elif spec.family == "platforms":
        add("top", (0, 0, h - 0.012), (w, d, 0.024))
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            add(f"runner_{i}", (x, 0, (h - 0.024) / 2), (0.084, d - 0.044, h - 0.024), INK)
            add(
                f"cap_{i}", (x, -d / 2 + 0.017, h * 0.41), (0.074, 0.01, h * 0.46), STEEL, trim=True
            )
    elif spec.family == "benches":
        add("top", (0, 0, h - 0.033), (w, d, 0.066))
        add("apron", (0, 0, h - 0.088), (w - 0.042, d - 0.042, 0.044), OAK)
        for i, sign in enumerate((-1, 1)):
            add(
                f"support_{i}",
                (sign * (w / 2 - 0.082), 0, (h - 0.11) / 2),
                (0.061, d - 0.076, h - 0.11),
                INK,
            )
        for i in range(n):
            add(f"lower_{i}", (0, 0, 0.096 + 0.127 * i), (w - 0.225, d - 0.101, 0.023), OAK)
    elif spec.family == "tiered_stands":
        # Closed steps, low in front. Every shelf is independently usable.
        for i in range(n):
            y = d * ((i + 0.5) / n - 0.5)
            high = h * (i + 1) / n
            add(f"riser_{i}", (0, y, (high - t) / 2), (w - 0.026, d / n - 0.012, high - t), INK)
            add("top" if i == n - 1 else f"step_{i}", (0, y, high - t / 2), (w, d / n, t))
    elif spec.family == "press_buttons":
        # Leave a recess for the entire stroke. The frame stays fixed as
        # the button face moves behind its resting plane.
        add("base", (0, 0.195 * d, h * 0.5), (w, 0.61 * d, h), INK)
        # Fixed guide behind the sliding cap. It telescopes into the plunger.
        add("guide", (0, -0.185 * d, h * 0.5), (0.18 * w, 0.15 * d, 0.19 * h), STEEL, trim=True)
        stop = spec.product == "stop_button"
        for i, sign in enumerate((-1, 1)):
            add(
                f"bezel_side_{i}",
                (sign * 0.405 * w, (-0.255 if stop else -0.185) * d, h * 0.5),
                (0.13 * w, (0.29 if stop else 0.15) * d, 0.88 * h),
                STEEL,
            )
            add(
                f"bezel_bar_{i}",
                (0, -0.185 * d, (0.5 + sign * 0.38) * h),
                (0.68 * w, 0.15 * d, 0.12 * h),
                STEEL,
            )
        markings.append(
            Marking(
                "legend",
                "bezel_bar_0",
                spec.product.split("_")[0].upper(),
                size=(0.786, 0.883),
                style="key",
                language="en",
            )
        )
        circle = stop or spec.product == "start_button"
        diameter = min(0.64 * w, 0.587 * h)
        height = 0.403 if spec.product == "confirm_button" else 0.58
        add(
            "plunger",
            (0, -0.38 * d, h * 0.5),
            (diameter, 0.24 * d, diameter) if circle else (0.64 * w, 0.24 * d, height * h),
            color,
            "press",
            0.067,
            axis="y" if circle else None,
        )
        for i in range(n):
            x = w * 0.521 * ((i + 0.5) / n - 0.5)
            add(
                f"mark_{i}",
                (x, -0.263 * d, 0.88 * h),
                (0.088 * w, 0.006 * d, 0.05 * h),
                color,
                trim=True,
            )
        joints.append(
            Joint("press", (0, 1, 0), 0.14 * d, (0, -0.5 * d, h * 0.5), damping=4, resistance=0.38)
        )
    elif spec.family == "lift_lids":
        add("base", (0, 0, t / 2), (w, d, t))
        for i, sign in enumerate((-1, 1)):
            add(f"side_{i}", (sign * (w - t) / 2, 0, h / 2), (t, d, h - 2 * t))
            add(f"panel_{i}", (0, sign * (d - t) / 2, h / 2), (w - 2 * t, t, h - 2 * t))
        for i in range(n):
            x = w * 0.78 * ((i + 0.5) / n - 0.5)
            add(f"hinge_{i}", (x, d / 2, h - t), (0.062, 0.012, 0.029), BRASS, trim=True)
        add("lid", (0, 0, h - t / 2), (w, d, t), color, "open", w * d * 7)
        for i, sign in enumerate((-1, 1)):
            add(
                f"post_{i}",
                (sign * 0.059, -d / 2 + 0.053, h + 0.014),
                (0.014, 0.014, 0.028),
                STEEL,
                "open",
                0.024,
            )
        handle = (0, -d / 2 + 0.053, h + 0.036)
        add("grip", handle, (0.132, 0.018, 0.016), INK, "open", 0.085)
        joints.append(Joint("open", (-1, 0, 0), 1.45, handle, (0, d / 2, h - t), damping=0.9))
    elif spec.family == "sliding_panels":
        add("base", (0, 0, t / 2), (w, d, t))
        add("top", (0, 0, h - t / 2), (w, d, t))
        add("back", (0, (d - t) / 2, h / 2), (w, t, h - 2 * t), INK)
        for i, sign in enumerate((-1, 1)):
            add(f"wall_{i}", (sign * (w - t) / 2, 0.021, h / 2), (t, d - 0.042 - 2 * t, h - 2 * t))
        for i in range(n):
            add(
                f"shelf_{i}",
                (0, 0.021, t + (h - 2 * t) * (i + 1) / (n + 1)),
                (w - 2 * t, d - 0.042 - 2 * t, t),
                OAK,
            )
        add("fixed_panel", (w / 4, -d / 2 + 0.034, h / 2), (w / 2, t, h - 2 * t))
        add(
            "slider",
            (-w / 4, -d / 2 + 0.01, h / 2),
            (w / 2, t, h - 2 * t - 0.006),
            color,
            "slide",
            w * h * 5,
        )
        handle = (-w / 2 + 0.045, -d / 2 - 0.014, h / 2)
        add("grip", handle, (0.022, 0.031, 0.135), BRASS, "slide", 0.09)
        joints.append(Joint("slide", (1, 0, 0), w / 2, handle, damping=4))
    elif spec.family == "pull_trays":
        add("top", (0, 0, h - t / 2), (w, d, t))
        for i, sign in enumerate((-1, 1)):
            add(f"rail_{i}", (sign * (w - t) / 2, 0, (h - t) / 2), (t, d, h - t), INK)
        add("tray", (0, 0, 0.031), (w - 0.044, d - 0.016, 0.02), color, "pull", w * d * 9)
        add(
            "front",
            (0, -d / 2 + 0.008, h * 0.38),
            (w - 0.044, 0.016, h * 0.54),
            color,
            "pull",
            0.23,
        )
        for i in range(n - 1):
            add(
                f"divider_{i}",
                ((w - 0.044) * ((i + 1) / n - 0.5), 0.006, 0.041 + h * 0.12),
                (0.009, d - 0.028, h * 0.24),
                STEEL,
                "pull",
                0.072,
            )
        handle = (0, -d / 2 - 0.019, h * 0.38)
        add("grip", handle, (0.128, 0.038, 0.023), STEEL, "pull", 0.085)
        joints.append(Joint("pull", (0, -1, 0), 0.78 * d, handle, damping=4))
    else:
        raise ValueError(f"Unknown module family: {spec.family}")
    return Asset(name, parts, joints, markings=markings)
