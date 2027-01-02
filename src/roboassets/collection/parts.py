"""Dimensions and positions are in mm. A recipe supplies visuals and matching part envelopes."""

from dataclasses import dataclass, replace
from math import cos, pi, sin

import numpy as np

from ..model import Asset, Finish, Part, Site

# sRGB, roughness, metallic factor, surface grain and repeat length in mm.
STOCK = {
    # Wider, lengthwise cuts for the full-size furniture panels.
    "white_oak": ("d4ad78", 0.46, 0, "veneer", 723),
    "acacia": ("b27d50", 0.43, 0, "veneer", 552),
    "pine_board": ("ddbd91", 0.43, 0, "softwood", 640),
    "black_walnut": ("75462f", 0.39, 0, "heartwood", 714),
    "stained_wood": ("443129", 0.42, 0, "heartwood", 610),
    "opal": ("fff7e7", 0.28, 0, "glaze", 88),
    "flax": ("ded1bc", 0.89, 0, "weave", 74),
    "cotton": ("fffcef", 0.88, 0, "weave", 56),
    "sage": ("6b8270", 0.84, 0, "weave", 62),
    "denim": ("374b4e", 0.94, 0, "weave", 65),
    "plum": ("75616b", 0.83, 0, "weave", 70),
    "ash": ("d5ad79", 0.47, 0, "wood", 370),
    "espresso": ("443129", 0.41, 0, "wood", 310),
    "tea": ("ab7657", 0.1, 0, "satin", 62),
    "oliveglass": ("68916a", 0.12, 0, "satin", 61),
    "aqua_glass": ("c2e5df", 0.09, 0, "satin", 86),
    "red_fabric": ("d92338", 0.91, 0, "weave", 51),
    "fjord": ("244954", 0.22, 0, "speckle", 48),
    "clay_brown": ("634537", 0.28, 0, "speckle", 46),
    "azure": ("45748b", 0.3, 0, "speckle", 86),
    "bisque": ("e7ceae", 0.58, 0, "speckle", 84),
    "celadon": ("abcabc", 0.36, 0, "speckle", 95),
    "terracotta": ("c67450", 0.72, 0, "cast", 72),
    "umber": ("994c24", 0.32, 0, "glaze", 77),
    "blush": ("edbbb0", 0.31, 0, "glaze", 84),
    "pine": ("dcbc91", 0.45, 0, "wood", 312),
    "cork": ("bf8956", 0.8, 0, "bread", 33),
    "powder": ("34363a", 0.55, 0.3, "cast", 60),
    "reed": ("c0955f", 0.68, 0, "wood", 128),
    "paperboard": ("bc9468", 0.88, 0, "cast", 43),
    "moss": ("416342", 0.25, 0, "glaze", 67),
    "mint": ("99c1a6", 0.35, 0, "satin", 70),
    "basketball": ("b75526", 0.53, 0, "leather", 55),
    "baseball": ("efeade", 0.62, 0, "leather", 60),
    "foam": ("7c558e", 0.87, 0, "cast", 33),
    "felt": ("cada2a", 0.94, 0, "weave", 45),
    "football": ("f2f2ef", 0.48, 0, "leather", 42),
    "space_gray": ("8c8c92", 0.44, 0.64, "brush", 70),
    "steel": ("ced2d5", 0.31, 1, "brush", 55),
    "turquoise_abs": ("87b5b4", 0.38, 0, "molded_abs", 27),
    "turquoise_bowl": ("82b2b1", 0.22, 0, "polished_abs", 37),
    "uppfylld_white": ("eeeae1", 0.44, 0, "polished_abs", 42),
    "uppfylld_green": ("189455", 0.43, 0, "polished_abs", 42),
    "comfort_black": ("222325", 0.57, 0, "cast", 29),
    "yoke_black": ("17181c", 0.24, 0, "polished_abs", 33),
    "scoop_satin": ("afb5bc", 0.24, 1, "brush", 54),
    "honed_steel": ("bfc3c6", 0.34, 0.95, "honed", 86),
    "wheel_grip": ("303034", 0.61, 0, "cast", 29),
    "pan_steel": ("e1e3e5", 0.17, 1, "brush", 135),
    "seasoned_iron": ("292827", 0.54, 0.50, "cast", 26),
    "sol_gel": ("252930", 0.31, 0.15, "satin", 48),
    "chrome": ("e9e9e7", 0.19, 1, "brush", 65),
    "iron": ("45484b", 0.56, 0.88, "cast", 42),
    "blackmetal": ("282930", 0.32, 0.78, "brush", 38),
    "gold": ("dba657", 0.3, 0.98, "brush", 36),
    "copper": ("da875c", 0.32, 0.98, "brush", 35),
    "wood": ("c49157", 0.44, 0, "wood", 240),
    "maple": ("edd09d", 0.42, 0, "wood", 230),
    "oiled_beech": ("b97758", 0.55, 0, "beech", 49),
    "cutter_beech": ("dba679", 0.49, 0, "beech", 54),
    "turned_beech": ("d4a281", 0.39, 0, "wood", 158),
    "walnut": ("75452c", 0.38, 0, "wood", 320),
    "oak": ("b58355", 0.46, 0, "wood", 600),
    "leather": ("834327", 0.48, 0, "leather", 94),
    "glove": ("b7261c", 0.43, 0, "leather", 74),
    "hide": ("252426", 0.45, 0, "leather", 75),
    "fabric": ("898984", 0.92, 0, "weave", 70),
    "canvas": ("d8cbb3", 0.94, 0, "weave", 92),
    "navy": ("23395a", 0.89, 0, "weave", 80),
    "mesh": ("343332", 0.8, 0, "mesh", 100),
    "stone": ("ebe9e5", 0.34, 0, "marble", 440),
    "rubber": ("222327", 0.77, 0, "cast", 32),
    "bread": ("ce792b", 0.71, 0, "bread", 98),
    "crust": ("ac501b", 0.63, 0, "bread", 89),
    "pastry": ("eca454", 0.61, 0, "bread", 86),
    "flesh": ("ffe5be", 0.8, 0, "bread", 66),
    "bark": ("745036", 0.92, 0, "wood", 52),
    "leaf": ("519535", 0.61, 0, "veins", 55),
    "green": ("407b32", 0.6, 0, "skin", 78),
    "rind": ("748239", 0.68, 0, "skin", 80),
    "redskin": ("bd2820", 0.37, 0, "skin", 124),
    "yellow": ("f5ca38", 0.48, 0, "skin", 80),
    "orange": ("ed7016", 0.51, 0, "skin", 90),
    "tuber": ("bf925d", 0.84, 0, "skin", 78),
    "poultry": ("ebc4a5", 0.47, 0, "skin", 48),
    "meat": ("ac3033", 0.45, 0, "marble", 38),
    "fish": ("9b9f9b", 0.31, 0.4, "scales", 78),
    "black": ("23252a", 0.36, 0, "satin", 52),
    "white": ("eeefeb", 0.34, 0, "satin", 45),
    "dotware": ("f9f5eb", 0.25, 0, "glaze", 80),
    "ceramic": ("f5efe3", 0.2, 0, "glaze", 80),
    "enamel": ("ba3520", 0.22, 0.06, "glaze", 96),
    "glass": ("e5f5f5", 0.068, 0, "satin", 120),
    "smoke": ("253f37", 0.09, 0, "satin", 80),
    "graduations": ("b41e22", 0.41, 0, "satin", 50),
    "screen": ("151d29", 0.14, 0.28, "satin", 85),
    "mirror": ("d3dce0", 0.07, 1, "brush", 140),
    "brass": ("b88940", 0.34, 0.92, "brush", 38),
}


def stock(mat):
    return STOCK.get(mat, (mat, 0.42, 0, "satin", 45))


def finish(mat):
    color, rough, metal, *_ = stock(mat)
    return Finish(tuple(bytes.fromhex(color)), rough, metal)


@dataclass(frozen=True)
class Shape:
    material: str
    center: tuple
    size: tuple
    kind: str
    data: tuple
    legend: tuple[str, str] | None = None


def orbit(count, radius, phase=0):
    for i in range(count):
        a = phase + 2 * pi * i / count
        yield radius * cos(a), radius * sin(a)


def plane(v, axis):
    return np.roll(v, {"z": 0, "x": 1, "y": 2}[axis], axis=-1)


class Model:
    def __init__(self):
        self.shapes = []
        self.grip = None
        self.mass = 0

    def add(self, mat, center, size, kind, *data):
        if min(size) <= 0:
            raise ValueError((kind, size))
        self.shapes.append(Shape(mat, tuple(center), tuple(size), kind, data))
        return len(self.shapes) - 1

    def box(self, mat, x, y, z, w, d, h, r=None):
        corner = min(w, d, h) * 0.12 if r is None else min(r, 0.499 * min(w, d, h))
        return self.add(mat, (x, y, z), (w, d, h), "box", corner)

    def plate(self, mat, outline, center, thickness, *, edge=0.25, side=False):
        """Extrude an XY or XZ outline about the specified Z or Y coordinate."""
        points = np.asarray(outline, dtype=float)
        lo, hi = points.min(axis=0), points.max(axis=0)
        mid = (lo + hi) / 2
        pos = [*mid, center]
        size = [*(hi - lo), thickness]
        if side:
            pos[1], pos[2] = pos[2], pos[1]
            size[1], size[2] = size[2], size[1]
        return self.add(
            mat, pos, size, "plate", points, thickness, min(edge, thickness * 0.42), side
        )

    def sculpt(self, mat, builder, *args, legend=None):
        """Derive an envelope from an authored, closed surface in world millimetres."""
        points, _ = builder(*args)
        lo, hi = points.min(axis=0), points.max(axis=0)
        index = self.add(mat, (lo + hi) / 2, hi - lo, "sculpt", builder, args)
        if legend is not None:
            self.shapes[index] = replace(self.shapes[index], legend=legend)
        return index

    def hose(self, mat, r, *points, steps=3, sides=12):
        """Round intermediate control points, keeping endpoints fixed."""
        curve = np.asarray(points, dtype=float)
        for _ in range(steps):
            a, b = curve[:-1], curve[1:]
            inner = np.stack([0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b], axis=1)
            curve = np.vstack([curve[0], inner.reshape(-1, 3), curve[-1]])
        tangent = np.gradient(curve, axis=0)
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        extent = r * np.sqrt(np.maximum(0, 1 - tangent**2))
        lo, hi = (curve - extent).min(axis=0), (curve + extent).max(axis=0)
        return self.add(
            mat, (lo + hi) / 2, hi - lo, "tube", curve, np.full(len(curve), r), False, sides
        )

    def badge(self, mat, center, size, text, r=1):
        return self.add(mat, center, size, "box", min(r, min(size) * 0.49), text, "front")

    def printed(self, mat, center, size, legend, r=1):
        return self.add(mat, center, size, "box", min(r, min(size) * 0.49), legend)

    def oval(self, mat, x, y, z, w, d, h, flutes=0, depth=0, tilt=0):
        return self.add(mat, (x, y, z), (w, d, h), "oval", flutes, depth, tilt)

    def cylinder(self, mat, x, y, z, r, h, axis="z", sides=40):
        return self.add(mat, (x, y, z), plane((2 * r, 2 * r, h), axis), "cylinder", axis, sides)

    def turn(self, mat, x, y, z, profile, axis="z", sides=48, teeth=0):
        # Origin at the bottom face. Profiles go up the outside, then down the inside.
        rr, zz = zip(*profile, strict=True)
        mid = (min(zz) + max(zz)) / 2
        center = np.array([x, y, z]) + plane((0, 0, mid), axis)
        return self.add(
            mat,
            center,
            plane((2 * max(rr), 2 * max(rr), max(zz) - min(zz)), axis),
            "turn",
            tuple(profile),
            axis,
            sides,
            teeth,
        )

    def pour(self, mat, r, h, base, wall):
        profile = [
            (0, 0),
            (base - 4, 0),
            (base - 2, 0.5),
            (base - 1, 1.6),
            (base, 4),
            (r - 2, h * 0.78),
            (r - 1.4, h * 0.86),
            (r - 0.8, h * 0.92),
            (r - 0.3, h * 0.97),
            (r, h - 1),
            (r - 0.45, h - 0.25),
            (r - 1.2, h),
            (r - wall + 0.5, h - 0.3),
            (r - wall, h - 1),
            (r - wall - 0.3, h * 0.97),
            (r - wall - 0.8, h * 0.92),
            (r - wall - 1.4, h * 0.86),
            (r - wall - 2, h * 0.78),
            (base - wall, 8),
            (base - wall - 1, 6),
            (base - wall - 4, 5),
            (0, 5),
        ]
        return self.add(
            mat,
            (-8, 0, (h + 3) / 2),
            (2 * r + 16, 2 * r, h + 3),
            "pour",
            tuple(profile),
            "z",
            128,
            0,
        )

    def ring(self, mat, x, y, z, r, h, bore, axis="z", sides=48, teeth=0):
        e = min(h * 0.13, (r - bore) * 0.22, r * 0.035)
        offset = np.array([x, y, z]) - plane((0, 0, h / 2), axis)
        return self.turn(
            mat,
            *offset,
            [
                (bore + e, 0),
                (r - e, 0),
                (r, e),
                (r, h - e),
                (r - e, h),
                (bore + e, h),
                (bore, h - e),
                (bore, e),
                (bore + e, 0),
            ],
            axis,
            sides,
            teeth,
        )

    def tube(self, mat, r, *points, closed=False, sides=12):
        pts = np.array(points, dtype=float)
        radii = np.broadcast_to(r, (len(pts),))
        lo = (pts - radii[:, None]).min(axis=0)
        hi = (pts + radii[:, None]).max(axis=0)
        return self.add(mat, (lo + hi) / 2, hi - lo, "tube", pts, radii, closed, sides)

    def loop(self, mat, x, y, z, w, d, r, axis="z", n=36):
        p = plane([(a * w / 2, b * d / 2, 0) for a, b in orbit(n, 1)], axis)
        return self.tube(mat, r, *(p + [x, y, z]), closed=True)

    def grasp(self, index, axis="x"):
        self.grip = (index, "xyz".index(axis))

    def asset(self, name, finish_override=None):
        parts = []
        shapes = self.shapes
        index, axis = self.grip or (int(np.argmax([np.prod(s.size) for s in shapes])), 0)
        lo = np.min([np.array(s.center) - np.array(s.size) / 2 for s in shapes], axis=0)
        hi = np.max([np.array(s.center) + np.array(s.size) / 2 for s in shapes], axis=0)
        base = (lo + hi) / 2
        base[2] = lo[2]
        for i, s in enumerate(shapes):
            bevel = s.data[0] if s.kind == "box" else min(s.size) * 0.21
            axis_name = s.data[0] if s.kind == "cylinder" else None
            if axis_name is not None:
                # A fitted oval cylinder needs a box envelope in the native format.
                axis_index = "xyz".index(axis_name)
                if s.size[(axis_index + 1) % 3] != s.size[(axis_index + 2) % 3]:
                    axis_name = None
            coat = finish_override if i == index and finish_override else finish(s.material)
            parts.append(
                Part(
                    f"{s.kind}_{i}",
                    (s.center - base) / 1000,
                    np.array(s.size) / 1000,
                    coat,
                    "body",
                    collision=False,
                    bevel=bevel / 1000,
                    round_axis=axis_name,
                )
            )
        size = (hi - lo) / 1000
        proxy = Part(
            "proxy",
            (0, 0, size[2] / 2),
            size,
            parts[index].finish,
            "body",
            self.mass / 1000,
            visible=False,
        )
        sites = tuple(
            Site(side + "_side", parts[index].name, ("grasp",), np.eye(3)[axis] * sign)
            for side, sign in (("left", -1), ("right", 1))
        )
        return Asset(name, [proxy, *parts], sites=sites)


def fit_model(m, dimensions, grams, primary=None, finish=None):
    """Scale a fresh model to its measured or estimated envelope in millimetres."""
    centers = np.array([s.center for s in m.shapes])
    half = np.array([s.size for s in m.shapes]) / 2
    extent = (centers + half).max(axis=0) - (centers - half).min(axis=0)
    scale = np.array(dimensions) / extent

    def resize(shape):
        data = shape.data
        size = tuple(shape.size * scale)
        if shape.kind == "box":
            data = (min(data[0] * min(scale), 0.499 * min(size)), *data[1:])
        mat = finish if shape.material == primary else shape.material
        return replace(
            shape, size=size, center=tuple(shape.center * scale), material=mat, data=data
        )

    m.shapes = [resize(s) for s in m.shapes]
    m.mass = grams
    return m
