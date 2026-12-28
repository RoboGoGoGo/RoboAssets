"""Synthetic instruments installed on stock designs, before building geometry."""

from ..sensors import CameraMount, LidarMount


def _stereo(pitch_mm):
    return tuple(
        CameraMount(name, "camera", (x, -0.02, 0), (x, -1, 0), (0, 0, 1), 70, on_part=True)
        for name, x in (("left", pitch_mm / 2000), ("right", -pitch_mm / 2000))
    )


INSTALLED = {
    # The raised virtual camera rides the torso. At working height the eye
    # sits about 1.62 m above the floor, with the arm entering from the right.
    "mobile_panda": (
        CameraMount(
            "onboard",
            "mount_plate",
            (0.26, -0.13, 0.75),
            (0.04, -0.565, 0.165),
            (0, 0, 1),
            54,
            on_part=True,
        ),
        CameraMount("wrist", "wrist", (0, -0.084, -0.038), (0, 0, -0.102), (0, 1, 0), 78),
    ),
    "parcel_delivery_robot": _stereo(243),
    "floor_scrubber_robot": _stereo(148),
    "street_sweeper_robot": _stereo(256),
    "tow_robot": _stereo(172),
    **{
        model: (CameraMount("front", site, (0, -0.015, 0), (0, -1, 0), (0, 0, 1), 70),)
        for model, site in (
            ("robot_dog", "camera"),
            ("survey_hexapod", "depth_camera"),
            ("telepresence_robot", "camera"),
        )
    },
    "scara_pick_robot": (
        CameraMount("wrist", "flange", (0, -0.065, 0.01), (0, 0, -0.12), (0, 1, 0), 82),
    ),
    "tray_service_robot": (
        CameraMount("tray", "upper_tray", (0.345, -0.388, 0.395), (0, 0, 0), (0, 0, 1), 40),
    ),
    "shelf_picker_robot": (
        CameraMount("front", "camera", (0, -0.02, 0), (0, -1, 0), (0, 0, 1), 65),
        CameraMount("wrist", "tool_camera", (0, -0.02, 0), (0, -1, 0), (0, 0, 1), 75),
    ),
}


for _model in (
    "robot_dog",
    "survey_hexapod",
    "robot_forklift",
    "tow_robot",
    "vacuum_robot",
    "floor_scrubber_robot",
    "street_sweeper_robot",
    "tray_service_robot",
    "concierge_robot",
    "parcel_delivery_robot",
    "inventory_scan_robot",
    "clinic_courier_robot",
):
    INSTALLED[_model] = (*INSTALLED.get(_model, ()), LidarMount("scanner"))
INSTALLED["wheeled_humanoid"] = (LidarMount("lidar"),)
