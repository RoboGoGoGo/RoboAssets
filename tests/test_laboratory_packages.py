"""Verify the shipped Studio downloads without requiring a RoboPhysics checkout."""

import json
from pathlib import Path
from zipfile import ZipFile

from roboassets import lab_models
from roboassets.robot_labs import ROBOTS


def test_extended_laboratory_downloads():
    studio = Path(__file__).resolve().parents[1] / "studio"
    index = json.loads((studio / "data/laboratory.json").read_bytes())
    public = studio / "public/laboratory"
    keys = {entry["id"] for entry in index}
    assert keys == set(lab_models.names()) - set(ROBOTS)
    assert {p.name for p in public.iterdir()} == {
        key + ext for key in keys for ext in (".zip", ".jpg")
    }
    geometry = lab_models.resources()["viewer_data/models.js"]
    for entry in index:
        key = entry["id"]
        with ZipFile(public / (key + ".zip")) as bundle:
            assert bundle.testzip() is None
            assert set(bundle.namelist()) == {
                "task.json",
                "model.json",
                "replay.html",
                "README.txt",
                "LICENSE",
                "LICENSE-CONTENT",
            }
            model = json.loads(bundle.read("model.json"))
            assert model == lab_models.load(key)
            assert geometry in bundle.read("replay.html")
            task = json.loads(bundle.read("task.json"))
            assert task["instruction"] == entry["instruction"]
            assert task["control_hz"] == entry["hz"]
            assert task["max_steps"] == entry["steps"]
            scene = task["kwargs"]["scene"]
            if "model" in model:
                assert scene["model"] == model["model"]
            else:
                assert scene["experiment"] == key
