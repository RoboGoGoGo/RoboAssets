"""Exercise library matching on RoboVision's eight YCB object tracks."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

# Scene, object track, family and optional hints, then the expected result (never supplied to the matcher).
# Leave both bottle names and markings out so their profiles drive selection.
TRACKS = (
    (49, 1, "pantry_boxes", "sugar box", "SUGAR", "sugar_box"),
    (49, 4, "tins", "tuna can", "TUNA", "tuna_tin"),
    (50, 3, "pantry_boxes", "cracker box", "CRACKERS", "cracker_box"),
    (51, 6, "tins", "soup can", "SOUP", "tomato_soup_tin"),
    (52, 4, "bottles", None, None, "mustard_squeeze_bottle"),
    (54, 1, "bottles", None, None, "cleaner_bottle"),
    (57, 7, "tins", "soup can", "SOUP", "tomato_soup_tin"),
    (58, 8, "pantry_boxes", "jelly box", "JELLY", "jelly_box"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path, help="Directory containing 000049 through 000058")
    args = parser.parse_args()
    import robovision as rv

    failures = []
    with TemporaryDirectory() as temp:
        for scene, number, family, label, marking, expected in TRACKS:
            key = f"{scene:06d}/object_{number:03d}"
            path = args.captures / f"{scene:06d}" / "video-depth" / "recording"
            result = rv.export_twin(
                path,
                Path(temp) / key,
                select=f"object_{number:03d}",
                method="library",
                family=family,
                label=label,
                mark=marking,
            )
            if result["status"] != "built" or result.get("reference") != expected:
                failures.append(f"{key} expected {expected}")
            print(
                key,
                result["status"],
                result.get("reference"),
                result.get("metrics", {}).get("mask_iou"),
            )
    if failures:
        raise SystemExit("\n".join(failures))


if __name__ == "__main__":
    main()
