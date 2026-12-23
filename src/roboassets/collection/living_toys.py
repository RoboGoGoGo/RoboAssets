"""Wooden play vehicles. Dimensions are in millimetres."""

from .housewares import rail
from .living import family

SIDES = (-1, 1)


PAINT = (
    "bb3c29",
    "eea436",
    "3c8992",
    "4f7449",
    "4c87bd",
    "b64c62",
    "d85b30",
    "e3e3da",
    "2e6171",
    "964736",
)


def chassis(m, x, length, width, centers, radius):
    b = m.box
    c = m.cylinder
    b("maple", x, 0, radius + 6, length, width, 13, 3)
    for ax in centers:
        c("iron", ax, 0, radius, 3, width + 18, "y", 16)
        for s in SIDES:
            y = s * (width / 2 + 4)
            c("black", ax, y, radius, radius, 8, "y", 28)
            c("oak", ax, y + s * 4, radius, radius * 0.63, 3, "y", 24)
            c("steel", ax, y + s * 6, radius, 3, 3, "y", 16)
    return radius + 12


@family(
    "trains100",
    "toy_locomotives",
    "leisure",
    "steam_engine diesel_switcher tram_engine mountain_engine tank_engine electric_engine rail_motor express_engine mine_engine yard_engine",
    "boxcar tanker timber passenger hopper mail livestock pipe_load coal flatbed",
)
def train(m, i, j):
    b = m.box
    c = m.cylinder
    mat = PAINT[i]
    trim = PAINT[(3 + j) % 10]
    w = 39
    length = [112, 105, 118, 114, 96, 129, 103, 127, 94, 105][i]
    z = chassis(
        m,
        -length / 2,
        length,
        w,
        [-length + 17, -17] + ([-length / 2] if i in (0, 3, 5, 7, 8) else []),
        13,
    )
    cab = 44 if i in (1, 3, 9) else 34
    ox = -cab / 2 - 5
    if i in (2, 6):
        cab = length - 14
        ox = -length / 2
    if i == 9:
        ox = -length * 0.46
    b(mat, ox, 0, z + 21, cab, 39, 44, 4)
    b("oak", ox, 0, z + 46, cab + 9, 49, 8, 3)
    for s in SIDES:
        count = 4 if i in (2, 6) else 1
        for k in range(count):
            b(
                "screen",
                ox + (k - (count - 1) / 2) * (cab - 6) / count,
                s * 19,
                z + 30,
                (cab - 6) / count - 4,
                4,
                17,
                2,
            )
        b("smoke", ox + s * cab / 2, 0, z + 31, 4, 26, 17, 2)
    if i in (0, 3, 4, 7, 8):
        r = 17 if i in (4, 8) else 21
        c(mat, -length / 2 - 15, 0, z + 16, r, length - cab, "x")
        c("iron", -length + 4, 0, z + 16, r, 10, "x")
        c("brass", -length, 0, z + 16, 11, 6, "x")
        c("blackmetal", -length + 16, 0, z + 41, 8, 27)
        c("blackmetal", -length + 16, 0, z + 54, 12 if i != 7 else 8, 8)
        if i in (0, 3, 7):
            c("brass", -length + 42, 0, z + 33, 8, 18)
        if i == 3:
            for s in SIDES:
                b("enamel", -length * 0.57, 23 * s, z + 10, 70, 11, 19)
        if i == 7:
            for k in range(4):
                c("gold", -length + 24 + k * 12, 0, z + 16, r + 1, 3, "x")
        if i == 8:
            b("oak", -length - 4, 0, z - 3, 17, 51, 13)
    elif i not in (2, 6):
        b(mat, -length / 2, 0, z + 12, length - 7, 34, 26, 5)
        for k in range(4):
            b("iron", -length + 11 + k * 6, 0, z + 25, 3, 33, 5)
    if i in (2, 5):
        rail(m, "iron", 2.5, (ox + 10, 0, z + 48), (ox - 18, 0, z + 66), (ox + 7, 0, z + 75))
        c("blackmetal", ox + 6, 0, z + 74, 3, 39, "y")
    c("steel", 6, 0, 18, 5, 22, "x")
    z = chassis(m, 66, 108, w, [26, 105], 12)
    if j in (0, 3, 5):
        b(trim, 66, 0, z + 20, 99, 39, 43, 4)
        b("walnut", 66, 0, z + 43, 104, 44, 8, 4)
        for s in SIDES:
            if j == 3:
                for k in range(4):
                    b("screen", 33 + k * 22, 19 * s, z + 27, 15, 4, 14)
            else:
                b("oak", 66, s * 20, z + 19, 33, 3, 38)
                if j == 5:
                    b("white", 66, s * 22, z + 23, 21, 3, 4)
    if j == 1:
        c(trim, 66, 0, z + 18, 20, 96, "x")
        c("black", 66, 0, z + 39, 8, 7)
        for k in [34, 98]:
            c("steel", k, 0, z + 18, 21, 4, "x")
    if j in (2, 7):
        for k in range(2 if j == 2 else 3):
            for t in range(3 - k):
                x = 66
                y = (t - 1 + k / 2) * 14
                c("bark" if j == 2 else "iron", x, y, z + 6 + 12 * k, 7.3, 101, "x")
                if j == 2:
                    c("maple", x + 50, y, z + 6 + 12 * k, 6, 3, "x")
        for x in [36, 96]:
            for s in SIDES:
                b("oak", x, s * 21, z + 13, 6, 5, 29)
    if j in (4, 6, 8, 9):
        height = [0, 0, 0, 0, 31, 0, 39, 0, 19, 8][j]
        for s in SIDES:
            b(trim, 66 + 47 * s, 0, z + height / 2, 7, 42, height + 3)
            if j == 6:
                for k in range(3):
                    b("oak", 66, s * 19, z + 6 + k * 14, 96, 5, 7)
            else:
                b(trim, 66, s * 19, z + height / 2, 93, 5, height + 2)
        if j == 8:
            for k in range(4):
                m.oval("black", 34 + 21 * k, 0, z + 13, 24, 35, 30)
    m.mass = round(78 + length * 0.35 + 5 * j)


@family(
    "trucks100",
    "toy_lorries",
    "leisure",
    "delivery_truck cabover_truck long_nose_truck offroad_truck crew_truck rescue_truck farm_truck utility_truck expedition_truck highway_truck",
    "container parcel dump tanker stake log_carrier flatbed mixer ladder recovery",
)
def truck(m, i, j):
    b = m.box
    c = m.cylinder
    mat = PAINT[i]
    trim = PAINT[(j + 2) % 10]
    nose = [14, 4, 43, 32, 27, 12, 25, 28, 36, 41][i]
    cab = [48, 51, 46, 53, 78, 64, 48, 56, 72, 57][i]
    front = -nose - cab - 4
    r = 21 if i in (3, 8) else 16
    z = chassis(
        m,
        (front + 135) / 2,
        135 - front,
        54,
        [front + r + 7, 105] + ([59] if i in (2, 3, 5, 9) else []),
        r,
    )
    h = 52 if i in (0, 1, 5, 9) else 43
    b(mat, -cab / 2 - 2, 0, z + h / 2, cab, 54, h + 2, 6)
    b("screen", -cab - 2, 0, z + h - 14, 5, 46, 19, 2)
    for s in SIDES:
        count = 2 if cab > 59 else 1
        for k in range(count):
            b(
                "smoke",
                -6 - (k + 0.5) * (cab - 5) / count,
                27 * s,
                z + h - 14,
                (cab - 8) / count - 5,
                5,
                19,
                2,
            )
        b("steel", -cab + 8, s * 32, z + h - 12, 5, 13, 6)
        b("iron", -cab + 8, s * 37, z + h - 12, 7, 7, 15)
        c("white", front, 17 * s, z + 13, 5, 7, "x")
    b(mat, front + nose / 2, 0, z + 9, nose + 5, 54, 22, 4)
    b("black", front, 0, z + 10, 6, 22, 18)
    b("iron", front - 2, 0, z - 3, 9, 65, 9)
    if i in (3, 8):
        b("iron", -cab / 2, 0, z + h + 5, cab + 7, 61, 9)
    if i == 5:
        for s in SIDES:
            c("enamel" if s == 1 else "2455ad", -42, 15 * s, z + h + 6, 8, 13)
    if i in (2, 9):
        for s in SIDES:
            c("steel", -8, s * 32, z + 29, 5, 71)
    if i == 6:
        b("blackmetal", -cab / 2 - 3, 0, z + h + 4, cab + 8, 61, 7)
    if j in (0, 1):
        b(trim, 68, 0, z + 34, 126, 62, 70, 4)
        for s in SIDES:
            if j == 0:
                for k in range(8):
                    b(trim, 17 + 15 * k, 31 * s, z + 34, 6, 5, 64)
            else:
                b("ceramic", 68, 31 * s, z + 37, 72, 4, 21)
        b("steel", 131, 0, z + 32, 3, 6, 64)
    if j in (2, 4, 5, 6):
        b(trim, 68, 0, z + 5, 128, 65, 11)
        for s in SIDES:
            if j in (4, 5):
                for x in (18, 68, 118):
                    b("oak", x, s * 29, z + 29, 8, 7, 51)
                if j == 4:
                    for k in range(3):
                        b(trim, 68, s * 31, z + 17 + 16 * k, 129, 6, 9)
            if j == 2:
                b(trim, 68, s * 29, z + 27, 123, 7, 39)
        if j in (2, 6):
            b(trim, 9, 0, z + 29, 9, 62, 54)
        if j == 5:
            for y in (-13, 13):
                for k in range(2):
                    c("bark", 69, y, z + 19 + k * 25, 13, 119, "x")
    if j in (3, 7):
        b("iron", 68, 0, z + 8, 118, 41, 17)
        if j == 3:
            c(trim, 68, 0, z + 42, 28, 121, "x")
            c("steel", 69, 0, z + 69, 12, 9)
            for x in (29, 107):
                c("steel", x, 0, z + 42, 29, 6, "x")
        else:
            m.turn(
                trim, 11, 0, z + 46, [(0, 0), (19, 0), (34, 31), (34, 66), (15, 107), (0, 107)], "x"
            )
            c("white", 55, 0, z + 46, 35, 16, "x")
    if j in (8, 9):
        b(trim, 61, 0, z + 17, 108, 59, 37, 4)
        c("black", 82, 0, z + 42, 22, 17)
        b(trim, 81, 0, z + 55, 31, 27, 23)
        if j == 8:
            for s in SIDES:
                b("steel", 40, 13 * s, z + 73, 193, 6, 15)
            for k in range(10):
                b("steel", -50 + 19 * k, 0, z + 72, 5, 26, 6)
        else:
            b("iron", 104, 0, z + 65, 92, 14, 18)
            c("steel", 145, 0, z + 47, 3, 37)
            m.loop("black", 145, 0, z + 23, 18, 16, 3, "y")
    m.mass = round(93 + cab * 0.83 + 5 * j)
