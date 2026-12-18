"""Downloadable robot files use catalog IDs and include their source notices."""

import json
from importlib.metadata import version
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import roboassets as ra
from roboassets.robots import RIGS, ROBOT_MODELS, load_robot


def test_robot_pack():
    root = Path(__file__).resolve().parents[1]
    with ZipFile(root / "docs" / f"robots-{version('roboassets')}.zip") as archive:
        assert not archive.testzip()
        assert len(set(archive.namelist())) == len(archive.namelist())
        for file in ("LICENSE", "LICENSE-CONTENT"):
            assert archive.read(file) == (root / file).read_bytes()
        for file in (
            "mobile_dual_arm.urdf",
            "mobile_dual_arm.NOTICE.txt",
            "panda.json",
            "panda.NOTICE.txt",
        ):
            assert (
                archive.read("source/" + file) == (root / "src/roboassets/data" / file).read_bytes()
            )
        index = json.loads(archive.read("index.json"))
        assert index["version"] == version("roboassets")
        rows = index["models"]
        assert rows.keys() == ROBOT_MODELS.keys()
        for role, expected in (
            ("robot", ra.robots.ROBOT_IDS),
            ("end_effector", ra.robots.HANDS),
            ("dock", ra.robots.DOCKS),
            ("accessory", ra.robots.ACCESSORIES),
        ):
            assert {k for k, row in rows.items() if row["role"] == role} == set(expected)
        assert index["mounts"] == ra.robots.MOUNTS
        variants = index["configurations"]
        assert not variants.keys() & rows.keys()
        for arm, hands in index["mounts"].items():
            assert hands.keys() == ra.robots.HANDS.keys()
            assert arm in hands.values()
            for hand, key in hands.items():
                model = load_robot(arm, hand=hand).asset
                assert model == ra.load(key)
                if key != arm:
                    lo, hi = model.bounds
                    assert variants[key]["size_mm"] == [round(float(x) * 1000, 1) for x in hi - lo]
        assert variants.keys() == {
            key for arm, hands in index["mounts"].items() for key in hands.values() if key != arm
        }
        for key, row in (rows | variants).items():
            assert ra.ggg.loads(archive.read(row["ggg"])) == ra.load(key)
            glb = archive.read(row["glb"])
            assert glb.startswith(b"glTF")
            nodes = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])["nodes"]
            members = {n["name"] for n in nodes}
            assert {p.name for p in ra.load(key).parts if p.visible} <= members
            if key in RIGS or key in variants:
                robot = load_robot(key)
                rig = json.loads(archive.read(row["rig"]))
                assert rig == json.loads(json.dumps(robot.description()))
                urdf = archive.read(row["urdf"])
                assert urdf == robot.urdf()
                assert (
                    len(ET.fromstring(urdf).findall("joint")) == row["joints"] == len(robot.joints)
                )
                for axis in rig["joints"]:
                    assert set(axis["members"]) <= members
            else:
                assert row["joints"] == 0
                assert "urdf" not in row and "rig" not in row
