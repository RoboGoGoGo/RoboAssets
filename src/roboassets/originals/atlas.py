"""Atlas. Six-position mechanical stop wheel for an optical bench."""

from math import cos, pi, sin

import numpy as np

from ..model import Asset, Finish, Joint, Marking, Part, Site
from ..surfaces import revolved
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres

RADII = (4, 7, 10, 13, 16, 20)
PITCH = 56
R = 91


def shells(asset):
    """Join each circular bore to the perimeter of its 60 degree sector."""
    p = next(p for p in asset.parts if p.name == "wheel")
    scale = p.size[0] / (2 * R)
    xyz, triangles, normals = [], [], []

    def strip(a, b, normal, closed=True):
        start = sum(len(v) for v in xyz)
        xyz.extend((a, b))
        normals.extend((normal, normal))
        count = len(a)
        k = np.arange(count if closed else count - 1)
        j = (k + 1) % count
        for faces in (np.stack((k, j, j + count), 1), np.stack((k, j + count, k + count), 1)):
            v = np.vstack((a, b))
            e, f, g = v[faces].transpose(1, 0, 2)
            flip = np.sum(np.cross(f - e, g - e) * normal[k], axis=1) < 0
            faces[flip] = faces[flip, ::-1]
            triangles.append(faces + start)

    def plane(ring, y):
        return np.column_stack((ring[:, 0], np.full(len(ring), y), ring[:, 1]))

    meshes = {}
    for i, r in enumerate(RADII):
        mid = i * pi / 3
        t = mid + np.linspace(-pi / 6, pi / 6, 41)
        arc = R * np.column_stack((np.sin(t), np.cos(t)))
        edge = np.vstack(
            (arc, np.linspace(arc[-1], [0, 0], 25)[1:], np.linspace([0, 0], arc[0], 25)[1:-1])
        )
        center = PITCH * np.array([sin(mid), cos(mid)])
        radial = edge - center
        radial /= np.linalg.norm(radial, axis=1)[:, None]
        hole = center + r * radial
        for y in (-1, 1):
            strip(plane(edge, 3 * y), plane(hole, 3 * y), np.tile([0, y, 0], (len(hole), 1)))
        strip(plane(hole, -3), plane(hole, 3), plane(-radial, 0))
        strip(plane(arc, -3), plane(arc, 3), plane(arc / R, 0), False)
        rim = next(q for q in asset.parts if q.name == f"rim_{i}")
        path = (
            (r + 2, 0),
            (r + 2, 0.8),
            (r + 1.6, 1.2),
            (r + 0.4, 1.2),
            (r, 0.8),
            (r, 0),
            (r + 2, 0),
        )
        v, f, n = revolved(tuple((a * scale, (b - 0.6) * scale) for a, b in path), 64)
        rot = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        meshes[rim.name] = (v @ rot, f, n @ rot, rim.finish)
    meshes[p.name] = (scale * np.vstack(xyz), np.vstack(triangles), np.vstack(normals), p.finish)
    return meshes


def build():
    d = Drawing()
    b = d.block
    sea = Finish((44, 78, 86), 0.32, 0.52)
    gun = Finish((57, 63, 70), 0.39, 0.68, "brushed")
    for i, x in enumerate((-66, 66)):
        b(f"tread_{i}", RUBBER, (x, 0, 3), (21, 84, 6), 2.8, solid=True)
    b("foot", sea, (0, 0, 15), (172, 110, 19), 9, solid=True)
    b("plate", NICKEL, (0, -55, 15), (92, 3, 14), 1.44)
    b("seat", gun, (0, 26, 32), (66, 50, 16), 6, solid=True)
    b("spine", sea, (0, 27, 84), (37, 27, 99), 9, solid=True)
    b("cap", NICKEL, (0, 26, 129), (44, 36, 44), 6, axis="y", solid=True)
    b("shaft", BLACK, (0, 9, 129), (20, 15, 20), 3, axis="y")
    b("wheel", gun, (0, 0, 129), (182, 6, 182), link="dial")
    centers = []
    for i, r in enumerate(RADII):
        a = i * pi / 3
        x, z = PITCH * sin(a), PITCH * cos(a)
        centers.append((x, z, r))
        b(f"rim_{i}", BRASS, (x, -3.6, 129 + z), (2 * r + 4, 1.2, 2 * r + 4), link="dial")
        # Raised grip at each web, away from the optical path.
        x, z = 79 * sin(a + pi / 6), 79 * cos(a + pi / 6)
        b(f"grip_{i}", BLACK, (x, -6, 129 + z), (12, 9, 12), 3.9, axis="y", link="dial", grams=3)
        b(f"dot_{i}", NICKEL, (x, -10.5, 129 + z), (5, 1, 5), 0.46, axis="y", link="dial")
    # Keep collision strips clear of all apertures, even at their corners.
    patches = []
    for z in range(-85, 86, 10):
        start = None
        for x in range(-85, 96, 10):
            keep = (abs(x) + 5) ** 2 + (abs(z) + 5) ** 2 <= R**2 and all(
                max(0, abs(x - u) - 5) ** 2 + max(0, abs(z - v) - 5) ** 2 >= r * r
                for u, v, r in centers
            )
            if keep and start is None:
                start = x - 5
            if not keep and start is not None:
                patches.append((start, x - 5, z))
                start = None
    for i, (left, right, z) in enumerate(patches):
        d.parts.append(
            Part(
                f"strip_{i}",
                metres(((left + right) / 2, 0, 129 + z)),
                metres((right - left, 6, 10)),
                gun,
                "dial",
                (right - left) * 0.000148,
                visible=False,
            )
        )
    for key, y, r, length, mat in (
        ("flange", -6, 22, 8, sea),
        ("boss", -14, 15, 11, BRASS),
        ("knob", -24, 19, 14, BLACK),
        ("coin", -31, 13, 3, NICKEL),
    ):
        b(
            key,
            mat,
            (0, y, 129),
            (2 * r, length, 2 * r),
            min(2, length * 0.46),
            axis="y",
            link="dial",
            grams=9,
        )
    b("tick", BLACK, (0, -33, 136), (2, 1.5, 8), 0.7, link="dial")
    return Asset(
        "atlas_aperture_wheel",
        d.parts,
        [
            Joint(
                "dial",
                (0, -1, 0),
                2 * pi,
                (0.0395, -0.01, 0.1974),
                (0, 0, 0.129),
                damping=0.003,
                resistance=0.021,
            )
        ],
        sites=(Site("align", "knob", ("turn",)),),
        markings=(Marking("brand", "plate", "ATLAS  /  6", style="key"),),
    )


design = Original(
    "atlas_aperture_wheel",
    build,
    family="positioning_stages",
    environment="workplace",
    interactions=("turn", "align"),
    materials=("brass", "steel", "rubber"),
    mechanisms=("hinge",),
    mapped=True,
    coated_parts=("foot", "spine"),
    shells=shells,
    notes="Atlas aperture wheel. Turn the knob to place an 8, 14, 20, 26, 32 or 40 mm clear opening at the top. Studio selects 60 degree intervals. The native dial is continuous. Contacts omit narrow webs. No ray or diffraction model.",
)
