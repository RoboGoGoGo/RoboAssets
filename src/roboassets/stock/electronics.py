"""Connectors, desktop instruments and portable electronics."""

from ..construction import Block as B
from ..construction import brass, iron, rod, row, rubber, steel, white
from ..model import Site
from .parts import amber, grip, label, light, rounded, screen, shaped, slate, target


def usb_hubs(w, d, h, coat, n):
    yield from grip(rounded(coat, w, 0.917 * d, 0.859 * h, y=0.0415 * d, corner=0.136), "x")
    yield rounded(slate, 0.973 * w, 0.882 * d, 0.119 * h, y=0.0415 * d, z=0.859 * h, corner=0.153)
    pitch = 0.873 * w / n
    span = min(0.837 * pitch, 16)
    for i in range(n):
        x = pitch * (i - (n - 1) / 2)
        yield B(steel, span, 0.054 * d, 0.471 * h, x=x, y=-0.444 * d, z=0.191 * h)
        plug = B(iron, 0.869 * span, 0.03 * d, 0.339 * h, x=x, y=-0.485 * d, z=0.257 * h)
        if i == 0:
            yield from target(plug, "plug", (0, -1, 0))
        else:
            yield plug
        yield B(light, 0.728 * span, 0.024 * d, 0.101 * h, x=x, y=-0.488 * d, z=0.433 * h)
    yield rod(light, "z", 0.022 * h, 3, x=0.387 * w, y=0.209 * d, z=0.978 * h)


def power_strips(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.814 * h, corner=0.186))
    yield rounded(slate, 0.917 * w, 0.822 * d, 0.042 * h, z=0.814 * h, corner=0.143)
    pitch = 0.796 * w / n
    dia = 0.799 * min(pitch, d)
    for i in range(n):
        x = pitch * (i - (n - 1) / 2) + 0.071 * w
        yield rod(white, "z", 0.081 * h, dia, x=x, z=0.856 * h)
        if n in (3, 5, 6):
            yield from row(
                2,
                0.312 * dia,
                B(iron, 0.064 * dia, 0.236 * dia, 0.011 * h, x=x, y=0.069 * dia, z=0.937 * h),
            )
            yield rod(iron, "z", 0.011 * h, 0.113 * dia, x=x, y=-0.192 * dia, z=0.937 * h)
        else:
            yield from row(
                2, 0.389 * dia, rod(slate, "z", 0.011 * h, 0.127 * dia, x=x, z=0.937 * h)
            )
            yield from row(
                2, 0.717 * dia, B(steel, 0.091 * dia, 0.177 * dia, 0.034 * h, x=x, z=0.924 * h), "y"
            )
    yield from target(
        rounded(amber, 0.081 * w, 0.471 * d, 0.144 * h, x=-0.389 * w, z=0.856 * h, corner=0.184),
        "switch",
    )
    yield B(white, 0.009 * w, 0.104 * d, 0.007 * h, x=-0.389 * w, y=0.097 * d, z=0.993 * h)


def midi_controllers(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.617 * h, corner=0.073))
    yield B(slate, 0.926 * w, 0.574 * d, 0.058 * h, y=-0.201 * d, z=0.617 * h)
    pitch = 0.892 * w / n
    yield from row(
        n,
        pitch,
        rounded(white, pitch - 1.2, 0.535 * d, 0.163 * h, y=-0.208 * d, z=0.675 * h, corner=0.079),
    )
    for i in range(n - 1):
        if i % 7 not in (2, 6):
            x = (i + 1 - n / 2) * pitch
            yield rounded(
                iron,
                0.507 * pitch,
                0.314 * d,
                0.162 * h,
                x=x,
                y=-0.087 * d,
                z=0.838 * h,
                corner=0.121,
            )
    for x in (-0.391 * w, -0.303 * w, -0.215 * w):
        yield rod(steel, "z", 0.064 * h, 0.102 * d, x=x, y=0.328 * d, z=0.617 * h)
        yield rod(slate, "z", 0.224 * h, 0.089 * d, x=x, y=0.328 * d, z=0.681 * h)
        yield B(white, 1.5, 0.033 * d, 0.012 * h, x=x, y=0.35 * d, z=0.905 * h)
    yield B(
        screen,
        0.156 * w,
        0.136 * d,
        0.078 * h,
        x=-0.066 * w,
        y=0.328 * d,
        z=0.617 * h,
        name="clock",
    )
    yield label("clock", "120", style="display")
    for y, stock in ((0.194 * d, light), (0.369 * d, amber)):
        yield from row(
            4,
            0.101 * w,
            rounded(
                stock, 0.087 * w, 0.139 * d, 0.097 * h, x=0.269 * w, y=y, z=0.617 * h, corner=0.168
            ),
        )
    yield from row(
        6,
        0.071 * w,
        B(slate, 0.049 * w, 0.059 * d, 0.057 * h, x=-0.226 * w, y=0.159 * d, z=0.617 * h),
    )


def graphics_tablets(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.792 * h, corner=0.107, lip=0.127))
    yield rounded(slate, 0.797 * w, 0.863 * d, 0.067 * h, x=0.064 * w, z=0.792 * h, corner=0.045)
    yield from target(
        rounded(screen, 0.767 * w, 0.815 * d, 0.05 * h, x=0.064 * w, z=0.859 * h, corner=0.039),
        "draw",
    )
    for y in (-0.376 * d, 0.376 * d):
        yield from row(
            2, 0.703 * w, B(white, 0.043 * w, 1.5, 0.031 * h, x=0.064 * w, y=y, z=0.909 * h)
        )
    pitch = 0.533 * d / n
    yield from row(
        n,
        pitch,
        rounded(
            slate,
            0.078 * w,
            0.735 * pitch,
            0.145 * h,
            x=-0.397 * w,
            y=-0.126 * d,
            z=0.792 * h,
            corner=0.301,
        ),
        "y",
    )
    yield rod(steel, "z", 0.139 * h, 0.104 * w, x=-0.397 * w, y=0.278 * d, z=0.792 * h)
    yield rod(slate, "z", 0.069 * h, 0.072 * w, x=-0.397 * w, y=0.278 * d, z=0.931 * h)


def led_worklights(w, d, h, coat, n):
    yield rounded(steel, w, d, 0.056 * h, corner=0.112)
    yield from row(2, 0.899 * w, B(steel, 0.051 * w, 0.273 * d, 0.444 * h, z=0.056 * h))
    yield rod(steel, "x", w, 0.101 * h, z=0.398 * h)
    yield rounded(coat, 0.848 * w, 0.748 * d, 0.697 * h, z=0.111 * h, corner=0.142)
    yield B(screen, 0.769 * w, 0.071 * d, 0.571 * h, y=-0.409 * d, z=0.174 * h)
    for level in (0.213, 0.473):
        pitch = 0.702 * w / n
        size = min(0.811 * pitch, 0.205 * h)
        yield from row(n, pitch, rod(steel, "y", 0.019 * d, size, y=-0.454 * d, z=level * h))
        yield from row(
            n,
            pitch,
            rod(amber, "y", 0.016 * d, 0.728 * size, y=-0.471 * d, z=level * h + 0.136 * size),
        )
        yield from row(
            n,
            pitch,
            rod(white, "y", 0.008 * d, 0.337 * size, y=-0.483 * d, z=level * h + 0.3315 * size),
        )
    yield from row(
        n + 2, 0.701 * w / (n + 2), B(slate, 3, 0.068 * d, 0.419 * h, y=0.408 * d, z=0.234 * h)
    )
    yield from row(2, 0.491 * w, B(steel, 0.052 * w, 0.179 * d, 0.147 * h, z=0.808 * h))
    yield from grip(rod(coat, "x", 0.566 * w, 0.081 * h, z=0.919 * h))


def memory_modules(w, d, h, coat, n):
    yield from grip(B(coat, w, 0.819 * d, 0.384 * h, y=0.0905 * d))
    pitch = 0.881 * w / n
    yield from row(
        n,
        pitch,
        rounded(iron, 0.765 * pitch, 0.499 * d, 0.616 * h, y=0.123 * d, z=0.384 * h, corner=0.059),
    )
    yield from row(
        n, pitch, B(steel, 0.31 * pitch, 0.041 * d, 0.041 * h, y=-0.211 * d, z=0.384 * h)
    )
    for sign in (-1, 1):
        yield B(coat, 0.471 * w, 0.181 * d, 0.319 * h, x=0.247 * w * sign, y=-0.4095 * d)
        yield from row(
            2 * n,
            0.219 * w / n,
            B(
                brass,
                0.155 * w / n,
                0.164 * d,
                0.075 * h,
                x=0.247 * w * sign,
                y=-0.418 * d,
                z=0.319 * h,
            ),
        )
    yield B(white, 0.166 * w, 0.07 * d, 0.046 * h, x=0.342 * w, y=0.432 * d, z=0.384 * h)


def battery_chargers(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.459 * h, corner=0.117))
    pitch = 0.877 * w / n
    yield from row(n + 1, pitch, rounded(slate, 3, 0.699 * d, 0.541 * h, z=0.459 * h, corner=0.394))
    yield rounded(coat, 0.931 * w, 0.168 * d, 0.486 * h, y=0.413 * d, z=0.459 * h, corner=0.16)
    yield B(coat, 0.921 * w, 0.079 * d, 0.297 * h, y=-0.389 * d, z=0.459 * h)
    yield from row(
        n, pitch, B(steel, 0.462 * pitch, 0.038 * d, 0.354 * h, y=0.318 * d, z=0.459 * h)
    )
    yield from row(
        n, pitch, B(light, 0.497 * pitch, 0.034 * d, 0.039 * h, y=0.404 * d, z=0.945 * h)
    )
    spring = min(0.44 * pitch, 0.413 * h)
    yield from row(
        n,
        pitch,
        rod(iron, "y", 0.106 * d, 0.312 * spring, y=-0.307 * d, z=0.467 * h + 0.344 * spring),
    )
    for j in range(4):
        yield from row(
            n, pitch, rod(steel, "y", 0.016 * d, spring, y=(-0.338 + 0.026 * j) * d, z=0.467 * h)
        )
    yield from row(n, pitch, B(slate, 0.402 * pitch, 1, 0.014 * h, y=0.169 * d, z=0.459 * h))
    yield from row(n, pitch, B(slate, 1, 0.402 * pitch, 0.014 * h, y=0.169 * d, z=0.459 * h))
    yield from row(n, pitch, B(slate, 0.402 * pitch, 1, 0.014 * h, y=-0.169 * d, z=0.459 * h))


def portable_projectors(w, d, h, coat, n):
    for y in (-0.277 * d, 0.313 * d):
        yield from row(2, 0.733 * w, rod(rubber, "z", 0.074 * h, 0.167 * h, y=y))
    yield from grip(
        rounded(coat, w, 0.89 * d, 0.738 * h, y=0.055 * d, z=0.074 * h, corner=0.119), "x"
    )
    yield rounded(slate, 0.978 * w, 0.863 * d, 0.041 * h, y=0.055 * d, z=0.812 * h, corner=0.127)
    yield rounded(coat, w, 0.884 * d, 0.095 * h, y=0.055 * d, z=0.853 * h, corner=0.117)
    dia = min(0.64 * h, 0.324 * w)
    x = 0.249 * w
    yield rod(slate, "y", 0.084 * d, dia, x=x, y=-0.432 * d, z=0.445 * h - dia / 2)
    yield rod(steel, "y", 0.024 * d, 0.891 * dia, x=x, y=-0.486 * d, z=0.445 * h - 0.4455 * dia)
    yield from target(
        rod(screen, "y", 0.006 * d, 0.712 * dia, x=x, y=-0.497 * d, z=0.445 * h - 0.356 * dia),
        "aim",
        (0, -1, 0),
    )
    yield from row(
        n,
        0.46 * w / n,
        B(slate, 0.251 * w / n, 0.023 * d, 0.488 * h, x=-0.196 * w, y=-0.3965 * d, z=0.203 * h),
    )
    yield rod(slate, "z", 0.052 * h, 0.209 * h, x=-0.318 * w, y=0.282 * d, z=0.948 * h)
    yield from row(
        3,
        0.056 * w,
        B(slate, 0.036 * w, 0.039 * d, 0.019 * h, x=-0.141 * w, y=0.282 * d, z=0.948 * h),
    )


def rack_switches(w, d, h, coat, n):
    yield from grip(B(coat, w, 0.951 * d, h, y=0.0245 * d), "x")
    pitch = 0.784 * w / n
    width = min(0.91 * pitch, 21)
    x = 0.079 * w
    yield from row(n, pitch, B(steel, width, 0.028 * d, 0.581 * h, x=x, y=-0.465 * d, z=0.203 * h))
    yield from row(
        n, pitch, B(iron, 0.819 * width, 0.022 * d, 0.348 * h, x=x, y=-0.489 * d, z=0.311 * h)
    )
    yield from row(
        n, pitch, B(iron, 0.443 * width, 0.022 * d, 0.121 * h, x=x, y=-0.489 * d, z=0.218 * h)
    )
    for dx, lamp in ((-0.279, light), (0.279, amber)):
        yield from row(
            n,
            pitch,
            B(
                lamp,
                0.185 * width,
                0.01 * d,
                0.073 * h,
                x=x + width * dx,
                y=-0.484 * d,
                z=0.685 * h,
            ),
        )
    yield B(
        slate,
        0.109 * w,
        0.041 * d,
        0.44 * h,
        x=-0.397 * w,
        y=-0.4715 * d,
        z=0.257 * h,
        name="panel",
    )
    yield label("panel", "LINK", face="front")
    yield from row(2, 0.851 * w, rod(iron, "z", 0.057 * h, 5, y=0.417 * d, z=0.943 * h))


def desktop_calculators(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.517 * h, corner=0.119), "x")
    yield shaped(
        slate,
        0.913 * w,
        0.249 * d,
        0.359 * h,
        ((0, 1, 0.57, 0.157, 0, -0.215), (0.854, 1, 1, 0.195), (1, 0.961, 1, 0.211)),
        y=0.332 * d,
        z=0.517 * h,
    )
    yield B(screen, 0.791 * w, 0.154 * d, 0.131 * h, y=0.348 * d, z=0.809 * h, name="lcd")
    yield B(slate, 0.831 * w, 0.032 * d, 0.166 * h, y=0.433 * d, z=0.834 * h)
    yield label("lcd", "0.00", style="display")
    # Keep the arithmetic pad consistent. The seven-row accounting model
    # has a tax and margin row where the larger keypads have trig functions.
    keys = (
        ("0", ".", "=", "+"),
        ("1", "2", "3", "−"),
        ("4", "5", "6", "×"),
        ("7", "8", "9", "÷"),
        ("AC", "%", "MR", "M+"),
        ("GT", "MU", "C", "M-"),
        ("TAX−", "TAX+", "COST", "SELL") if n == 7 else ("sin", "cos", "tan", "log"),
        ("ln", "exp", "π", "x²"),
        ("ST", "RCL", "SET", "OFF"),
    )
    controls = {
        ".": "decimal",
        "=": "equals",
        "+": "plus",
        "−": "minus",
        "×": "multiply",
        "÷": "divide",
        "%": "percent",
        "M+": "memory_add",
        "M-": "memory_subtract",
        "TAX−": "tax_out",
        "TAX+": "tax_in",
        "π": "pi",
        "x²": "square",
    }
    pitch = 0.614 * d / n
    for j in range(n):
        for i, symbol in enumerate(keys[j]):
            x = (i - 1.5) * 0.217 * w
            y = -0.448 * d + (j + 0.5) * pitch
            stock = amber if symbol in ("=", "AC") else (white if i < 3 and j < 4 else slate)
            control = controls.get(symbol, symbol.lower())
            key = f"key_{control}"
            yield rounded(
                stock,
                0.178 * w,
                0.799 * pitch,
                0.332 * h,
                x=x,
                y=y,
                z=0.517 * h,
                corner=0.183,
                lip=0.088,
                name=key,
            )
            # Use a smaller print area for punctuation. The typesetter fits
            # each legend by its ink bounds, including a solitary decimal.
            size = {".": (0.22, 0.21), "−": (0.43, 0.24)}.get(symbol, (0.682, 0.697))
            yield label(key, symbol, style="paper" if stock == white else "key", size=size)
            yield Site(f"press_{control}", key, ("press",), (0, 0, 1))
