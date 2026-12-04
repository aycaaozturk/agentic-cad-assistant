
"""Test detailed hole topology validation."""

import json
from copy import deepcopy
from pathlib import Path

from src.topology_validator import validate_hole_topology


BASE_DIR = Path(__file__).resolve().parent.parent


REPORT_PATH = (
    #BASE_DIR
    # / "outputs"
    # / "run_565e7b2b"
    # / "topology_report.json"


    BASE_DIR
     / "tests"
     / "fixtures"
     / "topology_report.json"
)


REQUIREMENTS = {
    "length": 200,
    "width": 120,
    "thickness": 6,
    "hole_count": 4,
    "hole_diameter": 12
}


def run_test(
    name: str,
    topology: dict,
    expected: bool
):

    result = validate_hole_topology(
        topology,
        REQUIREMENTS
    )

    print(f"\n{name}")
    print(json.dumps(result, indent=2))

    assert result["passed"] == expected, (
        f"{name} returned an unexpected result."
    )

    print("TEST PASSED")


def main():

    with REPORT_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        topology = json.load(file)

    # Test 1: Original, correct geometry.
    run_test(
        "Test 1 - Correct geometry",
        topology,
        True
    )

    # Test 2: Incorrect hole positions.
    wrong_position = deepcopy(topology)

    wrong_position["cylinders"][0]["origin"][0] += 5

    run_test(
        "Test 2 - Wrong hole position",
        wrong_position,
        False
    )

    # Test 3: Incorrect hole diameter.
    wrong_diameter = deepcopy(topology)

    wrong_diameter["cylinders"][0]["radius"] = 9

    run_test(
        "Test 3 - Wrong hole diameter",
        wrong_diameter,
        False
    )

    # Test 4: Incorrect hole depth.
    wrong_depth = deepcopy(topology)

    wrong_depth["cylinders"][0]["extent"][1] -= 2

    run_test(
        "Test 4 - Wrong hole depth",
        wrong_depth,
        False
    )

    # Test 5: Missing hole.
    missing_hole = deepcopy(topology)

    missing_hole["cylinders"].pop()

    run_test(
        "Test 5 - Missing hole",
        missing_hole,
        False
    )

    # Test 6: Duplicate hole position.
    duplicate_hole = deepcopy(topology)

    duplicate_hole["cylinders"][1]["origin"] = (
        duplicate_hole["cylinders"][0]["origin"].copy()
    )

    run_test(
        "Test 6 - Duplicate hole position",
        duplicate_hole,
        False
    )

    # Test 7: Incorrect hole direction.
    wrong_axis = deepcopy(topology)

    wrong_axis["cylinders"][0]["axis"] = [
        1.0, 0.0, 0.0
    ]

    run_test(
        "Test 7 - Wrong hole axis",
        wrong_axis,
        False
    )

    print("\n" + "=" * 50)
    print("ALL 7 TESTS PASSED")
    print("=" * 50)


if __name__ == "__main__":
    main()
