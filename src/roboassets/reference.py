"""Annotated reference objects and their physical controls."""

import json
from dataclasses import replace
from functools import lru_cache
from importlib.resources import files

from . import flatware, softgoods
from .finishes import BRASS, INK, IVORY, OAK, RED, STEEL, TEAL
from .model import Asset, Joint, Marking, Part, Radial, Site
from .powered import POWERED, reference_spec
from .variants import create, customize, designs

_SPECS = json.loads(
    files("roboassets").joinpath("data", "references.json").read_text(encoding="utf-8")
)
SHOWCASE = tuple(_SPECS)
_SPECS.update(
    json.loads(files("roboassets").joinpath("data", "task_sites.json").read_text(encoding="utf-8"))
)
_SPECS.update({n: reference_spec(n) for n in POWERED})
_SPECS.update({n: softgoods.reference_spec(n) for n in softgoods.SOFT})
REFERENCES = tuple(_SPECS)


@lru_cache(maxsize=1)
def _reference_ids():
    defaults = {t.key: t.default_id for t in designs()}
    ids = {}
    for name, spec in _SPECS.items():
        source = spec.get("source", name)
        ids[defaults.get(source, source)] = name
    return ids


def reference_id(model_name):
    """Find the public reference ID when its underlying model has a different name."""
    return _reference_ids().get(model_name)


def references(*, action=None, fidelity=None, printed=None):
    """Filter default reference configurations by declared interaction or label."""
    return tuple(
        name
        for name, spec in _SPECS.items()
        if (fidelity is None or spec["fidelity"] == fidelity)
        and (printed is None or printed == bool(spec.get("print") or name == "keyboard"))
        and (
            action is None
            or any(action in site[2].split() for site in spec["sites"])
            or (name == "microwave" and action == "press")
        )
    )


def _vessel(name, fidelity):
    """Open cookware with a separate grip beyond the radial wall."""
    pan = name == "frying_pan"
    r, h, t = (0.122, 0.052, 0.005) if pan else (0.044, 0.106, 0.004)
    stock = INK if pan else IVORY
    proxy = Part(
        "envelope", (0, 0, h / 2), (r, h), stock, "body", 0.865 if pan else 0.315, visible=False
    )
    profile = ((0, 0), (r, 0), (r, h), (r - t, h), (r - t, t), (0, t))
    parts = [
        proxy,
        Part.revolved("shell", profile, stock, "body"),
        Part("floor", (0, 0, t * 0.5 + 0.00001), (r - t, t), stock, "body", collision=False),
    ]

    def box(key, x, z, w, d, height, finish):
        parts.append(
            Part(
                key,
                (x, 0, z),
                (w, d, height),
                finish,
                "body",
                collision=False,
                bevel=min(w, d, height) * 0.19,
            )
        )

    if pan:
        box("stem", r + 0.023, 0.034, 0.046, 0.022, 0.014, STEEL)
        box("grip", r + 0.113, 0.034, 0.134, 0.036, 0.024, INK)
        box("end", r + 0.185, 0.034, 0.010, 0.036, 0.024, STEEL)
        for j in range(3):
            box(f"band_{j}", r + 0.063 + 0.009 * j, 0.034, 0.003, 0.037, 0.025, STEEL)

    else:
        box("upper", r + 0.022, 0.084, 0.044, 0.018, 0.014, stock)
        box("lower", r + 0.022, 0.022, 0.044, 0.018, 0.014, stock)
        box("grip", r + 0.037, 0.053, 0.014, 0.018, 0.048, stock)
    if fidelity == "L0":
        end = max(p.center[0] + p.half[0] for p in parts)
        parts[0] = replace(proxy, size=(end + r, 2 * r, h), center=((end - r) / 2, 0, h / 2))
        return Asset(name, parts)
    if fidelity not in ("L1", "L3"):
        raise ValueError("Choose L0, L1 or L3 for cookware")
    return Asset(
        name,
        parts,
        radial=Radial(r, ((t, r, r - t), (h, r, r - t)), 24),
        attachments=tuple(p.name for p in parts[3:]),
        behavior="liquid" if fidelity == "L3" else None,
    )


def _door():
    parts = [
        Part("jamb_l", (-0.462, 0, 1.02), (0.052, 0.125, 2.04), OAK),
        Part("jamb_r", (0.462, 0, 1.02), (0.052, 0.125, 2.04), OAK),
        Part("header", (0, 0, 2.072), (0.976, 0.125, 0.064), OAK),
        Part("panel", (0, 0, 1.02), (0.856, 0.042, 2.022), OAK, "door", 22, bevel=0.003),
        Part(
            "pull", (0.341, -0.075, 1.02), (0.028, 0.028, 0.235), BRASS, "door", 0.26, bevel=0.008
        ),
        Part("plate", (0.462, -0.068, 1.02), (0.045, 0.011, 0.178), INK),
        Part(
            "lever",
            (0.462, -0.098, 1.02),
            (0.038, 0.029, 0.074),
            BRASS,
            "release",
            0.055,
            bevel=0.005,
        ),
    ]
    for i, z in enumerate((0.923, 1.117)):
        parts.append(
            Part(f"post_{i}", (0.341, -0.041, z), (0.021, 0.040, 0.022), BRASS, "door", 0.047)
        )
    for i, z in enumerate((0.24, 1.02, 1.80)):
        parts.append(
            Part(f"knuckle_{i}", (-0.433, -0.026, z), (0.008, 0.11), BRASS, collision=False)
        )
    joints = [
        Joint("release", (0, 1, 0), 0.010, (0.462, -0.098, 1.02)),
        Joint("door", (0, 0, -1), 1.53, (0.341, -0.075, 1.02), (-0.428, -0.021, 1.02), damping=1.6),
    ]
    return Asset("door", parts, joints)


def _scissors():
    # Lower blade fixed to a jig. The blades occupy adjacent Z levels.
    parts = [
        Part("pivot", (0, 0, 0.007), (0.014, 0.014, 0.014), BRASS, round_axis="z", bevel=0.002)
    ]
    for i, link in enumerate(("fixed", "blade")):
        z = 0.002 + 0.004 * i
        mass = 0.0 if i == 0 else 0.024
        parts.append(
            Part(
                ("lower", "upper")[i],
                (0.037, 0, z),
                (0.152, 0.012, 0.004),
                STEEL,
                link,
                mass,
                bevel=0.0007,
            )
        )
        for j, sign in enumerate((-1, 1)):
            parts.append(
                Part(
                    f"rail_{i}_{j}",
                    (-0.064, sign * 0.017, z),
                    (0.050, 0.008, 0.004),
                    TEAL if i else RED,
                    link,
                    mass * 0.22,
                    bevel=0.001,
                )
            )
            key = ("finger", "thumb")[i] if j == 0 else f"neck_{i}"
            parts.append(
                Part(
                    key,
                    (-0.064 + sign * 0.021, 0, z),
                    (0.008, 0.027, 0.004),
                    TEAL if i else RED,
                    link,
                    mass * 0.18,
                    bevel=0.001,
                )
            )
    return Asset(
        "scissors",
        parts,
        [
            Joint(
                "blade",
                (0, 0, 1),
                0.78,
                (-0.085, 0, 0.006),
                (0, 0, 0.006),
                damping=0.027,
                resistance=0.017,
            )
        ],
    )


def _buttons(model, keyboard):
    if any(j.name == "press_key_0" for j in model.joints):
        return model
    parts = []
    joints = list(model.joints)
    for p in model.parts:
        if not p.visible or p.name.startswith("indicator_"):
            continue
        if p.name.startswith("key_") or p.name == "space":
            axis = (0, 0, -1) if keyboard else (0, 1, 0)
            link = "press_" + p.name
            p = replace(p, link=link, collision=True, mass=0.004)
            joints.append(
                Joint(
                    link,
                    axis,
                    0.002 if keyboard else 0.0018,
                    p.center,
                    damping=0.4,
                    resistance=0.012,
                )
            )
        elif keyboard:
            p = replace(p, link="fixed")
            if p.name == "housing":
                p = replace(p, center=(0, 0, 0.0085), size=(*p.size[:2], 0.017), collision=True)
        parts.append(p)
    return Asset(model.name, parts, joints)


def _keycaps(model):
    from .appliances import MICROWAVE_KEYS

    lines = ("1234567890-=", "QWERTYUIOP[]", "ASDFGHJKL;'↵", "⇧ZXCVBNM,./⇧")
    microwave = model.name == "microwave"
    for p in model.parts:
        if p.name.startswith("key_"):
            indices = list(map(int, p.name.split("_")[1:]))
            text = MICROWAVE_KEYS[indices[0]] if microwave else lines[indices[0]][indices[1]]
            yield Marking(
                p.name, p.name, text, "front" if microwave else "top", (0.81, 0.81), style="key"
            )


def reference(
    name,
    *,
    fidelity=None,
    language="en",
    texts=None,
    scale=1,
    color=None,
    finish=None,
    **parameters,
):
    """Build an annotated model. Text overrides map marking IDs to their replacements."""
    spec = _SPECS[name]
    level = spec["fidelity"] if fidelity is None else fidelity
    if name in ("frying_pan", "mug", "door", "scissors"):
        if parameters:
            raise ValueError("Use scale for this model")
        if name in ("frying_pan", "mug"):
            model = _vessel(name, level)
        elif name == "door" and level in ("L0", "L2"):
            model = replace(_door(), behavior="latched" if level == "L2" else None)
        elif name == "scissors" and level == "L0":
            model = _scissors()
        else:
            raise ValueError("Unsupported reference fidelity")
    elif name in ("keyboard", "microwave"):
        if level not in ("L0", "L2"):
            raise ValueError("Choose L0 or L2 for physical keys")
        model = _buttons(create(spec["source"], **parameters), name == "keyboard")
        if level == "L2":
            model = replace(model, behavior=name)
    else:
        if name == "drawer":
            parameters.setdefault("drawers", 1)
            parameters.setdefault("height", 0.50)
        model = create(spec["source"], fidelity=level, **parameters)
    if name == "refrigerator":
        model = replace(
            model, parts=tuple(p for p in model.parts if not p.name.startswith("door_light_"))
        )
    if name == "faucet":
        parts = [
            replace(p, size=(0.036, 0.036, 0.027), center=(0, -0.176, 0.1985), round_axis="z")
            if p.name == "fixed_3"
            else p
            for p in model.parts
        ]
        parts.extend(
            [
                Part(
                    "collar",
                    (0, -0.176, 0.188),
                    (0.019, 0.006),
                    STEEL,
                    collision=False,
                    bevel=0.001,
                ),
                Part(
                    "aerator", (0, -0.176, 0.184), (0.015, 0.003), INK, collision=False, bevel=0.001
                ),
            ]
        )
        model = replace(model, parts=tuple(parts))
    if name == "screwdriver":
        model = replace(
            model,
            parts=tuple(
                replace(p, round_axis="y") if p.name == "body_5" else p for p in model.parts
            ),
        )
    marks = [
        Marking(key, part, text, face, *layout, style=style, language=language)
        for key, part, text, face, style, *layout in spec.get("print", ())
    ]
    sites = [
        Site(key, part, actions.split(), *offset) for key, part, actions, *offset in spec["sites"]
    ]
    if name in flatware.PRESSED:
        sites.extend(model.sites)
    if name == "cheese_plane":
        # Use the measured grip center and the actual edge of the formed blade.
        left, right, blade = model.sites
        middle = tuple((a + b) * 0.5 for a, b in zip(left.offset, right.offset, strict=True))
        sites = [replace(sites[0], offset=middle), blade, left, right]
    if name in ("keyboard", "microwave", "laptop"):
        caps = list(_keycaps(model))
        marks.extend(caps)
        if name != "laptop":
            sites.extend(
                Site(m.name, m.part, ("press",), (0, -1, 0) if name == "microwave" else (0, 0, 1))
                for m in caps
            )
    if texts is not None:
        if set(texts) - {m.name for m in marks}:
            raise ValueError("Unknown marking name")
        marks = [replace(m, text=texts.get(m.name, m.text)) for m in marks]
    model = replace(model, sites=tuple(sites), markings=tuple(marks))
    return customize(model, scale=scale, finish=finish, color=color)
