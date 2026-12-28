"""Export the optional robot and carried object IDs for existing Studio room packets."""

import json
from pathlib import Path

from roboassets import ENVIRONMENTS, robot_setups


def build():
    return {name: robot_setups(name) for name in ENVIRONMENTS}


if __name__ == "__main__":
    path = Path(__file__).parents[1] / "studio/data/room-setups.json"
    path.write_text(json.dumps(build(), indent=2) + "\n")
