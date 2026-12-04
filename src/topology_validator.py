
"""Validate cylindrical hole geometry of mounting plates."""

import math


TOLERANCE = 0.01
HOLE_OFFSET = 10.0


def get_expected_hole_positions(
    requirements: dict
) -> list[tuple[float, float]]:
    """Calculate expected hole centers."""

    length = requirements["length"]
    width = requirements["width"]

    return [
        (HOLE_OFFSET, HOLE_OFFSET),
        (length - HOLE_OFFSET, HOLE_OFFSET),
        (HOLE_OFFSET, width - HOLE_OFFSET),
        (length - HOLE_OFFSET, width - HOLE_OFFSET)
    ]


def validate_hole_positions(
    topology: dict,
    requirements: dict
) -> bool:
    """Check the positions of all four hole centers."""

    cylinders = topology.get("cylinders", [])

    if len(cylinders) != requirements["hole_count"]:
        return False

    expected_positions = get_expected_hole_positions(
        requirements
    )

    # Store unmatched expected positions.
    remaining = expected_positions.copy()

    for cylinder in cylinders:

        origin = cylinder["origin"]

        actual_x = origin[0]
        actual_y = origin[1]

        match = None

        for expected in remaining:

            distance = math.hypot(
                actual_x - expected[0],
                actual_y - expected[1]
            )

            if distance <= TOLERANCE:
                match = expected
                break

        if match is None:
            return False

        # Prevent matching multiple holes to the same position.
        remaining.remove(match)

    return len(remaining) == 0


def validate_hole_diameters(
    topology: dict,
    requirements: dict
) -> bool:
    """Check the diameter of every cylindrical hole."""

    cylinders = topology.get("cylinders", [])

    if len(cylinders) != requirements["hole_count"]:
        return False

    expected_diameter = requirements["hole_diameter"]

    for cylinder in cylinders:

        actual_diameter = 2 * cylinder["radius"]

        if not math.isclose(
            actual_diameter,
            expected_diameter,
            rel_tol=0,
            abs_tol=TOLERANCE
        ):
            return False

    return True


def validate_hole_depths(
    topology: dict,
    requirements: dict
) -> bool:
    """Check hole direction and full plate penetration."""

    cylinders = topology.get("cylinders", [])

    if len(cylinders) != requirements["hole_count"]:
        return False

    thickness = requirements["thickness"]

    for cylinder in cylinders:

        axis = cylinder["axis"]
        origin = cylinder["origin"]
        extent = cylinder["extent"]

        # Holes must be parallel to the Z-axis.
        if (
            abs(axis[0]) > 1e-6
            or abs(axis[1]) > 1e-6
            or abs(abs(axis[2]) - 1.0) > 1e-6
        ):
            return False

        # Convert axial extent into global Z coordinates.
        z1 = origin[2] + extent[0] * axis[2]
        z2 = origin[2] + extent[1] * axis[2]

        z_min = min(z1, z2)
        z_max = max(z1, z2)

        # The cylindrical surface must span the plate.
        if not math.isclose(
            z_min,
            0.0,
            rel_tol=0,
            abs_tol=TOLERANCE
        ):
            return False

        if not math.isclose(
            z_max,
            thickness,
            rel_tol=0,
            abs_tol=TOLERANCE
        ):
            return False

    return True


def validate_hole_topology(
    topology: dict,
    requirements: dict
) -> dict:
    """Run all detailed hole geometry checks."""

    checks = {
        "hole_positions": validate_hole_positions(
            topology,
            requirements
        ),
        "hole_diameters": validate_hole_diameters(
            topology,
            requirements
        ),
        "hole_depths": validate_hole_depths(
            topology,
            requirements
        )
    }

    return {
        "passed": all(checks.values()),
        "checks": checks
    }
