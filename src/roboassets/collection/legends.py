"""Apply screen graphics and pad printing to the top or front face of a housing."""

from math import cos, pi, sin

import numpy as np


def printed(shape, mesh, part):
    import trimesh as tm
    from PIL import Image, ImageDraw, ImageFont

    text = shape.legend[1] if shape.legend is not None else shape.data[1]
    display = shape.legend is not None and shape.legend[0] == "display"
    front = display or shape.data[-1] == "front"
    w, d, h = shape.size
    if front:
        d = h
    panel = text == "meter"
    h = round(9 * d) if shape.legend is not None else 1530 if panel else 128
    width = round(h * w / d)
    image = Image.new("RGB", (width, h), tuple(map(round, part.finish.rgb)))
    draw = ImageDraw.Draw(image)

    def label(x, y, word, size, color="#f4f3ec"):
        draw.text((x, y), word, anchor="mm", fill=color, font=ImageFont.load_default(size))

    if display:
        label(width / 2, h / 2, text, round(0.7 * h))
    elif shape.legend is not None:
        from .keypads import draw_legend

        draw_legend(draw, label, *shape.legend, width, h)
    elif panel:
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
            metallicFactor=part.finish.metal if shape.legend is not None else 0,
            roughnessFactor=part.finish.roughness,
        ),
        uv,
    )


def sleeve(shape, mesh):
    """Project original package typography onto a printed panel or a cylindrical sleeve."""
    import textwrap

    import trimesh as tm
    from PIL import Image, ImageDraw, ImageFont

    _, brand, title, accent, form = shape.data[-1]
    round_body = shape.kind == "cylinder"
    w, _, h = shape.size
    width = 960 if round_body else 384
    height = int(np.clip(320 * h / w, 256, 624))
    center = width // 2
    rgb = tuple(bytes.fromhex(accent))
    cream = (251, 245, 225)
    dark = tuple(round(t * 0.42) for t in rgb)
    ink = cream if sum(rgb) < 482 else (34, 40, 49)
    paper = Image.new("RGB", (width, height), rgb)
    dr = ImageDraw.Draw(paper)

    def line(y, txt, size, paint, limit=280):
        font = ImageFont.load_default(size)
        if font.getlength(txt) > limit:
            font = ImageFont.load_default(max(8, int(size * limit / font.getlength(txt))))
        dr.text((center, y), txt, font=font, anchor="mm", fill=paint)

    # Repeated fine foil rules, a contrasting central label and a side barcode.
    for frac in (0.025, 0.043, 0.957, 0.975):
        dr.line((0, height * frac, width, height * frac), fill=ink, width=2)
    dr.rectangle((0, height * 0.09, width, height * 0.245), fill=dark)
    line(height * 0.167, brand.upper(), min(42, height // 10), cream)
    span = 141 if round_body else 167
    dr.rounded_rectangle(
        (center - span, height * 0.29, center + span, height * 0.69), radius=14, fill=cream
    )
    rows = textwrap.wrap(title, 14)[:3]
    for i, row in enumerate(rows):
        line(
            height * (0.49 + (i - (len(rows) - 1) / 2) * 0.11),
            row,
            min(44, height // 10),
            (38, 46, 43),
            2 * span - 12,
        )
    if form in (
        "bag",
        "pouch",
        "shaker",
        "soda",
        "can",
        "box",
        "pizza",
        "sauce",
        "squeeze",
        "carton",
        "oil",
        "bar",
        "sachet",
        "capsule",
        "tea",
    ):
        y = int(height * 0.814)
        r = int(height * 0.087)
        for x in range(-2, 3):
            dr.ellipse(
                (
                    center + 2 * x * r - r * 0.74,
                    y - r * 0.7,
                    center + 2 * x * r + r * 0.74,
                    y + r * 0.7,
                ),
                fill=dark,
            )
            dr.arc(
                (
                    center + 2 * x * r - r * 0.49,
                    y - r * 0.48,
                    center + 2 * x * r + r * 0.49,
                    y + r * 0.48,
                ),
                25,
                275,
                fill=cream,
                width=3,
            )
    else:
        dr.line((center - 70, height * 0.81, center + 70, height * 0.81), fill=ink, width=3)
        dr.ellipse((center - 12, height * 0.81 - 12, center + 12, height * 0.81 + 12), fill=ink)
    if round_body:
        for j in range(22):
            dr.line(
                (125, j * 6 + height * 0.3, 234 - j % 4 * 18, j * 6 + height * 0.3),
                fill=ink,
                width=2,
            )
        dr.rectangle((712, height * 0.5, 847, height * 0.77), fill=cream)
        for i, ch in enumerate((title * 4)[:30]):
            dr.line(
                (720 + i * 4, height * 0.52, 720 + i * 4, height * 0.75),
                fill=dark,
                width=1 + ord(ch) % 3,
            )
        p = mesh.vertices
        u = np.arctan2(p[:, 0], -p[:, 1]) / (2 * pi) + 0.5
        wrap = (np.ptp(u[mesh.faces], axis=1) > 0.5)[:, None] & (u[mesh.faces] < 0.5)
        raw, indices = np.unique(mesh.faces + len(p) * wrap, return_inverse=True)
        ids = raw % len(p)
        uv = np.c_[u[ids] + raw // len(p), p[ids, 2] * 1000 / h + 0.5]
    else:
        front = mesh.face_normals[:, 1] < -0.75
        pairs, indices = np.unique(
            np.c_[mesh.faces.ravel(), np.repeat(front, 3)], axis=0, return_inverse=True
        )
        ids = pairs[:, 0]
        uv = mesh.vertices[ids][:, [0, 2]] * 1000 / [w, h] + 0.5
        uv[pairs[:, 1] == 0] = 0.01
    result = tm.Trimesh(
        vertices=mesh.vertices[ids],
        faces=indices.reshape(-1, 3),
        vertex_normals=mesh.vertex_normals[ids],
        process=False,
    )
    mat = tm.visual.material.PBRMaterial(
        name="sleeve", baseColorTexture=paper, metallicFactor=0, roughnessFactor=0.36
    )
    return result, mat, uv
