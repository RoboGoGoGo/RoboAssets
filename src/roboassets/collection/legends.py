"""Apply screen graphics and pad printing to the top or front face of a housing."""

from math import cos, pi, sin

import numpy as np


def printed(shape, mesh, part):
    import trimesh as tm
    from PIL import Image, ImageDraw, ImageFont

    text = shape.data[1]
    front = shape.data[-1] == "front"
    w, d, h = shape.size
    if front:
        d = h
    panel = text == "meter"
    h = 1530 if panel else 128
    width = round(h * w / d)
    image = Image.new("RGB", (width, h), tuple(map(round, part.finish.rgb)))
    draw = ImageDraw.Draw(image)

    def label(x, y, word, size, color="#f4f3ec"):
        draw.text((x, y), word, anchor="mm", fill=color, font=ImageFont.load_default(size))

    if panel:
        for i, word in enumerate(["OFF", "V~", "V", "mV", "Ohm", "Hz", "uA", "mA", "A"]):
            a = pi * (1.18 - i * 0.17)
            dx, dy = cos(a), -sin(a)
            label(width / 2 + 304 * dx, 945 + 304 * dy, word, 34)
            draw.line(
                (width / 2 + 248 * dx, 945 + 248 * dy, width / 2 + 266 * dx, 945 + 266 * dy),
                fill="#ffbe42",
                width=6,
            )
        for i, word in enumerate(["A", "COM", "V / Ohm"]):
            label(145 + 230 * i, 1268, word, 29)
        for i, word in enumerate(["HOLD", "RANGE", "MODE"]):
            label(145 + 230 * i, 539, word, 24)
        label(width / 2, 55, "DIGITAL MULTIMETER", 26)
    elif text == "reading":
        label(width * 0.51, h * 0.5, "0.000", 58, "#25352d")
        label(width * 0.91, h * 0.74, "V", 19, "#25352d")
    elif text == "preview":
        label(width * 0.5, h * 0.5, "RoboAssets", 32, "#25352d")
    else:
        label(
            width * 0.5,
            h * 0.5,
            text,
            min(43, max(14, int(width * 0.95 / len(text)))),
            "#4b5055" if sum(part.finish.rgb) > 545 else "#f4f3ec",
        )
    # The back and edges sample an unprinted texel. Split vertices where
    # adjacent faces have different projections.
    top = -mesh.face_normals[:, 1] > 0.86 if front else mesh.face_normals[:, 2] > 0.86
    pairs, indices = np.unique(
        np.c_[mesh.faces.ravel(), np.repeat(top, 3)], axis=0, return_inverse=True
    )
    ids = pairs[:, 0]
    uv = mesh.vertices[ids][:, [0, 2 if front else 1]] * 1000 / [w, d] + 0.5
    uv[pairs[:, 1] == 0] = 0.01
    result = tm.Trimesh(
        vertices=mesh.vertices[ids],
        faces=indices.reshape(-1, 3),
        vertex_normals=mesh.vertex_normals[ids],
        process=False,
    )
    return (
        result,
        tm.visual.material.PBRMaterial(
            name="print_" + text,
            baseColorTexture=image,
            metallicFactor=0,
            roughnessFactor=part.finish.roughness,
        ),
        uv,
    )
