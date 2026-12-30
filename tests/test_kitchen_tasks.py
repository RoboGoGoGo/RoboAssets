import pytest

from roboassets.kitchen_tasks import TASKS, trial

pytest.importorskip("mujoco")


@pytest.mark.parametrize("name", TASKS)
def test_transport(name):
    run = trial(name)
    assert run["success"] and run["settled"]
    assert run["lift"] > 0.10 and run["error"] < 0.01
    assert run["held"] > 1 and not run["collision"]
    if run["travel"] is not None:
        assert 0.97 < run["travel"] < 1.005
    assert not run["frames"][-1][-1]
    if TASKS[name].close:
        assert run["door_angle_at_rest"] < 0.01
        labels = [f[0] for f in run["frames"]]
        assert (
            labels.index("Release")
            < labels.index("Withdraw")
            < labels.index("Clear door")
            < labels.index("Close")
        )
        assert all(not f[-1] for f in run["frames"] if f[0] == "Close")


@pytest.mark.parametrize("name", TASKS)
def test_open_jaws_cannot_carry(name):
    run = trial(name, grip=False)
    assert not run["success"]
    assert run["held"] == 0
    assert run["error"] > 0.2
