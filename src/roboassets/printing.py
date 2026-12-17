"""Textured labels in local coordinates. Rendering extras load only when requested."""

from functools import lru_cache

import numpy as np

# In-plane right and up. Their cross product points out of the face.
_BASES = {
    "front": ((1, 0, 0), (0, 0, 1)),
    "back": ((-1, 0, 0), (0, 0, 1)),
    "right": ((0, 1, 0), (0, 0, 1)),
    "left": ((0, -1, 0), (0, 0, 1)),
    "top": ((1, 0, 0), (0, 1, 0)),
    "bottom": ((1, 0, 0), (0, -1, 0)),
}


def surface(part, mark):
    """Return vertices, triangles, UVs and aspect ratio. Wrap labels around cylinders."""
    right, up = np.array(_BASES[mark.face], float)
    normal = np.cross(right, up)
    half = part.half
    w, h = 2 * abs(right) @ half, 2 * abs(up) @ half
    depth = abs(normal) @ half
    curved = len(part.size) == 2 and normal[2] == 0
    n = 32 if curved else 1
    vertices = []
    uv = []
    faces = []
    for j in range(n + 1):
        u = j / n
        x = w * (mark.offset[0] + (u - 0.5) * mark.size[0])
        if curved:
            theta = x / depth
            base = (depth + 0.00012) * (np.cos(theta) * normal + np.sin(theta) * right)
        else:
            base = (depth + 0.00012) * normal + x * right
        for v in (0, 1):
            y = h * (mark.offset[1] + (0.5 - v) * mark.size[1])
            vertices.append(base + y * up)
            uv.append((u, v))
        if j:
            k = 2 * j
            faces.extend(((k - 2, k - 1, k), (k, k - 1, k + 1)))
    return np.array(vertices), np.array(faces), np.array(uv), w * mark.size[0] / (h * mark.size[1])


def _code(mark, w, h):
    from PIL import Image

    if mark.style == "qr":
        import qrcode

        im = qrcode.make(mark.text, border=4).convert("RGB")
        im = im.resize((min(w, h),) * 2, Image.Resampling.NEAREST)
        result = Image.new("RGB", (w, h), "white")
        result.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return result
    from barcode import Code128

    values = Code128(mark.text).build()[0]
    modules = len(values) + 24
    if w < modules:
        raise ValueError("Increase texture resolution or shorten the barcode")
    x = np.minimum((np.arange(w) * modules) // w, modules - 1)
    bars = np.array([255 if a == "0" else 0 for a in "0" * 12 + values + "0" * 12], np.uint8)
    return Image.fromarray(np.tile(bars[x], (h, 1))).convert("RGB")


@lru_cache(maxsize=64)
def texture(mark, aspect, *, resolution=512, font=None, wear=0.0, seed=0):
    """Rasterize once per label and surface configuration. UV origin is top left."""
    from PIL import Image, ImageDraw, ImageFont

    if (
        type(resolution) is not int
        or not 64 <= resolution <= 4096
        or not 0 <= wear <= 1
        or not 0 < aspect < np.inf
    ):
        raise ValueError("Choose 64..4096 pixels, positive aspect and wear in [0,1]")
    w = max(32, round(resolution * min(1, aspect)))
    h = max(32, round(resolution * min(1, 1 / aspect)))
    colors = {
        "display": ("#122734", "#a0f5d8"),
        "key": ("#26313c", "#f8f8f4"),
        "carton": ("#f9f5e7", "#154473"),
        "warning": ("#f6b434", "#211e1c"),
        "badge": ("#154473", "#f4f7fc"),
        "paper": ("#f7f6ed", "#172635"),
    }
    if mark.style in ("qr", "barcode"):
        im = _code(mark, w, h)
    else:
        bg, ink = colors[mark.style]
        im = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(im)
        lines = mark.text.splitlines()
        carton = mark.style == "carton"
        if carton:
            draw.rectangle((0, 0, w, h * 0.075), "#154473")
            draw.rectangle((0, h * 0.43, w, h * 0.68), "#9bdbef")
            draw.ellipse((w * 0.68, h * 0.46, w * 0.84, h * 0.46 + w * 0.16), "#ffe299")
            for x, y, color in ((-0.25, 0.54, "#65a878"), (0.33, 0.575, "#3b8165")):
                draw.ellipse((w * x, h * y, w * (x + 1.3), h * 0.84), color)
            draw.rectangle((0, h * 0.69, w, h), bg)
        name = font or ("DejaVuSansMono.ttf" if mark.style == "display" else "DejaVuSans-Bold.ttf")
        try:
            face = ImageFont.truetype(name, 64)
        except OSError:
            if font:
                raise
            face = ImageFont.load_default(size=64)
        for i, line in enumerate(lines):
            if not line:
                continue
            if carton:
                if i == 0:
                    y, lh = 0.252, 0.28
                else:
                    lh = 0.265 / (len(lines) - 1)
                    y = 0.704 + (i - 0.5) * lh
            else:
                lh = 0.90 / len(lines)
                y = 0.05 + (i + 0.5) * lh
            a, b, c, d = draw.textbbox((0, 0), line, font=face)
            size = max(1, int(64 * min(0.89 * w / max(1, c - a), 0.74 * h * lh / max(1, d - b))))
            actual = (
                face.font_variant(size=size)
                if hasattr(face, "font_variant")
                else ImageFont.load_default(size=size)
            )
            a, b, c, d = draw.textbbox((0, 0), line, font=actual)
            draw.text(((w - a - c) / 2, h * y - (b + d) / 2), line, font=actual, fill=ink)
    if wear:
        rng = np.random.default_rng(seed)
        layer = ImageDraw.Draw(im, "RGBA")
        for _ in range(int(110 * wear)):
            x, y = rng.random(2) * [w, h]
            dx, dy = rng.normal(size=2) * min(w, h) * 0.07
            layer.line((x, y, x + dx, y + dy), fill=(219, 205, 180, 100), width=max(1, w // 500))
        for _ in range(int(18 * wear)):
            x, y = rng.random(2) * [w, h]
            r = rng.uniform(0.002, 0.06) * min(w, h)
            layer.ellipse((x - r, y - r, x + r, y + r), fill=(71, 45, 29, 28))
    pixels = np.asarray(im)
    pixels.setflags(write=False)
    return pixels


@lru_cache(maxsize=128)
def mesh(part, mark, resolution, font, wear, seed):
    import robographics as rg

    v, f, uv, aspect = surface(part, mark)
    return rg.Mesh(
        v,
        f,
        uv=uv,
        texture=texture(mark, aspect, resolution=resolution, font=font, wear=wear, seed=seed),
    )
