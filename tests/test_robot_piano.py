"""The keyboard and both mounted hands agree in room, rig and model coordinates."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.music import KEY_TRAVEL
from roboassets.robots.mounting import FORWARD


@pytest.mark.parametrize("side", ("left", "right"))
def test_player_has_independent_hands(side):
    player = ra.robots.load_robot("wheeled_humanoid")
    hand = ra.robots.load_robot("dexterous_" + side + "_hand")
    assert len(player.joints) == 64
    assert {side + "_" + j.name for j in hand.joints} <= {j.name for j in player.joints}
    mount = hand.interaction_points()["mount"]
    for pose in player.poses.values():
        q = {j.name: pose.get(side + "_" + j.name, 0.0) for j in hand.joints}
        frames = player.site_frames(pose)
        face = frames[side + "_mount"]
        for key, point in hand.interaction_points(q).items():
            local = np.asarray(FORWARD) @ (point - mount)
            np.testing.assert_allclose(
                frames[side + "_" + key][:3, 3], face[:3, 3] + face[:3, :3] @ local, atol=1e-10
            )


def _posed_boxes(instance, changes):
    parts = [part for part in instance.asset.parts if part.visible]
    pose = np.stack(
        [instance.root @ changes.get(instance.name + "." + p.name, np.eye(4)) for p in parts]
    )
    rotation = pose[:, :3, :3]
    centers = pose[:, :3, 3] + np.einsum("bij,bj->bi", rotation, [p.center for p in parts])
    halves = np.einsum("bij,bj->bi", abs(rotation), [p.half for p in parts])
    return [p.name for p in parts], centers, halves


def test_pressed_keys_touch_only_playing_fingers():
    notes = {
        "Hands ready": {},
        "A5": {"right_index": "a5"},
        "B2": {"left_little": "b2"},
        "D3 and C6": {"left_middle": "d3", "right_ring": "c6"},
        "Four notes": {
            "left_little": "b2",
            "left_index": "e3",
            "right_index": "a5",
            "right_little": "d6",
        },
    }
    layout = {p.name: p for p in ra.place_environment("music_studio", robot="preset")}
    player = layout["wheeled_humanoid"]
    piano = layout["stage_piano"]
    poses = ra.room_poses("music_studio", robot="preset")
    assert poses.keys() == notes.keys()
    for title, changes in poses.items():
        played = notes[title]
        a, x, h = _posed_boxes(player, changes)
        b, y, k = _posed_boxes(piano, changes)
        depth = (h[:, None] + k - abs(x[:, None] - y)).min(2)
        assert depth.max() < 1e-9
        assert {(a[i], b[j]) for i, j in np.argwhere(depth >= -1e-9)} == {
            (finger.replace("_", "_tool_") + "_pad", "key_" + key + "_front")
            for finger, key in played.items()
        }
        for part in piano.asset.parts:
            target = "stage_piano." + part.name
            if part.link in {"key_" + key for key in played.values()}:
                np.testing.assert_allclose(
                    changes[target][:3, 3], (0, 0, -KEY_TRAVEL / 1000), atol=1e-12
                )
            else:
                assert target not in changes


def test_recording_rack():
    places = {p.name: p for p in ra.place_environment("music_studio", robot="preset")}
    rack = places["studio_rack"]
    names = [
        "rack_amplifier",
        "valve_preamp",
        "stereo_compressor",
        "graphic_equalizer",
        "audio_patchbay",
    ]
    for key in names:
        gear = places[key]
        assert gear.bounds[0, 1] > rack.bounds[0, 1] and gear.bounds[1, 1] < rack.bounds[1, 1]
        assert gear.bounds[1, 2] < rack.bounds[1, 2]
        _, x, h = _posed_boxes(rack, {})
        _, y, k = _posed_boxes(gear, {})
        gap = abs(x[:, None] - y) - (h[:, None] + k)
        assert gap.max(2).min() == pytest.approx(0, abs=1e-9)
        assert np.any(
            (np.abs((x[:, 2] + h[:, 2])[:, None] - (y[:, 2] - k[:, 2])) < 1e-9)
            & (gap[:, :, :2] < 0).all(2)
        )
    assert len(places["graphic_equalizer"].asset.joints) == 10
    assert len(places["stereo_compressor"].asset.joints) == 2
    assert len(places["audio_patchbay"].asset.sites) == 32
