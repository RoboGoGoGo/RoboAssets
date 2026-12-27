"""Rebuild the Quince packet. See tools/equipment for the full review process."""

from roboassets.equipment.quince import build

__all__ = ["build"]

if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from tools.equipment.stage import stage

    stage(["quince"])
