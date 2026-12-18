"""Tabletop road, rail and marine vehicles. Front is negative Y."""

from ..construction import Block as B
from ..construction import blue, iron, orange, red, rim, rod, row, rubber, steel, white
from .parts import amber, banded_grip, grip, label, lathe, rounded, screen, shaped, slate, tube


def _chassis(w, d, h, *, axles=2):
    yield B(slate, 0.764 * w, 0.913 * d, 0.189 * h, z=0.131 * h)
    dia = min(0.291 * h, 0.411 * w)
    for i in range(axles):
        y = (i / (axles - 1) - 0.5) * 0.641 * d
        yield rod(iron, "x", 0.891 * w, 0.374 * dia, y=y, z=0.313 * dia)
        wheel = lathe(
            rubber,
            dia,
            0.119 * w,
            (
                (0, 0),
                (0, 0.892),
                (0.103, 0.965),
                (0.281, 1),
                (0.726, 1),
                (0.906, 0.967),
                (1, 0.887),
                (1, 0),
            ),
            y=y,
            axis="x",
        )
        yield from row(2, 0.859 * w, wheel)
        yield from row(2, 0.97 * w, rod(steel, "x", 0.03 * w, 0.651 * dia, y=y, z=0.1745 * dia))
        yield from row(2, 0.989 * w, rod(slate, "x", 0.011 * w, 0.277 * dia, y=y, z=0.3615 * dia))


def _bogies(w, d, h, *, tram=False):
    """Two fixed model trucks with inboard wheel flanges and outboard bearings."""
    deck = (0.249 if tram else 0.32) * h
    sill = deck - 0.054 * h
    # Keep the flange below the floor and the two axles clear even at the
    # shortest wheelbase. The flange touches the tabletop on an unrailed car.
    r = min(0.181 * w, 0.057 * d, 0.47 * sill)
    yield B(slate, 0.86 * w, 0.931 * d, deck - sill, z=sill)
    yield B(iron, 0.526 * w, 0.263 * d, 0.076 * h, z=sill - 0.076 * h)
    yield rod(steel, "y", 0.212 * d, 0.067 * h, x=0.287 * w, z=sill - 0.067 * h)
    profile = (
        (0, 0),
        (0, 0.946),
        (0.058, 1),
        (0.142, 1),
        (0.219, 0.914),
        (0.893, 0.88),
        (1, 0.827),
        (1, 0.714),
        (0.774, 0.652),
        (0.774, 0.394),
        (1, 0.323),
        (1, 0),
    )
    # Each side faces out. The recessed web lies behind the tread and hub.
    mirrored = tuple((1 - u, radius) for u, radius in reversed(profile))
    for y in (-0.273 * d, 0.273 * d):
        span = 0.138 * d
        yield B(iron, 0.842 * w, 0.075 * d, sill - r, y=y, z=r)
        yield from row(2, span, rod(iron, "x", 0.948 * w, 0.44 * r, y=y, z=0.78 * r), "y")
        for side in (-1, 1):
            wheel = lathe(
                steel,
                2 * r,
                0.114 * w,
                profile if side == 1 else mirrored,
                x=side * 0.332 * w,
                y=y,
                axis="x",
            )
            yield from row(2, span, wheel, "y")
            x = 0.433 * w * side
            yield B(slate, 0.064 * w, 0.186 * d, 0.56 * r, x=x, y=y, z=1.13 * r)
            yield from row(
                2, span, rod(iron, "x", 0.082 * w, 0.889 * r, x=x, y=y, z=0.5555 * r), "y"
            )
            yield from row(
                2,
                span,
                rod(steel, "x", 0.034 * w, 0.502 * r, x=0.483 * w * side, y=y, z=0.749 * r),
                "y",
            )
            yield B(rubber, 0.072 * w, 0.069 * d, 0.494 * r, x=x, y=y, z=0.636 * r)
            yield from row(
                2, 0.035 * d, rod(iron, "z", 0.537 * r, 0.051 * w, x=x, y=y, z=0.611 * r), "y"
            )
    for sign in (-1, 1):
        # Headstock, buffer shanks and coupling pockets below the end platforms.
        yield B(slate, 0.806 * w, 0.045 * d, 0.1 * h, y=sign * 0.447 * d, z=sill - 0.066 * h)
        yield B(iron, 0.152 * w, 0.046 * d, 0.059 * h, y=sign * 0.477 * d, z=sill - 0.059 * h)
        yield from row(
            2,
            0.531 * w,
            rod(steel, "y", 0.033 * d, 0.049 * h, y=sign * 0.481 * d, z=sill - 0.033 * h),
        )
        yield from row(
            2,
            0.531 * w,
            rod(rubber, "y", 0.009 * d, 0.079 * h, y=sign * 0.495 * d, z=sill - 0.048 * h),
        )


def _windows(w, d, h, n, z, height, *, span=0.882):
    # Dark gasket, pillars and inset windscreens at the two ends.
    for side in (-1, 1):
        yield B(slate, 0.024 * w, (span + 0.009) * d, height * h, x=0.462 * w * side, z=z * h)
        yield from row(
            n,
            span * d / n,
            rounded(
                screen,
                0.017 * w,
                (span * 0.796 / 0.882) * d / n,
                0.918 * height * h,
                x=0.4825 * w * side,
                z=(z + 0.041 * height) * h,
                corner=0.314,
            ),
            "y",
        )
        yield B(screen, 0.786 * w, 0.021 * d, height * h, y=0.481 * d * side, z=z * h)


def _road_details(w, d, h):
    yield from row(2, 0.972 * d, B(slate, 0.871 * w, 0.028 * d, 0.072 * h, z=0.236 * h), "y")
    for sign in (-1, 1):
        stock = red if sign == 1 else white
        yield from row(
            2, 0.667 * w, B(stock, 0.167 * w, 0.024 * d, 0.061 * h, y=0.48 * d * sign, z=0.343 * h)
        )
        yield from row(
            2, 0.641 * w, B(amber, 0.093 * w, 0.027 * d, 0.036 * h, y=0.48 * d * sign, z=0.405 * h)
        )
    yield B(iron, 0.407 * w, 0.017 * d, 0.052 * h, y=-0.483 * d, z=0.318 * h)
    # Double front doors and the recessed passenger step.
    yield B(slate, 0.027 * w, 0.103 * d, 0.271 * h, x=0.473 * w, y=-0.375 * d, z=0.226 * h)
    yield from row(
        2,
        0.047 * d,
        B(screen, 0.013 * w, 0.041 * d, 0.226 * h, x=0.49 * w, y=-0.375 * d, z=0.253 * h),
        "y",
    )
    yield B(steel, 0.039 * w, 0.107 * d, 0.021 * h, x=0.48 * w, y=-0.375 * d, z=0.212 * h)
    left, right = row(
        2, 0.948 * w, B(white, 0.019 * w, 0.755 * d, 0.022 * h, y=0.06 * d, z=0.376 * h)
    )
    yield from grip(left, "x", opposite=right)
    for side in (-1, 1):
        yield from row(
            3,
            0.026 * h,
            B(slate, 0.024 * w, 0.096 * d, 0.012 * h, x=side * 0.474 * w, y=0.384 * d, z=0.32 * h),
            "z",
        )


def _coach_body(w, d, h, coat):
    yield shaped(
        coat,
        0.948 * w,
        0.961 * d,
        0.747 * h,
        (
            (0, 0.918, 0.977, 0.069),
            (0.113, 1, 1, 0.062),
            (0.528, 1, 1, 0.064),
            (0.916, 0.989, 0.974, 0.104),
            (1, 0.912, 0.956, 0.119),
        ),
        z=0.193 * h,
    )
    yield from _road_details(w, d, h)


def motor_coaches(w, d, h, coat, n):
    yield from _chassis(w, d, h)
    yield from _coach_body(w, d, h, coat)
    yield from _windows(w, d, h, n, 0.565, 0.287)
    yield rounded(white, 0.914 * w, 0.943 * d, 0.038 * h, z=0.94 * h, corner=0.159)
    yield rounded(slate, 0.662 * w, 0.236 * d, 0.014 * h, y=0.093 * d, z=0.978 * h)
    yield from row(
        9, 0.021 * d, B(steel, 0.524 * w, 0.011 * d, 0.008 * h, y=0.093 * d, z=0.992 * h), "y"
    )
    for sign in (-1, 1):
        yield from row(
            n - 1,
            0.689 * d / (n - 1),
            B(slate, 0.018 * w, 0.007 * d, 0.18 * h, x=sign * 0.47 * w, y=0.048 * d, z=0.272 * h),
            "y",
        )
    yield B(slate, 0.599 * w, 0.041 * d, 0.081 * h, y=-0.469 * d, z=0.856 * h, name="route")
    yield label(
        "route",
        {4: "RESORT", 5: "SCHOOL", 6: "AIRPORT", 7: "INTERCITY", 8: "TOUR", 9: "EXPRESS"}[n],
        face="front",
        style="display",
    )


def double_deckers(w, d, h, coat, n):
    yield from _chassis(w, d, h)
    yield from _coach_body(w, d, h, coat)
    yield from _windows(w, d, h, n - 1, 0.417, 0.184)
    yield rounded(white, 0.954 * w, 0.966 * d, 0.041 * h, z=0.613 * h, corner=0.053)
    yield from _windows(w, d, h, n, 0.683, 0.177)
    yield rounded(coat, 0.921 * w, 0.949 * d, 0.06 * h, z=0.94 * h, corner=0.139, lip=0.186)
    yield B(slate, 0.623 * w, 0.018 * d, 0.078 * h, y=-0.479 * d, z=0.86 * h, name="route")
    yield label(
        "route",
        {4: "PIER", 5: "MUSEUM", 6: "CENTRAL", 7: "TOUR", 8: "STATION", 9: "EXPRESS"}[n],
        face="front",
        style="display",
    )


def street_trams(w, d, h, coat, n):
    yield from _bogies(w, d, h, tram=True)
    yield rounded(coat, 0.94 * w, 0.962 * d, 0.52 * h, z=0.249 * h, corner=0.097)
    yield from _windows(w, d, h, n, 0.466, 0.216, span=0.585)
    left, right = row(2, 0.94 * w, B(white, 0.021 * w, 0.593 * d, 0.041 * h, z=0.41 * h))
    yield from grip(left, "x", opposite=right)
    for side in (-1, 1):
        x = side * w
        for y in (-0.369 * d, 0.369 * d):
            yield B(slate, 0.024 * w, 0.126 * d, 0.426 * h, x=x * 0.473, y=y, z=0.272 * h)
            yield from row(
                2,
                0.06 * d,
                B(white, 0.011 * w, 0.055 * d, 0.397 * h, x=0.489 * x, y=y, z=0.284 * h),
                "y",
            )
            yield from row(
                2,
                0.06 * d,
                B(screen, 0.007 * w, 0.041 * d, 0.209 * h, x=0.4965 * x, y=y, z=0.451 * h),
                "y",
            )
            yield B(steel, 0.043 * w, 0.129 * d, 0.022 * h, x=0.478 * x, y=y, z=0.254 * h)
    yield from row(2, 0.971 * d, B(steel, 0.698 * w, 0.029 * d, 0.081 * h, z=0.273 * h), "y")
    yield from row(2, 0.593 * w, rod(amber, "y", 0.022 * d, 0.067 * h, y=-0.481 * d, z=0.367 * h))
    yield from row(2, 0.593 * w, rod(red, "y", 0.022 * d, 0.055 * h, y=0.481 * d, z=0.367 * h))
    yield B(white, 0.032 * w, 0.028 * d, 0.216 * h, y=-0.481 * d, z=0.466 * h)
    yield B(iron, 0.63 * w, 0.023 * d, 0.075 * h, y=-0.479 * d, z=0.687 * h, name="route")
    yield label(
        "route",
        {4: "HARBOR", 5: "OLD TOWN", 6: "PARK", 7: "CITY", 8: "METRO", 9: "CENTRAL"}[n],
        face="front",
        style="display",
    )
    yield rounded(white, 0.961 * w, 0.963 * d, 0.062 * h, z=0.769 * h, corner=0.129)
    yield B(slate, 0.488 * w, 0.224 * d, 0.044 * h, z=0.831 * h)
    for x in (-0.103 * w, 0.103 * w):
        yield tube(steel, (x, -0.067 * d, 0.866 * h), (x, 0.081 * d, 0.932 * h), 0.029 * h)
        yield tube(steel, (x, 0.081 * d, 0.932 * h), (x, -0.068 * d, 0.979 * h), 0.029 * h)
    yield rod(steel, "x", 0.648 * w, 0.031 * h, y=-0.068 * d, z=0.969 * h)


def freight_wagons(w, d, h, coat, n):
    yield from _bogies(w, d, h)
    yield B(slate, 0.961 * w, d, 0.103 * h, z=0.32 * h)
    yield from rim(coat, 0.914 * w, 0.96 * d, 0.518 * h, 0.058 * w, z=0.423 * h)
    left, right, *ends = rim(steel, 0.961 * w, 0.976 * d, 0.059 * h, 0.063 * w, z=0.941 * h)
    yield from grip(left, "x", opposite=right)
    yield from ends
    for side in (-1, 1):
        yield from row(
            n,
            0.914 * d / n,
            B(coat, 0.047 * w, 0.023 * d, 0.53 * h, x=side * 0.4765 * w, z=0.423 * h),
            "y",
        )
        yield from row(
            2, 0.508 * w, B(coat, 0.053 * w, 0.014 * d, 0.509 * h, y=0.484 * d * side, z=0.423 * h)
        )
    yield B(slate, 0.862 * w, 0.034 * d, 0.076 * h, y=-0.48 * d, z=0.829 * h)


def tank_wagons(w, d, h, coat, n):
    yield from _bogies(w, d, h)
    yield B(slate, 0.93 * w, d, 0.07 * h, z=0.32 * h)
    dia = min(0.553 * h, 0.928 * w)
    yield from row(2, 0.476 * d, B(steel, 0.717 * w, 0.066 * d, 0.093 * h, z=0.39 * h), "y")
    tank = lathe(
        coat,
        0.959 * dia,
        0.897 * d,
        (
            (0, 0),
            (0.007, 0.489),
            (0.023, 0.749),
            (0.043, 0.929),
            (0.079, 1),
            (0.921, 1),
            (0.957, 0.929),
            (0.977, 0.749),
            (0.993, 0.489),
            (1, 0),
        ),
        z=0.43 * h,
        axis="y",
    )
    strap = lathe(
        steel,
        dia,
        0.029 * d,
        ((0, 0.938), (0, 1), (1, 1), (1, 0.938), (0, 0.938)),
        z=0.43 * h - 0.0205 * dia,
        axis="y",
    )
    yield from banded_grip(tank, row(n, 0.766 * d / n, strap, "y"), "x")
    neck = 0.43 * h + 0.795 * dia
    yield rod(slate, "z", 0.976 * h - neck, 0.296 * w, z=neck)
    yield rod(steel, "z", 0.024 * h, 0.351 * w, z=0.976 * h)
    yield from row(2, 0.381 * w, B(steel, 0.034 * w, 0.036 * d, 0.269 * h, y=0.449 * d, z=0.39 * h))
    yield from row(
        3, 0.087 * h, rod(steel, "x", 0.412 * w, 0.032 * h, y=0.449 * d, z=0.512 * h), "z"
    )


def rail_locomotives(w, d, h, coat, n):
    yield from _bogies(w, d, h)
    yield B(steel, 0.96 * w, d, 0.079 * h, z=0.32 * h)
    yield rounded(coat, 0.867 * w, 0.319 * d, 0.523 * h, y=-0.274 * d, z=0.399 * h, corner=0.082)
    left, right = row(
        2, 0.871 * w, B(white, 0.022 * w, 0.255 * d, 0.053 * h, y=-0.274 * d, z=0.579 * h)
    )
    yield from grip(left, "x", opposite=right)
    yield rounded(slate, 0.941 * w, 0.369 * d, 0.078 * h, y=-0.274 * d, z=0.922 * h, corner=0.123)
    yield from row(
        2, 0.404 * w, B(screen, 0.361 * w, 0.023 * d, 0.191 * h, y=-0.442 * d, z=0.662 * h)
    )
    yield from row(
        2, 0.879 * w, B(screen, 0.022 * w, 0.224 * d, 0.191 * h, y=-0.261 * d, z=0.662 * h)
    )
    yield rounded(coat, 0.687 * w, 0.558 * d, 0.321 * h, y=0.159 * d, z=0.399 * h, corner=0.091)
    for x in (-0.344 * w, 0.344 * w):
        yield from row(
            n,
            0.437 * d / n,
            B(slate, 0.018 * w, 0.201 * d / n, 0.212 * h, x=x, y=0.174 * d, z=0.454 * h),
            "y",
        )
    # A raised walkway rail follows each side of the long hood.
    for x in (-0.432 * w, 0.432 * w):
        yield from row(
            4, 0.176 * d, rod(steel, "z", 0.194 * h, 0.027 * w, x=x, y=0.183 * d, z=0.399 * h), "y"
        )
        yield rod(white, "y", 0.538 * d, 0.034 * w, x=x, y=0.183 * d, z=0.593 * h - 0.017 * w)
    # Radiator fan grille and raised exhaust stack.
    fan = min(0.467 * w, 0.228 * d)
    yield rod(iron, "z", 0.018 * h, fan, y=0.123 * d, z=0.72 * h)
    for i in range(-3, 4):
        span = fan * (0.842 - (0.247 * i) ** 2) ** 0.5
        yield rod(
            steel, "x", span, 0.041 * fan, y=0.123 * d + 0.1235 * i * fan, z=0.738 * h - 0.02 * fan
        )
    yield rod(steel, "z", 0.142 * h, 0.168 * w, y=0.368 * d, z=0.72 * h)
    yield rod(iron, "z", 0.034 * h, 0.243 * w, y=0.368 * d, z=0.862 * h)
    yield from row(2, 0.369 * w, rod(iron, "y", 0.023 * d, 0.103 * h, y=-0.441 * d, z=0.5 * h))
    yield from row(2, 0.369 * w, rod(amber, "y", 0.009 * d, 0.077 * h, y=-0.456 * d, z=0.513 * h))


def _hull(w, d, h, coat):
    # The lower keel narrows at the stem. The deck flares to the full beam.
    yield from grip(
        shaped(
            coat,
            0.943 * w,
            0.953 * d,
            0.312 * h,
            (
                (0, 0.112, 0.406, 0.358, 0, 0.297),
                (0.084, 0.523, 0.767, 0.37, 0, 0.116),
                (0.203, 0.916, 0.979, 0.311, 0, 0.01),
                (0.343, 1, 1, 0.245),
                (0.869, 1, 1, 0.224),
                (0.99, 0.853, 0.853, 0.173, 0, 0.071),
                (1, 0.757, 0.808, 0.156, 0, 0.094),
            ),
            axis="y",
        ),
        "x",
    )
    sections = (
        (0, 0.146, 1, 0.321),
        (0.058, 0.483, 1, 0.318),
        (0.196, 0.924, 1, 0.283),
        (0.311, 1, 1, 0.182),
        (0.931, 1, 1, 0.184),
        (1, 0.821, 1, 0.238),
    )
    yield shaped(slate, w, d, 0.057 * h, sections, z=0.312 * h, axis="y")
    yield shaped(coat, 0.958 * w, 0.988 * d, 0.049 * h, sections, z=0.369 * h, axis="y")


def container_ships(w, d, h, coat, n):
    yield from _hull(w, d, h, coat)
    pitch = 0.574 * d / n
    for i in range(n):
        y = -0.327 * d + pitch * (i + 0.5)
        for j in range(3):
            x = (j - 1) * 0.281 * w
            tiers = 1 + (i + 2 * j) % 2
            for k in range(tiers):
                stock = (red, white, blue, orange)[(j + k * 2 + i // 2) % 4]
                yield B(stock, 0.267 * w, 0.94 * pitch, 0.158 * h, x, y, 0.418 * h + k * 0.158 * h)
    yield B(white, 0.702 * w, 0.127 * d, 0.399 * h, y=0.341 * d, z=0.418 * h)
    yield B(screen, 0.811 * w, 0.168 * d, 0.092 * h, y=0.341 * d, z=0.817 * h)
    yield B(white, 0.834 * w, 0.181 * d, 0.042 * h, y=0.341 * d, z=0.909 * h)
    yield B(slate, 0.19 * w, 0.062 * d, 0.049 * h, y=0.365 * d, z=0.951 * h)
    yield from row(
        4, 0.157 * w, B(white, 0.026 * w, 0.173 * d, 0.092 * h, y=0.341 * d, z=0.817 * h)
    )


def harbor_tugs(w, d, h, coat, n):
    yield from _hull(w, d, h, coat)
    pitch = 0.682 * d / n
    tire = lathe(
        rubber,
        min(0.236 * h, 0.78 * pitch),
        0.096 * w,
        (
            (0, 0.572),
            (0, 0.867),
            (0.261, 1),
            (0.737, 1),
            (1, 0.867),
            (1, 0.572),
            (0.81, 0.493),
            (0.176, 0.493),
            (0, 0.572),
        ),
        y=0.038 * d,
        z=0.163 * h,
        axis="x",
    )
    for roller in row(2, 0.904 * w, tire):
        yield from row(n, pitch, roller, "y")
    yield rounded(white, 0.68 * w, 0.514 * d, 0.213 * h, y=-0.056 * d, z=0.418 * h, corner=0.197)
    yield rounded(screen, 0.624 * w, 0.347 * d, 0.17 * h, y=-0.148 * d, z=0.631 * h, corner=0.222)
    yield from row(
        2, 0.301 * w, B(white, 0.037 * w, 0.031 * d, 0.17 * h, y=-0.318 * d, z=0.631 * h)
    )
    yield rounded(coat, 0.701 * w, 0.391 * d, 0.062 * h, y=-0.148 * d, z=0.801 * h, corner=0.141)
    yield rod(slate, "z", 0.337 * h, 0.185 * w, y=0.081 * d, z=0.631 * h)
    yield rod(red, "z", 0.032 * h, 0.208 * w, y=0.081 * d, z=0.968 * h)
    yield rod(slate, "z", 0.128 * h, 0.141 * w, y=0.337 * d, z=0.418 * h)
    yield rod(steel, "z", 0.038 * h, 0.211 * w, y=0.337 * d, z=0.546 * h)


def deck_barges(w, d, h, coat, n):
    yield rounded(coat, 0.95 * w, d, 0.314 * h, corner=0.128)
    yield from grip(rounded(slate, w, 0.979 * d, 0.073 * h, z=0.314 * h, corner=0.132), "x")
    yield B(coat, 0.926 * w, 0.893 * d, 0.048 * h, z=0.387 * h)
    yield from rim(coat, 0.911 * w, 0.837 * d, 0.496 * h, 5, z=0.435 * h)
    yield from rim(steel, 0.93 * w, 0.851 * d, 0.069 * h, 6, z=0.931 * h)
    yield from row(
        n - 1, (0.837 * d - 10) / n, B(steel, 0.911 * w - 10, 4, 0.42 * h, z=0.435 * h), "y"
    )
    for y in (-0.431 * d, 0.431 * d):
        yield from row(2, 0.581 * w, rod(steel, "z", 0.15 * h, 0.069 * w, y=y, z=0.435 * h))
    yield rod(steel, "x", 0.37 * w, 0.077 * h, y=-0.449 * d, z=0.387 * h)


def survey_rovers(w, d, h, coat, n):
    yield from _chassis(w, d, h, axles=3)
    yield from grip(
        rounded(coat, 0.793 * w, 0.936 * d, 0.337 * h, y=0.032 * d, z=0.32 * h, corner=0.135), "x"
    )
    yield from row(
        n, 0.673 * w / n, rod(slate, "y", 0.041 * d, 0.107 * h, y=-0.4565 * d, z=0.421 * h)
    )
    yield from row(
        n, 0.673 * w / n, rod(screen, "y", 0.023 * d, 0.083 * h, y=-0.4885 * d, z=0.433 * h)
    )
    yield rod(steel, "z", 0.197 * h, 0.083 * w, y=0.211 * d, z=0.657 * h)
    yield rounded(coat, 0.444 * w, 0.147 * d, 0.146 * h, y=0.211 * d, z=0.854 * h, corner=0.189)
    yield from row(2, 0.231 * w, rod(slate, "y", 0.054 * d, 0.107 * h, y=0.112 * d, z=0.874 * h))
    yield from row(2, 0.231 * w, rod(screen, "y", 0.019 * d, 0.068 * h, y=0.076 * d, z=0.8935 * h))
    yield B(slate, 0.728 * w, 0.478 * d, 0.041 * h, y=-0.104 * d, z=0.657 * h)
    for y in (-0.25 * d, -0.104 * d, 0.042 * d):
        yield from row(4, 0.17 * w, B(screen, 0.159 * w, 0.132 * d, 0.011 * h, y=y, z=0.698 * h))
