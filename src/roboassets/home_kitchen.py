"""A working aisle between the appliance wall and a two-sided prep island."""

from dataclasses import replace
from math import pi

from .dynamics import simulation_asset
from .model import Asset
from .robot_rooms import shell
from .robots import drive, load_robot, wheel_angles
from .scene import Place

APPROACH = 0.42  # straight drive to the worktop in metres

# Bottom anchors in mm, then quarter turns. Each loose item is a free body.
FURNITURE = (
    *shell(
        "oak_apartment_floor",
        "tile_wall tile_wall picture_bay tile_wall",
        "plain_wall mullion_bay panel_door",
    ),
    ("refrigerator", -2120, 1830, 0, 0),
    ("cabinet", -1450, 1830, 0, 0),
    ("microwave", -1450, 1820, 900, 0),
    ("dishwasher", -840, 1830, 0, 0),
    ("sink", -200, 1830, 0, 0),
    ("drawers", 440, 1830, 0, 0),
    ("cabinet", 1110, 1830, 0, 0),
    ("oven", 1720, 1830, 0, 0),
    ("cabinet", 2390, 1830, 0, 0),
    ("pantry_drawers", -2420, 570, 0, 1),
    ("spice_cabinet", 2390, 1950, 900, 0),
    ("dish_soap", -640, 1990, 900, 0),
    ("kitchen_towel", -830, 1680, 900, 0),
    ("herb_pot", 290, 2010, 900, 0),
    ("plate", 440, 1700, 900, 0),
    ("cortado_mug", 1270, 1625, 900, 2),
    ("espresso_beans", 1170, 2010, 900, 0),
    ("coffee_grinder", 970, 1990, 900, 0),
    ("saucepan", 1661, 1687, 900.4, 0),
    ("kitchen_timer", 2380, 1620, 900, 0),
    ("potted_rubber_tree", -2400, -2040, 0, 0),
    # Island, with storage facing the cooking aisle and the breakfast seats.
    *(
        (key, x, y, 0, turn)
        for y, turn in ((-690, 2), (-1270, 0))
        for key, x in (("cabinet", -95), ("drawers", 565), ("cabinet", 1225))
    ),
    ("cutting_board", 555, -675, 900, 0),
    ("apple", 60, -735, 900, 0),
    ("lemon", 200, -595, 900, 0),
    ("bowl", 1105, -740, 900, 0),
    ("cup", 1230, -545, 900, 0),
    ("jar", -165, -575, 900, 0),
    ("kitchen_stool", 160, -2190, 0, 0),
    ("kitchen_stool", 610, -2190, 0, 0),
    ("dining_table", -1580, -680, 0, 1),
    ("spindle_chair", -2280, -420, 0, -1),
    ("spindle_chair", -880, -420, 0, 1),
    ("napkin_dispenser", -1570, -65, 766, 0),
    ("plate", -1810, -660, 766, 0),
    ("plate", -1350, -660, 766, 0),
    ("cold_brew_glass", -1800, -425, 766, 0),
    ("espresso_cup", -1360, -925, 766, 0),
    ("herb_pot", -1560, -1330, 766, 0),
)


def _infill(width):
    """Narrow cabinet spacers leave hinge clearance under continuous stone tops."""
    sample = {b.name: b for b in simulation_asset("cabinet").parts}

    def resized(key):
        part = sample[key]
        return replace(part, center=(0, *part.center[1:]), size=(width / 1000, *part.size[1:]))

    return Asset(
        f"worktop_spacer_{width}mm",
        (
            resized("plinth"),
            resized("cap"),
            replace(resized("left"), center=(0, 0.018, 0.472), size=(width / 1000, 0.544, 0.792)),
        ),
    )


def home_kitchen():
    """Return a fresh, furnished RoboAssets layout with one wheeled Panda."""
    places = []
    counts = {}
    for key, x, y, z, turn in FURNITURE:
        counts[key] = n = counts.get(key, 0) + 1
        name = key if n == 1 else f"{key}_{n}"
        places.append(
            Place(name, simulation_asset(key), (x / 1000, y / 1000, z / 1000), turn * pi / 2)
        )
    for i, x in enumerate((-1.785, 0.775, 2.055)):
        places.append(Place(f"wall_spacer_{i}", _infill(70), (x, 1.83, 0)))
    for i, x in enumerate((0.235, 0.895)):
        for side, y, angle in (("front", -1.27, 0), ("back", -0.69, pi)):
            places.append(Place(f"island_spacer_{side}_{i}", _infill(60), (x, y, 0), angle))
    rig = load_robot("mobile_panda")
    # Align the axle independently of the neutral arm overhang.
    offset = rig.interaction_points()["left_axle"][1]
    parked = Place("mobile_panda", rig.asset, (1.11, 1.02 + offset, 0.0), pi)
    places.append(drive(parked, *wheel_angles(rig.asset, -APPROACH)))
    return tuple(places)


def mug_approach():
    """Inspection poses, ending at the two catalog sites on the mug.

    Each step gives the placement and the displacements of all robot axes.
    This is an asset clearance check. No object is moved with the fingers.
    """
    unit = home_kitchen()[-1]
    robot = load_robot(unit.asset.name)
    left, right = wheel_angles(unit.asset, APPROACH)
    at_counter = drive(unit, left, right)
    wheels = {"left_wheel": left, "right_wheel": right}
    raised = {**wheels, "torso": 0.188}
    grasp = robot.poses["grasp"]

    def opened(pose):
        return {**wheels, **pose, "finger_joint1": 0.0, "finger_joint2": 0.0}

    return {
        "Parked": (unit, {}),
        "At counter": (at_counter, wheels),
        "Raised": (at_counter, raised),
        "Above mug": (at_counter, opened(robot.poses["lift"])),
        "Aligned": (at_counter, opened(grasp)),
        "Grasp pose": (at_counter, {**wheels, **grasp}),
    }
